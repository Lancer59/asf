"""Skill lifecycle, SQLite audit, retrieval, and isolated code execution."""
from __future__ import annotations

import hashlib
import ast
import json
import logging
import os
import re
from difflib import SequenceMatcher
import shutil
import sqlite3
import subprocess
import sys
import tempfile
import time
import uuid
from datetime import datetime, timezone
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent
DB_PATH = ROOT / "data" / "skills.sqlite"
APPROVED = ROOT / "skills" / "approved"
PLACEHOLDERS_PATH = ROOT / "credentials.json"
SECRETS_PATH = ROOT / "credentials.local.json"
DRAFTS: dict[str, dict] = {}
MAX_OUTPUT = 20000
logger = logging.getLogger("asf.skills")


def sandbox_backend() -> str:
    """Return the configured Python execution backend, defaulting to Docker."""
    return os.getenv("ASF_SANDBOX_BACKEND", "docker").strip().lower()


def sandbox_warning(backend: str | None = None) -> str:
    backend = backend or sandbox_backend()
    if backend == "local":
        return "Local mode runs skill code in a child Python process with your Windows account's permissions. It is not isolated: code can access your files, programs, and network. Use only with code you trust."
    if backend == "docker":
        return "Docker mode runs skill code in a constrained container."
    return "ASF_SANDBOX_BACKEND must be set to 'docker' or 'local'."


def _local_runner_environment() -> dict[str, str]:
    """Pass Windows runtime paths to local skills, but do not inherit API secrets."""
    allowed = {
        "PATH", "PATHEXT", "SYSTEMROOT", "WINDIR", "COMSPEC", "TEMP", "TMP",
        "USERPROFILE", "APPDATA", "LOCALAPPDATA", "PROGRAMDATA", "PROGRAMFILES",
        "PROGRAMFILES(X86)", "HOMEDRIVE", "HOMEPATH", "USERNAME", "USERDOMAIN",
    }
    return {key: value for key, value in os.environ.items() if key.upper() in allowed}


def load_credential_values() -> dict[str, str]:
    """Resolve placeholder names to user-supplied local values at runtime."""
    values: dict[str, str] = {}
    for path in (PLACEHOLDERS_PATH, SECRETS_PATH):
        if not path.exists():
            continue
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            raise ValueError(f"Could not read credential configuration {path.name}: {type(exc).__name__}.") from exc
        if not isinstance(data, dict):
            raise ValueError(f"Credential configuration {path.name} must contain a JSON object.")
        entries = data.get("credentials", data)
        if not isinstance(entries, dict):
            raise ValueError(f"The credentials field in {path.name} must be a JSON object.")
        for name, entry in entries.items():
            if isinstance(entry, dict):
                value = entry.get("value", entry.get("placeholder", ""))
            else:
                value = entry
            if value is not None and str(value) and not str(value).startswith("THIS_IS_A_"):
                values[str(name)] = str(value)
    return values


def now() -> str:
    return datetime.now(timezone.utc).isoformat()


def connect() -> sqlite3.Connection:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.executescript("""
      CREATE TABLE IF NOT EXISTS skills (
        slug TEXT PRIMARY KEY, name TEXT NOT NULL, description TEXT NOT NULL,
        skill_type TEXT NOT NULL, status TEXT NOT NULL, version INTEGER NOT NULL,
        content TEXT NOT NULL, metadata TEXT NOT NULL, created_at TEXT NOT NULL,
        updated_at TEXT NOT NULL, last_test TEXT, last_execution TEXT
      );
      CREATE TABLE IF NOT EXISTS versions (
        id INTEGER PRIMARY KEY AUTOINCREMENT, slug TEXT NOT NULL, version INTEGER NOT NULL,
        content TEXT NOT NULL, metadata TEXT NOT NULL, changed_at TEXT NOT NULL,
        actor TEXT NOT NULL, note TEXT NOT NULL
      );
      CREATE TABLE IF NOT EXISTS audit (
        id INTEGER PRIMARY KEY AUTOINCREMENT, slug TEXT, action TEXT NOT NULL,
        detail TEXT NOT NULL, created_at TEXT NOT NULL
      );
      CREATE TABLE IF NOT EXISTS executions (
        id INTEGER PRIMARY KEY AUTOINCREMENT, slug TEXT, source_hash TEXT,
        success INTEGER NOT NULL, output TEXT, error TEXT, duration_ms INTEGER NOT NULL,
        created_at TEXT NOT NULL
      );
    """)
    return conn


def slugify(value: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", value.lower())[:60].strip("-")
    return slug or "skill-" + uuid.uuid4().hex[:8]


def skill_doc(skill: dict) -> str:
    # Agent Skills frontmatter names are identifiers, while ASF keeps the
    # original human-friendly name in its library and UI.
    front = {"name": slugify(skill["name"]), "description": skill["description"]}
    body = [
        "## Purpose",
        skill.get("description", "Reusable capability."),
        "",
        "## Agent instructions",
        skill.get("instructions") or "Follow the input and output contract below.",
        "",
        "## Input contract",
        "```json",
        json.dumps(skill.get("inputs", {}), ensure_ascii=False, indent=2),
        "```",
        "",
        "## Output contract",
        skill.get("expected_output") or "Return the result produced for the supplied input.",
    ]
    if skill.get("skill_type") in {"python", "hybrid"}:
        body.extend([
            "",
            "## Executable contract",
            "The Python implementation must expose `run(inputs: dict)` and return the result. Helper functions are allowed, but `run` must call them as needed. Do not use `main()` or printed text as the skill result.",
            "Runtime credentials are available through `from credentials import get_credential, CREDENTIALS` or directly as `get_credential(name)` and `CREDENTIALS`. Never hardcode credentials in source or ask users to put secrets in skill inputs.",
        ])
    return "---\n" + yaml.safe_dump(front, sort_keys=False).strip() + "\n---\n\n" + "\n".join(body) + "\n"


def _record(row: sqlite3.Row) -> dict:
    d = dict(row)
    d["metadata"] = json.loads(d["metadata"])
    d["content"] = json.loads(d["content"])
    return d


_SEARCH_STOPWORDS = {"a", "an", "and", "are", "as", "at", "be", "by", "for", "from", "how", "i", "in", "is", "it", "me", "of", "on", "or", "please", "that", "the", "this", "to", "with"}
_SEARCH_SYNONYMS = {
    "check": {"validate", "verify", "inspect", "test"},
    "convert": {"transform", "change", "translate"},
    "create": {"generate", "build", "make"},
    "extract": {"parse", "read", "retrieve"},
    "summarize": {"summary", "digest", "brief"},
    "search": {"find", "lookup", "locate"},
}
_SYNONYM_GROUPS = [{word, *synonyms} for word, synonyms in _SEARCH_SYNONYMS.items()]


def _search_tokens(text: str) -> set[str]:
    tokens = set(re.findall(r"[a-z0-9]+", text.lower())) - _SEARCH_STOPWORDS
    normalized = set()
    for token in tokens:
        if len(token) > 4 and token.endswith("ies"):
            token = token[:-3] + "y"
        elif len(token) > 4 and token.endswith("ing"):
            token = token[:-3]
        elif len(token) > 3 and token.endswith("s") and not token.endswith("ss"):
            token = token[:-1]
        normalized.add(token)
    return normalized


def _skill_search_score(query: str, record: dict) -> float:
    content = record.get("content", {})
    metadata = record.get("metadata", {})
    fields = [
        (record.get("name", ""), 4.0),
        (" ".join(metadata.get("tags", [])), 3.0),
        (record.get("description", ""), 2.0),
        (" ".join(str(content.get(key, "")) for key in ("instructions", "expected_output", "category")), 1.0),
    ]
    query_tokens = _search_tokens(query)
    if not query_tokens:
        return 0.0
    best = 0.0
    for text, weight in fields:
        field_tokens = _search_tokens(text)
        matched = set()
        for term in query_tokens:
            if term in field_tokens:
                matched.add(term)
                continue
            if any(term in group and field_tokens.intersection(group) for group in _SYNONYM_GROUPS):
                matched.add(term)
                continue
            if any(SequenceMatcher(None, term, word).ratio() >= 0.86 for word in field_tokens if min(len(term), len(word)) >= 5):
                matched.add(term)
        coverage = len(matched) / len(query_tokens)
        score = weight * coverage
        if query.lower().strip() in text.lower():
            score += weight
        best = max(best, score)
    return best


def search_skills(q: str = "", status: str = "", limit: int | None = None) -> list[dict]:
    """Rank local skill records by lexical relevance with lightweight synonym/fuzzy matching."""
    with connect() as conn:
        rows = conn.execute("SELECT * FROM skills ORDER BY updated_at DESC").fetchall()
    records = [_record(r) for r in rows]
    records = [r for r in records if not status or r["status"] == status]
    query = q.strip()
    if query:
        records = [( _skill_search_score(query, record), index, record) for index, record in enumerate(records)]
        records = [record for score, _, record in sorted(records, key=lambda item: (-item[0], item[1])) if score > 0]
    if limit is not None:
        records = records[:limit]
    return records


def list_skills(q: str = "", status: str = "") -> list[dict]:
    """Backward-compatible library listing, now relevance-ranked for queries."""
    return search_skills(q, status)


def get_skill(slug: str) -> dict | None:
    with connect() as conn:
        row = conn.execute("SELECT * FROM skills WHERE slug=?", (slug,)).fetchone()
        if not row:
            return None
        result = _record(row)
        result["history"] = [dict(v) for v in conn.execute("SELECT version,changed_at,actor,note FROM versions WHERE slug=? ORDER BY version DESC", (slug,))]
        result["audit"] = [dict(a) for a in conn.execute("SELECT action,detail,created_at FROM audit WHERE slug=? ORDER BY id DESC LIMIT 30", (slug,))]
        return result


def audit(slug: str | None, action: str, detail: dict) -> None:
    with connect() as conn:
        conn.execute("INSERT INTO audit(slug,action,detail,created_at) VALUES(?,?,?,?)", (slug, action, json.dumps(detail), now()))
    logger.info("skill_audit_recorded action=%s slug=%s", action, slug or "-")


def _skill_name_from_request(request: str) -> str:
    text = re.sub(r"\s+", " ", request).strip().rstrip(".!? ")
    match = re.search(r"\bskill\s+(?:for|to)\s+(.+)$", text, re.I)
    if match:
        text = match.group(1)
    else:
        text = re.sub(r"\s+(?:skill|capability)(?:\s+please)?$", "", text, flags=re.I)
        text = re.sub(r"^(?:please\s+)?(?:i\s+)?(?:want|need|create|make|build|generate)\s+(?:me\s+)?", "", text, flags=re.I)
        text = re.sub(r"^(?:a|an|the|reusable)\s+", "", text, flags=re.I)
    text = re.sub(r"^(?:a|an|the|for|to)\s+", "", text, flags=re.I)
    text = re.sub(r"\s+(?:that|which)\s+.*$", "", text, flags=re.I)
    text = re.sub(r"\s+with\s+.*$", "", text, flags=re.I).strip()
    words = text.split()
    actions = {"check": "Checker", "checking": "Checker", "validate": "Validator", "validating": "Validator", "calculate": "Calculator", "calculating": "Calculator", "parse": "Parser", "parsing": "Parser", "convert": "Converter", "converting": "Converter", "summarize": "Summarizer", "summarizing": "Summarizer", "format": "Formatter", "formatting": "Formatter", "extract": "Extractor", "extracting": "Extractor"}
    action = actions.get(words[0].lower()) if words else None
    if action and len(words) > 1:
        words = words[1:]
        if words[-1].lower().endswith("ies"):
            words[-1] = words[-1][:-3] + "y"
        elif words[-1].lower().endswith("s") and not words[-1].lower().endswith("ss"):
            words[-1] = words[-1][:-1]
        words.append(action)
    acronyms = {"json": "JSON", "api": "API", "csv": "CSV", "sql": "SQL", "html": "HTML", "xml": "XML", "url": "URL"}
    return " ".join(acronyms.get(word.lower(), word.capitalize()) for word in words) or "Reusable Skill"


def propose_skill(task: str, candidate: dict | None = None) -> dict:
    default_name = _skill_name_from_request(task)
    skill = dict(candidate) if candidate else {
        "name": default_name, "description": f"A reusable capability for: {task}",
        "skill_type": "instruction", "instructions": f"\nDefine a repeatable process for: {task}\nKeep request-specific values as inputs.",
        "code": "", "inputs": {"user_input": {"type": "string", "default": ""}}, "expected_output": "A useful result for the supplied input.",
        "dependencies": [], "permissions": [], "tags": [], "category": "general",
        "tests": [{"name": "Original task", "inputs": {"user_input": task}, "expected": ""}], "tools": []
    }
    name = skill.get("name")
    if not isinstance(name, str) or not name.strip() or name.strip().lower() in {"new reusable capability", "new skill", "skill"}:
        skill["name"] = default_name
    skill.setdefault("description", f"A reusable capability for: {task}")
    skill.setdefault("skill_type", "instruction")
    skill.setdefault("code", "")
    skill.setdefault("instructions", "")
    skill.setdefault("tests", [])
    skill.setdefault("inputs", {})
    draft_id = uuid.uuid4().hex
    DRAFTS[draft_id] = {"id": draft_id, "request": task, "skill": skill, "attempts": []}
    logger.info(
        "skill_draft_created draft_id=%s stored=%s skill_type=%s skill_name=%s request_chars=%s field_count=%s",
        draft_id, DRAFTS.get(draft_id) is not None, skill.get("skill_type"), skill.get("name"), len(task), len(skill),
    )
    return DRAFTS[draft_id]


def python_entrypoint_error(code: str) -> str | None:
    try:
        parsed = ast.parse(code)
    except SyntaxError as exc:
        return f"Python source has a syntax error: {exc.msg}."
    entry = next((node for node in parsed.body if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name == "run"), None)
    if entry is None or isinstance(entry, ast.AsyncFunctionDef) or not entry.args.args:
        return "Python skills must define a synchronous run(inputs) function that returns the skill result; main() or print-only source is not a valid entry point."
    if not any(isinstance(node, ast.Return) for node in ast.walk(entry)):
        return "The run(inputs) function must return a result; print-only code is not a usable skill implementation."
    return None


def test_code(code: str, inputs: dict, slug: str | None = None) -> dict:
    """Run skill code through the configured Docker or local child-process backend."""
    if not code.strip():
        logger.warning("skill_test_rejected slug=%s reason=empty_source", slug or "-")
        return {"success": False, "error": "No Python source provided.", "stdout": "", "stderr": "", "exit_code": None, "duration_ms": 0, "source_hash": ""}
    contract_error = python_entrypoint_error(code)
    if contract_error:
        return {"success": False, "status": "failed", "error": contract_error, "stdout": "", "stderr": "", "exit_code": 1, "duration_ms": 0, "source_hash": hashlib.sha256(code.encode()).hexdigest()}
    backend = sandbox_backend()
    if backend not in {"docker", "local"}:
        source_hash = hashlib.sha256(code.encode()).hexdigest()
        return {"success": False, "status": "configuration_error", "sandbox_backend": backend,
                "error": sandbox_warning(backend), "stdout": "", "stderr": "", "exit_code": None,
                "duration_ms": 0, "source_hash": source_hash}
    docker = shutil.which("docker") if backend == "docker" else None
    if backend == "docker" and not docker:
        source_hash = hashlib.sha256(code.encode()).hexdigest()
        logger.warning("skill_test_unavailable slug=%s reason=docker_not_installed source_sha256=%s", slug or "-", source_hash)
        return {"success": False, "status": "sandbox_unavailable", "sandbox_backend": backend, "error": "Docker is not installed. Install it or set ASF_SANDBOX_BACKEND=local to run skill code in a Windows child process.", "stdout": "", "stderr": "", "exit_code": None, "duration_ms": 0, "source_hash": source_hash}
    source_hash = hashlib.sha256(code.encode()).hexdigest()
    start = time.monotonic()
    logger.info("skill_test_started slug=%s source_chars=%s source_sha256=%s", slug or "-", len(code), source_hash)
    sandbox_root = ROOT / "data" / "sandbox"
    sandbox_root.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="asf-skill-", dir=sandbox_root) as folder:
        work = Path(folder)
        (work / "skill.py").write_text(code, encoding="utf-8")
        credential_values = load_credential_values()
        (work / "inputs.json").write_text(json.dumps({"inputs": inputs, "credentials": credential_values}), encoding="utf-8")
        runner = """import contextlib, io, json, runpy, sys, types
with open(sys.argv[2], encoding='utf-8') as input_file:
    config = json.load(input_file)
inputs = config.get('inputs', {})
credentials = config.get('credentials', {})
def get_credential(name):
    if name not in credentials:
        raise KeyError('Credential is not configured: ' + str(name))
    return credentials[name]
credential_module = types.ModuleType('credentials')
credential_module.get_credential = get_credential
credential_module.CREDENTIALS = credentials
sys.modules['credentials'] = credential_module
ns = runpy.run_path(sys.argv[1])
ns['get_credential'] = get_credential
ns['CREDENTIALS'] = credentials
captured_out, captured_err = io.StringIO(), io.StringIO()
try:
    run = ns.get('run')
    if not callable(run):
        raise TypeError('Python skill must define run(inputs).')
    with contextlib.redirect_stdout(captured_out), contextlib.redirect_stderr(captured_err):
        value = run(inputs)
    if value is None:
        raise ValueError('run(inputs) returned no result. Return a JSON-serializable value instead of relying on print output.')
    json.dumps(value)
    envelope = {'result': value, 'user_stdout': captured_out.getvalue(), 'user_stderr': captured_err.getvalue()}
except Exception as exc:
    envelope = {'result': None, 'user_stdout': captured_out.getvalue(), 'user_stderr': captured_err.getvalue(), 'exception': f'{type(exc).__name__}: {exc}'}
print(json.dumps(envelope))"""
        # Omit --network so the container uses Docker's default network and
        # Python skills can call external APIs when Docker permits outbound access.
        if backend == "docker":
            command = [docker, "run", "--rm", "--read-only", "--user", "65534:65534",
                       "--memory", "128m", "--cpus", "0.5", "--pids-limit", "32", "--cap-drop", "ALL",
                       "--security-opt", "no-new-privileges", "--tmpfs", "/tmp:rw,noexec,nosuid,size=16m",
                       "--mount", f"type=bind,src={work.resolve()},dst=/work,readonly", "python:3.12-alpine", "python", "-I", "-c", runner,
                       "/work/skill.py", "/work/inputs.json"]
            run_kwargs = {"capture_output": True, "text": True, "timeout": 15, "check": False}
        else:
            command = [sys.executable, "-I", "-c", runner, str(work / "skill.py"), str(work / "inputs.json")]
            run_kwargs = {"capture_output": True, "text": True, "timeout": 15, "check": False,
                          "cwd": str(work), "env": _local_runner_environment()}
        try:
            proc = subprocess.run(command, **run_kwargs)
            stdout, stderr, code_exit = proc.stdout[:MAX_OUTPUT], proc.stderr[:MAX_OUTPUT], proc.returncode
            lower_error = stderr.lower()
            engine_unavailable = backend == "docker" and code_exit != 0 and ("docker api" in lower_error or "dockerdesktoplinuxengine" in lower_error or "cannot connect to the docker daemon" in lower_error)
            returned = None
            user_stdout = user_stderr = ""
            runtime_error = None
            if code_exit == 0:
                try:
                    envelope = json.loads(stdout)
                    returned = envelope.get("result")
                    user_stdout = envelope.get("user_stdout", "")
                    user_stderr = envelope.get("user_stderr", "")
                    runtime_error = envelope.get("exception")
                    stdout = user_stdout
                    if not runtime_error and returned is None:
                        runtime_error = "ValueError: run(inputs) returned no result; return a JSON-serializable value."
                    if runtime_error:
                        code_exit = 1
                        stderr = runtime_error
                except (json.JSONDecodeError, AttributeError):
                    returned = None
                    code_exit = 1
                    stderr = "Sandbox returned an invalid result envelope."
            result = {"success": code_exit == 0, "status": "passed" if code_exit == 0 else "sandbox_unavailable" if engine_unavailable else "failed", "sandbox_backend": backend,
                      "inputs": inputs, "return_value": returned, "stdout": stdout, "stderr": stderr,
                      "user_stderr": user_stderr, "exit_code": code_exit,
                      "error": None if code_exit == 0 else ("The Docker command is installed, but its engine is not running. Start Docker Desktop, wait until its engine is ready, then run the test again. The skill code was not executed." if engine_unavailable else (stderr or f"Sandbox exited with status {code_exit}")),
                      "duration_ms": int((time.monotonic()-start)*1000), "source_hash": source_hash}
        except subprocess.TimeoutExpired as exc:
            result = {"success": False, "status": "timeout", "sandbox_backend": backend, "stdout": (exc.stdout or "")[:MAX_OUTPUT], "stderr": (exc.stderr or "")[:MAX_OUTPUT],
                      "exit_code": None, "error": f"{'Local runner' if backend == 'local' else 'Sandbox'} timed out after 15 seconds.", "duration_ms": 15000, "source_hash": source_hash}
    with connect() as conn:
        conn.execute("INSERT INTO executions(slug,source_hash,success,output,error,duration_ms,created_at) VALUES(?,?,?,?,?,?,?)",
                     (slug, source_hash, int(result["success"]), result["stdout"], result["error"], result["duration_ms"], now()))
        if slug:
            conn.execute("UPDATE skills SET last_test=?,last_execution=? WHERE slug=?", (json.dumps(result), "passed" if result["success"] else "failed", slug))
    log_method = logger.info if result["success"] else logger.warning
    log_method(
        "skill_test_finished slug=%s backend=%s status=%s success=%s duration_ms=%s source_sha256=%s",
        slug or "-", backend, result.get("status", "failed"), result["success"], result["duration_ms"], source_hash,
    )
    return result


def promote(draft: dict, actor: str = "user", prevalidated: bool = False) -> dict:
    skill = draft["skill"]
    if not prevalidated and skill.get("skill_type") in {"python", "hybrid"}:
        run = test_code(skill.get("code", ""), draft.get("accept_inputs", {"user_input": draft["request"]}))
        if not run["success"]:
            logger.warning("skill_promotion_blocked slug=%s reason=python_test_failed", slugify(skill.get("name", "skill")))
            return {"status": "test_failed", "test": run}
    slug = slugify(skill["name"])
    content = json.dumps(skill)
    metadata = json.dumps({k: skill.get(k) for k in ("inputs", "expected_output", "dependencies", "permissions", "tags", "category", "tests", "tools")})
    doc = skill_doc(skill)
    folder = APPROVED / slug
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "SKILL.md").write_text(doc, encoding="utf-8")
    if skill.get("code"):
        (folder / "skill.py").write_text(skill["code"], encoding="utf-8")
    with connect() as conn:
        previous = conn.execute("SELECT * FROM skills WHERE slug=?", (slug,)).fetchone()
        version = (previous["version"] + 1) if previous else 1
        created = previous["created_at"] if previous else now()
        conn.execute("INSERT OR REPLACE INTO skills VALUES(?,?,?,?,?,?,?,?,?,?,?,?)", (slug, skill["name"], skill["description"], skill["skill_type"], "approved", version, content, metadata, created, now(), None, "pending"))
        conn.execute("INSERT INTO versions(slug,version,content,metadata,changed_at,actor,note) VALUES(?,?,?,?,?,?,?)", (slug, version, content, metadata, now(), actor, "Approved reviewed candidate"))
        conn.execute("INSERT INTO audit(slug,action,detail,created_at) VALUES(?,?,?,?)", (slug, "approved", json.dumps({"version": version, "source_hash": hashlib.sha256(skill.get("code", "").encode()).hexdigest()}), now()))
    logger.info("skill_approved slug=%s version=%s skill_type=%s", slug, version, skill.get("skill_type"))
    return {"status": "approved", "skill": get_skill(slug)}


def update_skill(slug: str, content: dict, actor: str = "user", inputs: dict | None = None) -> dict:
    old = get_skill(slug)
    if not old:
        return None
    skill = {**old["content"], **content}
    test_inputs = inputs
    if test_inputs is None:
        tests = skill.get("tests", [])
        test_inputs = tests[0].get("inputs", {}) if tests and isinstance(tests[0], dict) else {"user_input": "revision regression"}
    draft = {"skill": skill, "request": "revision", "accept_inputs": test_inputs}
    if skill.get("skill_type") in {"python", "hybrid"}:
        run = test_code(skill.get("code", ""), draft["accept_inputs"])
        if not run["success"]:
            logger.warning("skill_update_blocked slug=%s reason=python_test_failed", slug)
            return {"status": "test_failed", "test": run}
    return promote(draft, actor, prevalidated=True)


def deprecate(slug: str) -> dict | None:
    with connect() as conn:
        cur = conn.execute("UPDATE skills SET status='deprecated',updated_at=? WHERE slug=?", (now(), slug))
        if not cur.rowcount:
            logger.warning("skill_deprecation_not_found slug=%s", slug)
            return None
        conn.execute("INSERT INTO audit(slug,action,detail,created_at) VALUES(?,?,?,?)", (slug, "deprecated", "{}", now()))
    logger.info("skill_deprecated slug=%s", slug)
    return get_skill(slug)


def delete_deprecated(slug: str) -> bool | None:
    """Permanently remove a deprecated skill and its persisted artifacts."""
    folder = APPROVED / slug
    with connect() as conn:
        row = conn.execute("SELECT status FROM skills WHERE slug=?", (slug,)).fetchone()
        if not row:
            return None
        if row["status"] != "deprecated":
            return False
        conn.execute(
            "INSERT INTO audit(slug,action,detail,created_at) VALUES(?,?,?,?)",
            (slug, "deleted", "{}", now()),
        )
        conn.execute("DELETE FROM executions WHERE slug=?", (slug,))
        conn.execute("DELETE FROM versions WHERE slug=?", (slug,))
        conn.execute("DELETE FROM skills WHERE slug=?", (slug,))
    if folder.exists():
        shutil.rmtree(folder)
    logger.info("deprecated_skill_deleted slug=%s", slug)
    return True


def approved_skill_directories() -> list[str]:
    return ["/skills/approved/"] if approved_skill_files() else []


def approved_skill_files() -> dict[str, str]:
    """Expose only approved SKILL.md instructions through the virtual backend."""
    files: dict[str, str] = {}
    for skill_md in APPROVED.glob("*/SKILL.md"):
        record = get_skill(skill_md.parent.name)
        if record and record["status"] == "approved":
            virtual_path = "/skills/approved/" + skill_md.parent.name + "/SKILL.md"
            files[virtual_path] = {"content": skill_md.read_text(encoding="utf-8"), "encoding": "utf-8"}
    return files
