# ASF MSc Fourth-Semester Project Report Brief

## Purpose and status
Prepare a 60–70 page MSc Computer Science fourth-semester project report for ASF. This file records the instructor's requirements and the useful structural pattern extracted from the supplied sample report. It is a preparation brief, not the final report. Project facts must be confirmed before drafting; do not copy the sample student's identity, title, technical details, results, references, research publication, or plagiarism pages.

## Binding instructor instructions
- Use Times New Roman throughout.
- Main headings: 16 pt; subheadings: 14 pt; body: 12 pt.
- Justify body content.
- Use 1-inch margins on all sides and 1.5 line spacing.
- Keep paragraph spacing, indentation, and alignment consistent; avoid extra blank lines.
- Put page numbers consistently in the footer.
- Number, title, align, and place tables and figures appropriately; refer to each in the text.
- Keep references/bibliography consistent in the prescribed style (style not yet supplied).
- Apply one consistent format throughout. Do not use unrelated web templates. The class-provided guidelines and sample are primary references.
- Correct and proofread the document; do not resend an uncorrected draft.
- Synopsis submission in DAP (KSOU App) is mandatory and its status must be updated in the designated Google Sheet. Preparing/sending a synopsis alone does not count as portal submission.

## Sample-derived structure
The supplied sample is an MSc Computer Science project report from Karnataka State Open University. It has useful content components, but has numerous section breaks and variable margins; it should guide content sequence rather than override the instructor's explicit uniform formatting rules.

Suggested front matter (subject to official KSOU format):
1. Title page
2. Project approval proforma
3. Guide certificate
4. Chairperson certificate
5. Student declaration
6. External examiner/viva certificate
7. Acknowledgement
8. List of figures
9. List of tables
10. Contents
11. Abstract

Suggested report chapters:
1. Introduction: overview, problem statement, significance, objectives, methodology, report organization
2. Literature survey
3. System requirements and specifications
4. System analysis: existing system and limitations; proposed system and advantages
5. System design: architecture, use cases, workflow, modules/models as applicable
6. Implementation: modules, algorithms, tools, and relevant code explanation
7. Testing: testing methods and test cases
8. Novelty of proposed system and future enhancement
9. Findings and conclusion

Back matter, only where applicable and supported:
- Bibliography/references
- Appendices, such as genuine screenshots and abbreviations
- Research paper publication details only if an actual publication exists and is required
- Similarity/originality report only if actually generated and required; never fabricate one

## Project-specific information still needed
- What does “ASF” stand for, and what exact project title is approved/proposed?
- What does the project do; who are its users and what problem does it solve?
- Is it software, hardware, research, or another kind of project? What technologies and tools were actually used?
- What implementation artifacts, screenshots, code, datasets, test results, or evaluation evidence are available?
- Student name, register number, study cycle/year, guide name/designation, department, and submission date (confirm each intended detail).
- Any official synopsis, approved proposal, prescribed KSOU report format/rubric, reference style, class materials, or mandatory chapter requirements to follow?
- Does the final 60–70-page count include front matter and appendices?
- Has the synopsis already been submitted in the DAP app and its status recorded in the Google Sheet?

## Integrity and evidence rules for drafting
- Do not invent approval, certificates/signatures, experiments, sample sizes, metrics, test outcomes, implementation features, publication details, plagiarism results, or references.
- Mark unknown items for confirmation rather than guessing.
- Base the report on the student's real project artifacts and verified sources. Distinguish implemented features from proposed future work.
- Target 60–70 pages after pagination while keeping the report substantive, not padded.

## Confirmed from the submitted synopsis
Source: `D:/SanathGouthamINSPIRON/MSc/4th/Project/Project_Synopsis_Agent_Skill_Foundry.pdf` (13 pages; synopsis).

- Approved/proposed title: **Agent Skill Foundry: A Dynamic Skill Lifecycle Management Framework for Agentic AI Systems**.
- Degree/institution stated: M.Sc. Computer Science, Karnataka State Open University, Mysore.
- Student: **Sanath Goutham**, Reg. No. **08P241272300047**.
- Guide: **Dr. Naveen Kumar C. G.**, Associate Professor, Department of Studies in Computer Science, KSOU, Manasagangothri, Mysore-570006.
- Synopsis date: **September 2026**.
- Problem: agentic systems do not systematically turn successful task procedures into reusable capabilities; candidate skills need validation; retrieval must scale beyond keyword-only matching; skills need lifecycle evolution and governance.
- Proposed framework lifecycle: task analysis/discovery; acquisition or creation; validation; persistent repository and semantic retrieval; execution; outcome/feedback tracking; versioned evolution; governance/audit.
- Intended lifecycle states include draft, validation pending, approved, active, needs improvement, deprecated, and archived.
- Intended technology options listed: Python 3.12+, FastAPI, Pydantic, SQLite, ChromaDB or compatible vector store, Pytest, Docker, Typer, and an OpenAI/Gemini/Ollama-compatible LLM. The synopsis lists alternatives; actual choices must be confirmed.
- Planned methodology: iterative Agile development; unit, integration, and end-to-end scenario testing; compare a baseline agent without persistent skill reuse against an ASF-assisted system. Proposed measures include task success, skill reuse, retrieval relevance, latency, and improvement across versions.
- Expected outputs: Python framework, skill schema, repository/retrieval, acquisition and validation pipeline, execution interface, feedback/evolution, governance, API/CLI, demonstration app, automated tests, documentation.
- Scope exclusions: no foundation-model training from scratch, commercial skill marketplace, or unrestricted autonomous learning without lifecycle controls. Arbitrary generated executable content is not presumed safe.
- Future scope in synopsis: skill composition, distributed controlled sharing, enterprise access control/policy enforcement, utility-based ranking, duplicate detection, pruning, regression evaluation, advanced evolution.
- Synopsis references are provisional leads only; bibliographic records and source validity must be verified before inclusion in the final report.

## Remaining unknowns from synopsis
Implementation status, final stack/provider, actual architecture and data model, working demonstrations/screenshots, test suite and test outcomes, evaluation design and observed data, limitations discovered, final results/conclusions, publication status, required official formatting details beyond instructor note, whether front matter/appendices count toward page target, and DAP/Google Sheet submission status remain unconfirmed.

## Repository inspection: implemented project evidence
Repository inspected on 2026-11-01. Findings are from the code, project documentation, approved skill files, and a read-only inventory of the existing SQLite database. The test suite was not run in this inspection.

### Implemented prototype
- Local single-process web application with separate **Skill Foundry** and **Skill Runner** workspaces, separate role-specific prompts/tool boundaries, routes, and volatile conversation histories.
- Framework: Python 3.12+, FastAPI/Starlette/Uvicorn, Jinja2, Pydantic request models, Deep Agents, LangChain ChatOpenAI, and optional Tavily search. Model connections support OpenAI-compatible endpoints and Azure OpenAI profiles; README also documents an Azure demo provider path.
- Skill lifecycle includes draft creation, review/edit, testing, explicit approval, version snapshots, deprecation, audit entries, approved-skill lookup, execution records, and an agent-proposed edit flow that requires user application.
- Persistence uses SQLite tables for current skills, versions, governance/audit records, and execution attempts, alongside approved skill folders containing Agent Skills-style `SKILL.md` and optional `skill.py` files. Drafts and chat histories are process-memory only.
- Python/hybrid skills run in a child process through configurable Docker (default) or local backends. The implementation enforces a 15-second timeout and captures results/output. Docker applies container restrictions; local mode executes with the current Windows user's permissions and is not an isolation boundary.
- Retrieval in current code is local metadata and case-insensitive text/substring matching. It does **not** implement semantic embeddings, ChromaDB, a vector database, or measured semantic relevance. The synopsis lists those as a possible technology choice, not confirmed implementation.
- Current approved-skill directory contains calculator, JSON validator, city weather lookup, and Basic Auth POST API caller skills; the SQLite record marks the API caller deprecated. This is sample/demo skill data, not a measured evaluation set.
- Existing tests cover agent helpers, app routes, skill lifecycle, sandbox execution, and logging/dashboard behavior, with opt-in live-provider tests. The README/technical readme documents a prior offline run as 78 passed and 2 live tests skipped; this inspection did not rerun or independently verify that result. Do not present it as a run performed for this report.
- The current database contains skill/version/audit/execution records. These operational records are not a controlled baseline comparison and should not be converted into performance claims without a documented evaluation protocol and confirmed task/result mapping.

### Report content and evidence controls
- Describe the delivered system as a local-first prototype, and distinguish implemented functionality from the synopsis's target design and future enhancements.
- Do not claim semantic retrieval, vector search, measured improvements, performance superiority, or a completed baseline-versus-ASF study unless further evidence is supplied.
- Use the existing test files to describe test design/coverage. Label outcomes as unverified unless a test run is performed and its output is recorded.
- Omit a research-publication section: student confirms there is no publication and it is not required.
- Student confirms DAP synopsis submission and Google Sheet update are complete.
- Student confirms the 60–70 page target includes front matter and appendices.

## Remaining report completion tasks
- Insert genuine interface screenshots and safe demo evidence.
- Confirm certificate wording/signatures and add a personal acknowledgement.
- Complete the test/evaluation #TODO sections later with the guide; do not prioritize a pytest count or invent a comparative result.
- Refresh the Word contents field, inspect final pagination, and confirm the exact submission date before printing.

## User clarifications received
- Student confirms the code and documentation in this project directory are the project implementation source; no need to prioritize reporting pytest counts. Include a concise verification coverage section with #TODO for later completion with the assistant.
- Student explicitly marks the baseline-versus-ASF evaluation as #TODO.
- No research paper has been published; publication details are not required and are omitted.
- Front matter and appendices are included in the 60–70 page target.
- Synopsis submission in DAP and Google Sheet update are complete.
- Report is needed within about one week; the first draft is requested today. Exact deadline date was not supplied; the draft cover uses November 2026.

## KSOU web guidance checked for the draft
- KSOU's official M.Sc. Computer Science programme guide describes system-based project sections (introduction, literature survey/related work, outline of solution, results/discussion, conclusion/future work, references), hierarchical chapter/section numbering, Times New Roman 12 pt, 1.5 spacing, and numbered/titled pages, figures, tables, and algorithms. It gives a numeric reference example with authors/title/publication/volume/issue/year, but does not name a formal citation standard.
- The instructor's later formatting note controls heading sizes (16/14), 1-inch margins, and justified body text. The report uses numbered in-text citations and a consistent numbered reference list modeled on the KSOU guide's example, with URLs/access dates for web documentation.
- Primary official guide URL: https://app.ksoumysuru.ac.in/Website_Documents/PROGRAMME%20GUIDE/MSC-Computer%20Science%20Unit%20wise%20CBCS%20-final%20syllabus%20and%20program%20guide%20%281%29.pdf

## Draft artifact status
- First report DOCX created in the project root on 1 November 2026.
- The DOCX is set to A4, one-inch margins, Times New Roman, instructor heading/body sizes, justified body text, 1.5 spacing, page-number field, and an updateable Word contents field.
- Exact rendered page count and page-by-page visual QA remain unconfirmed: the bundled renderer cannot find LibreOffice (`soffice.exe`) in this environment. Refresh the contents field and verify pagination/layout in Microsoft Word before printing.
- The report retains #TODO markers for certificates/acknowledgement, screenshots, test notes, and the comparative evaluation. No measured improvement is claimed.
