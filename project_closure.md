# Project Closure — Agent Skill Foundry

**Student:** Sanath Goutham · Reg. No. 08P241272300047
**Programme:** M.Sc. Computer Science, Karnataka State Open University, Mysore
**Guide:** Dr. Naveen Kumar C. G., Associate Professor, Dept. of Studies in Computer Science, KSOU
**Project title:** Agent Skill Foundry: A Dynamic Skill Lifecycle Management Framework for Agentic AI Systems
**Closed:** December 2026

---

## What this project was

Agent Skill Foundry (ASF) is a local-first web application that solves a specific gap in agentic AI systems: when an agent solves a task well, nothing captures that procedure for reuse. The next time the same task comes up, the agent starts from scratch.

ASF closes that gap with an explicit skill lifecycle. Skills pass through authoring, review, sandbox testing, explicit human approval, versioning, and eventual deprecation, all governed by a persistent audit trail. Two separate workspaces keep concerns apart: **Skill Foundry** is where capabilities are created and managed; **Skill Runner** is where approved skills get used to handle real tasks.

---

## What was actually built and shipped

### Core application
A single-process Python web application (`run.py` → `app.py`) served over FastAPI/Uvicorn with three browser pages: Foundry (`/foundry`), Runner (`/runner`), and a log dashboard (`/logs`).

### Skill lifecycle engine (`skills.py`)
- SQLite persistence for skills, versions, audit entries, and execution records
- Full lifecycle states: draft → review → approved → deprecated
- Versioned approval: each acceptance writes a new version record; previous versions remain in the audit trail
- Agent-assisted revision flow: Foundry proposes a field-by-field diff; the user applies it explicitly, triggering sandbox validation before the new version is saved

### Two-workspace agent architecture (`agent.py`)
- **Foundry agent**: scoped to lifecycle tools only — draft proposal, skill listing, optional web search for research; cannot execute approved skills
- **Runner agent**: scoped to task tools and approved-skill execution; cannot create, approve, or deprecate skills
- Role boundaries enforced at tool registration, not just at the prompt level
- Volatile in-memory histories (bounded to 20 messages per workspace) with separate clear actions

### LLM provider system (`llm_provider.py`)
- Multi-profile model picker supporting any OpenAI-compatible endpoint and Azure OpenAI
- Profiles configurable via UI settings dialog or `ASF_MODELS` JSON in `.env`
- Reasoning-model detection for `gpt-5`, `o1`, `o3`, `o4` prefix names (uses `max_completion_tokens`, omits `temperature`)
- API keys stored only in environment variables; never sent to the browser

### Python skill sandbox
- Configurable `docker` (default) or `local` backend via `ASF_SANDBOX_BACKEND`
- 15-second execution timeout in both modes
- Docker mode applies container resource and filesystem restrictions
- Local mode runs as a child process — useful for Windows API access, explicitly not an isolation boundary
- Skills must expose `run(inputs: dict)` returning a JSON-serialisable result

### Approved skill retrieval
- Local token-overlap and fuzzy matching over skill metadata and instructions
- Weighted field scoring (name, tags, description, instructions) with a small synonym dictionary
- No embedding model or vector database required; runs entirely on-process

### Observability (`observability.py`)
- Rotating file log at `data/logs/asf.log` (20 MiB per file, five backups)
- UUID request-ID middleware; every HTTP response carries `X-Request-ID`
- Log dashboard with file selector, parsed viewer, and downloadable HTML snapshot
- Per-request metrics: agent runs, model calls, provider-reported token counts, tool run/failure counts

### Front-end
- `templates/index.html` + `static/app.js`: two-pane Foundry UI with live draft streaming, field-by-field draft progress, review card, sandbox test output, and critique panel
- `templates/runner.html` + `static/runner.js`: task-focused Runner UI
- Dark/light theme toggle persisted to `localStorage`
- Purpose-built Markdown renderer (no external library dependency in the browser)

### Credential management
- `credentials.json` holds named placeholders committed to version control
- `credentials.local.json` holds real values and is git-ignored
- Skills call `get_credential("API_KEY")` at runtime; secrets never appear in skill source or test inputs

### Approved skills shipped with the project

| Slug | Type | Purpose |
|---|---|---|
| `basic-python-calculator` | Python | Add, subtract, multiply, divide with structured JSON I/O |
| `json-validator` | Python | Parse JSON, report syntax errors and duplicate keys, optionally infer schema |
| `wttr-in-weather-markdown` | Python | City weather lookup via wttr.in, returns Markdown |
| `create-servicenow-incident-ticket` | Python | POST a new incident to a ServiceNow instance via Basic Auth |
| `servicenow-inc-status` | Python | Query incident status from a ServiceNow instance |

### Test suite
Covers agent helpers, app routes (Foundry and Runner isolation), role-specific tool boundaries, draft review and approval, skill versioning and audit records, agent skill selection and progress labels, Python sandbox outcomes, and log dashboard behavior. Live tests (opt-in via `ASF_LIVE_TESTS=1`) send bounded real requests to the configured provider.

---

## Design decisions worth noting

**Two workspaces, one process.** Separating Foundry and Runner into distinct pages, routes, agent instances, and tool sets was the main architectural decision after the initial prototype. It makes the intent of each workspace unambiguous and allows tool boundaries to be enforced structurally rather than relying on the prompt alone.

**Explicit approval gate.** Python skills require a passing sandbox test whose recorded source matches the current code before they can be accepted. Changing code after testing invalidates the prior result. This keeps the lifecycle honest: approval cannot silently cover a draft that was never validated.

**Local retrieval without embeddings.** The synopsis listed ChromaDB as a possible technology. The implemented retrieval uses token overlap and fuzzy matching with field weights. It runs entirely in-process, needs no external service, and is sufficient for a small approved-skill library. The limitation is acknowledged: it misses conceptual synonymy that an embedding model would catch.

**Credential indirection.** Skills reference named credentials (`get_credential(...)`) rather than holding values. This separates the committed skill definition from the local secret, which matters when skills are shared or versioned across environments.

---

## What was explicitly left out of scope

- No foundation model training
- No commercial skill marketplace
- No unrestricted autonomous skill creation (Runner can suggest going to Foundry; it cannot create or approve)
- No persistent chat transcripts (conversations are process-memory only)
- No multi-user authentication or tenant isolation (designed for a single local user)
- No semantic/vector retrieval (lexical approximation only, as noted above)
- No measured baseline-versus-ASF comparative evaluation (the protocol was designed; execution was deferred)

---

## Outcomes

The project delivered a working local prototype that demonstrates the full skill lifecycle end-to-end: conversational drafting, human-in-the-loop review, sandbox validation, versioned approval, audit trail, and retrieval-driven execution. Five real skills were authored, tested, and approved through the system itself. The report, synopsis, and all KSOU submission requirements are complete.

The exam is done. The build holds up.

---

## Repository layout at closure

```
asf/
  app.py                  FastAPI routes, provider config, workspace state
  agent.py                Foundry and Runner agent setup, tools, event translation
  skills.py               Skill lifecycle, SQLite, sandbox execution
  llm_provider.py         Model profile system, LangChain client factory
  observability.py        Logging, rotating file handler, request-ID middleware
  run.py                  Entry point
  credentials.json        Named credential placeholders (committed)
  credentials.local.json  Local credential values (git-ignored)
  templates/              index.html, runner.html, logs.html
  static/                 app.js, runner.js, styles.css, theme.js, asf-mark.svg
  skills/approved/        Five approved SKILL.md + skill.py directories
  data/skills.sqlite      Persistent lifecycle records
  data/logs/asf.log       Rotating application log
  tests/                  Pytest suite (offline + opt-in live)
  doc/                    technical_readme.md, change_proposal.md, PPT, Report
  pyproject.toml          Dependency and test configuration
  requirements.txt        Pip-installable dependency lock
  .env.example            Non-secret configuration template
```

---

*This project is complete. No further active development is planned.*
