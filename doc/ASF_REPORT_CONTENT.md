# PROJECT APPROVAL PROFORMA
Project title: Agent Skill Foundry: A Dynamic Skill Lifecycle Management Framework for Agentic AI Systems

Name of the student: Sanath Goutham

Register number: 08P241272300047

Programme: M.Sc. Computer Science, Fourth Semester

Guide: Dr. Naveen Kumar C. G., Associate Professor

Department: Department of Studies in Computer Science, Karnataka State Open University, Mysuru

Project dates: #TODO Add the dates approved by the department.

Approval decision: #TODO To be completed by the department.

Signature of student: ____________________    Date: __________

Signature of guide: ______________________    Date: __________

For office use: __________________________________________________________

PAGEBREAK
# GUIDE CERTIFICATE
This is to certify that the project report entitled “Agent Skill Foundry: A Dynamic Skill Lifecycle Management Framework for Agentic AI Systems” is submitted by Sanath Goutham (Register No. 08P241272300047) in partial fulfilment of the requirements for the award of the degree of Master of Science in Computer Science, Karnataka State Open University, Mysuru. The project work described in this report was carried out under my guidance.

Place: Mysuru    Date: __________________

Signature of the Guide: ______________________________

Dr. Naveen Kumar C. G., Associate Professor, Department of Studies in Computer Science, Karnataka State Open University, Mysuru.

#TODO Guide to review and sign. Confirm official certificate text and designation before printing.

PAGEBREAK
# CHAIRPERSON CERTIFICATE
This is to certify that the project report entitled “Agent Skill Foundry: A Dynamic Skill Lifecycle Management Framework for Agentic AI Systems” submitted by Sanath Goutham (Register No. 08P241272300047) has been prepared as part of the M.Sc. Computer Science project work under the guidance of Dr. Naveen Kumar C. G., Department of Studies in Computer Science, Karnataka State Open University, Mysuru.

Place: Mysuru    Date: __________________

Signature of the Chairperson: _________________________

Department of Studies in Computer Science, Karnataka State Open University, Mysuru.

#TODO Department to confirm certificate wording and signatory.

PAGEBREAK
# DECLARATION
I, Sanath Goutham, bearing Register No. 08P241272300047, hereby declare that the project report entitled “Agent Skill Foundry: A Dynamic Skill Lifecycle Management Framework for Agentic AI Systems” is submitted by me in partial fulfilment of the requirements for the award of the degree of Master of Science in Computer Science at Karnataka State Open University, Mysuru.

I understand that the final report must accurately represent the project implementation and cite material drawn from other sources. I will review every marked #TODO, verify all factual statements and references, and obtain the required institutional approvals before submitting the final copy.

Place: __________________    Date: __________________

Signature of the Student: ____________________________

Sanath Goutham    Register No. 08P241272300047

PAGEBREAK
# ACKNOWLEDGEMENT
#TODO Replace with a personal acknowledgement. Name only people and institutions whose contributions you wish to acknowledge, and confirm titles before printing.

Sanath Goutham    Register No. 08P241272300047

PAGEBREAK
# ABSTRACT
Agentic artificial intelligence applications combine a language model with tools and application logic to complete multi-step tasks. A procedure that works during one interaction may not remain available as a reusable capability in a later interaction. At the same time, a generated procedure cannot be trusted merely because it is well formed. This project presents Agent Skill Foundry (ASF), a local-first prototype for creating, reviewing, testing, approving, executing, versioning, and deprecating reusable agent skills.

The implemented system is a Python web application with two workspaces. Skill Foundry supports skill proposal and lifecycle management. Skill Runner handles user tasks and can load approved skills and execute approved Python or hybrid skills. The application uses FastAPI for HTTP and streaming routes, Deep Agents and LangChain for agent orchestration and model integration, SQLite for lifecycle records, and a filesystem repository for approved skill artifacts. Skill candidates are reviewed before promotion. Executable skills are tested in a child process through a configurable Docker or local backend; passing validation is required for approval or code revision. Version snapshots and lifecycle events are recorded in SQLite.

The current prototype uses local metadata and text matching for discovery; semantic embedding search and ChromaDB proposed in the synopsis are not implemented. Conversation and draft state remain in process memory. The project includes automated test files covering application routes, agent helpers, lifecycle behavior, sandbox handling, and logging. Formal test results and the planned controlled comparison between a baseline agent and ASF are intentionally left as #TODO items for later completion. Accordingly, this report describes the implemented architecture and verification plan without claiming measured performance gains.

Keywords: Agentic AI, reusable skills, skill lifecycle, human review, validation, versioning, governance, Python execution.

PAGEBREAK
# CONTENTS
Update the Word table of contents after opening the document. Headings use Word heading styles; page numbering must be refreshed before printing.

PAGEBREAK
# LIST OF FIGURES
Figure 1.1 Project scope boundary

Figure 4.1 Current and proposed capability workflow

Figure 5.1 ASF high-level architecture

Figure 5.2 Skill lifecycle state model

PAGEBREAK
# LIST OF TABLES
Table 1.1 Aim and objectives

Table 1.2 Scope boundary

Table 2.1 Comparative summary of related concepts

Table 3.1 Functional requirements

Table 3.2 Non-functional requirements

Table 3.3 Implemented technology stack

Table 4.1 Limitations motivating the framework

Table 4.2 Workflow analysis

Table 5.1 High-level architecture

Table 5.2 Lifecycle model

Table 5.3 State transition and admission logic

Table 5.4 Data design

Table 6.1 Project structure

Table 6.2 API surface

Table 7.1 Evaluation worksheet #TODO

Table C.1 Data dictionary

Table D.1 Requirements traceability

Table E.1 Test and evaluation TODO template

Table J.1 Persistent and volatile state

Table K.1 Manual scenario plan #TODO

Table L.1 Report source and evidence register

Table N.1 Finalization log #TODO

Table Q.1 Reporting template #TODO

PAGEBREAK
# CHAPTER 1  INTRODUCTION
## 1.1 Background
Large language models can respond to instructions, reason over context, and call tools exposed by an application. Agentic applications arrange these capabilities into workflows in which the model interprets a task, selects actions, receives tool results, and continues toward an outcome. This pattern broadens the range of tasks that can be addressed, but it also creates an engineering question: when an agent has used a useful procedure once, how can that procedure be represented and safely reused later? Work on reasoning-and-action patterns illustrates that an agent may alternate between reasoning and external action, while tool-use research connects model decisions to callable interfaces [2, 3].

A conversational transcript is a temporary record of what happened. It is not necessarily a durable, structured capability. Repeating a procedure from a transcript may be inefficient, hard to audit, and sensitive to prompt wording. A persistent skill artifact can instead express a purpose, applicability, required inputs, instructions, expected outputs, supporting code, and tests. This shifts part of the engineering problem from repeating prompts to managing reusable operational knowledge.

Persistence creates a trust problem. A procedure drafted by a model may be incomplete, inaccurate, too broad, dependent on unavailable packages, or unsafe when executable. ASF therefore treats proposal, validation, approval, execution, revision, and retirement as distinct activities. A candidate is not promoted merely because it exists. Human review and, for Python or hybrid skills, a passing test for the current code are admission conditions in the current implementation.

## 1.2 Project context
Agent Skill Foundry is the project and implemented local prototype. It provides two related workspaces: Skill Foundry, for creating and governing reusable skills, and Skill Runner, for ordinary task execution using approved skills. The workspaces share model configuration, approved-skill storage, lifecycle records, logs, and code-execution services while keeping separate routes, agent policies, and in-memory conversation lists. The separation makes user intent visible and places lifecycle-changing tools in the Foundry role.

The system is a prototype intended for a single local user. It is not a public marketplace, hosted multi-tenant service, foundation model, or unrestricted self-learning system. The code and technical documentation in the project directory are the primary evidence for the implementation described in this report [11]. Proposed features in the submitted synopsis are treated as targets only when code confirms them [10].

## 1.3 Problem statement
Agentic applications commonly expose static tools and instructions. Those components are useful for known capabilities, but they do not by themselves provide a unified process for turning a new successful procedure into a durable, reviewed, versioned artifact. A later task may require the agent to reconstruct the same steps. If an application stores skills without defining how they are validated, selected, versioned, and retired, the library can accumulate weak or stale procedures.

The project problem is the absence, within the prototype’s target application, of an integrated local mechanism for managing reusable procedural skills through a controlled lifecycle. The engineering problem includes defining a structured skill record; proposing a candidate when a reusable need is identified; checking its contract and executable source; requiring an explicit approval action; making only approved capabilities available for task use; recording versions and lifecycle events; testing executable updates; and keeping the previous approved version when a revision fails.

The project does not claim that this mechanism eliminates model errors or makes arbitrary code safe. It introduces review and validation gates within a small application and makes operational boundaries visible. Quality, security, retrieval effectiveness, and user benefit require additional measurement.

## 1.4 Aim and objectives
The aim is to design and implement a local-first framework prototype that represents reusable skills as lifecycle-managed artifacts and provides separate interfaces for skill governance and task execution.

TABLE|Objective|Implemented evidence|Evidence still required||Represent reusable skills|Skill content and metadata fields; SKILL.md and optional Python source.|Confirm final schema and examples for report publication.||Support proposal/acquisition|Foundry agent exposes a structured proposal tool and creates an in-memory draft.|Measure proposal quality across a defined task set.||Validate before reuse|Python/hybrid draft testing; promotion requires a passing current-source attempt.|Complete documented review and test record.||Retrieve and execute approved capabilities|Runner loads approved skill instructions and has an approved-skill execution tool; metadata/text matching.|Evaluate relevance and task outcomes.||Manage lifecycle changes|Approval, version snapshots, deprecation, audit rows, execution records.|Review database/filesystem recovery and edge cases.||Provide evaluation evidence|Test suite and execution logging infrastructure exist.|#TODO Run/record the planned system evaluation.|

## 1.5 Scope and delimitations
The scope covers a local web application, two role-specific agent workspaces, a skill data model, draft review, source testing, user-controlled approval, version history, deprecation, approved-skill loading, Python execution, and observability. It includes instruction, Python, and hybrid skill types in the current proposal contract. Optional web search is exposed when a Tavily key is configured. Provider settings support compatible model endpoints and Azure profiles as documented in the repository.

The scope excludes training a base model, building a commercial skill exchange, enabling Runner to approve or mutate skills, persisting conversation transcripts, embedding-based/vector retrieval, unrestricted autonomous learning, multi-user authentication, and performance claims not supported by a controlled study. The synopsis lists ChromaDB or another vector store as a possible semantic retrieval technology; the current code does not implement it. This distinction is central to accurate reporting.

> Figure 1.1 Project scope boundary

TABLE|Current prototype includes|Outside current implementation||Foundry and Runner; lifecycle tools; SQLite records; approved files; reviewed code execution.|Foundation-model training; hosted marketplace; distributed skill exchange; persistent chat history.||Metadata/text matching; explicit approval; version history; Docker or local subprocess runner.|ChromaDB, embeddings, semantic ranking; multi-user access control; unrestricted self-learning.||Automated test source and planned evaluation design.|Verified comparative results, measured gains, publication, or security certification.|

## 1.6 Significance
The project provides a concrete engineering artifact for exploring capability persistence in agent applications. Skills are stored separately from a particular conversation and have declared purpose, input, output, tests, status, and version information. Human approval and validation introduce explicit governance points between creation and reuse. The two-workspace model also demonstrates a practical separation between library administration and task execution.

These design choices offer a basis for future study rather than proof of effectiveness. Whether the lifecycle reduces redundant reasoning, improves consistency, or creates acceptable overhead remains an empirical question. The prototype’s lexical retrieval may not scale to a large or varied skill catalog, and local execution approaches have important security and deployment limits. The value of the project is both the implemented framework and the problem it enables future evaluation of.

## 1.7 Methodology and report organization
Development followed an iterative implementation approach reflected in the repository and project documentation. Work was organized around the application shell, agent roles, lifecycle persistence, testing and execution, user interfaces, logging, and documentation. The system-project structure follows the KSOU M.Sc. Computer Science programme guide [1]. This report documents the current code state rather than assuming every phase in the synopsis resulted in a completed research experiment. Chapter 2 reviews relevant concepts; Chapter 3 defines requirements; Chapter 4 analyses the problem and implemented response; Chapter 5 describes design; Chapter 6 documents implementation; Chapter 7 specifies verification and leaves empirical work as #TODO; Chapter 8 discusses contribution and limitations; Chapter 9 concludes the report.

# CHAPTER 2  LITERATURE SURVEY AND TECHNICAL BACKGROUND
## 2.1 Agentic systems and tool use
An agentic system can be viewed as a model connected to an environment through actions and observations. ReAct studies the interleaving of reasoning traces and task actions, allowing a model to use external information during a task [2]. Toolformer studies model decisions about when and how to call APIs [3]. These works are relevant because ASF is not itself a new reasoning model: it manages procedural capabilities around an agent that already has a model and tool interface. A reusable skill can organize instructions and, in some cases, a deterministic code path that the agent can invoke.

The distinction between a model and an application harness matters. ASF’s code registers role-specific tools, provides prompts, streams progress, stores skills, and mediates execution. The model remains a configured external component. Its outputs can be uncertain, its tool-calling behavior depends on provider support, and generated instructions do not acquire correctness merely by being persisted.

## 2.2 Reusable agent skills
The Agent Skills format describes a skill as a directory with a required SKILL.md document containing metadata and instructions, with optional scripts and supporting resources [4, 9]. This format provides ASF with a portable file-level representation. In the current implementation, approved skills are written into individual folders; Markdown instructions are exposed to Runner through its skill directory, while executable source is kept behind an approved-skill execution function. The project adopts the general packaging idea but does not claim full conformance with every optional feature of the current specification.

A description and a structured input/output contract serve different purposes. The description helps an agent determine whether a skill may be relevant. The contract helps the application and reviewer understand expected arguments and results. Tests give an executable candidate an observable check. None alone proves broad correctness; together they create inspectable evidence for bounded cases.

## 2.3 Agent harness and orchestration
The implemented project uses Deep Agents to construct model-driven agents with custom tools and skill directories. LangChain’s reference documentation describes skill middleware that can expose skill metadata and full content through progressive disclosure [5]. In ASF, Foundry receives lifecycle-specific tools and Runner receives approved-skill lookup and execution tools. The architecture applies the harness as an orchestration component while keeping lifecycle storage and sandbox logic in project code.

Framework abstractions can reduce boilerplate, but they do not remove the need to define application policy. ASF’s system prompts describe intended behavior, and tool registration enforces important role boundaries at the software surface. Runner does not receive approval or deprecation tools. Foundry does not receive the general approved-skill execution tool for arbitrary task work. This supports least privilege at the agent-tool level, although the single local application has no user authentication or robust permission system.

## 2.4 Validation, approval, and lifecycle governance
A generated skill raises at least three quality questions: is it structurally complete, does it describe a coherent procedure, and does executable behavior satisfy the declared contract for tested inputs? ASF implements structured proposal validation and Python source checks, then invokes a test runner for Python or hybrid code. The application requires a successful latest test corresponding to current source before promotion. Instruction-only skills follow a review path without Python execution. These are practical admission gates, not a formal proof of correctness.

The lifecycle has governance states and transitions rather than treating every file as equally trusted. A draft exists only in process memory; approval persists the skill as approved; an update creates a new version; deprecation changes visibility and retains historical records. The audit table records lifecycle actions. NIST’s Generative AI Profile emphasizes identifying and managing risks in generative AI contexts [6]. ASF is much smaller than systems addressed by that guidance, but lifecycle oversight is relevant background; this project makes no NIST compliance claim.

## 2.5 Persistence and retrieval
SQLite provides an embedded relational database through Python’s standard library [7]. ASF stores current skill records, version snapshots, audit details, and execution attempts in a local database file. Approved skill content is also written to the filesystem. This combination makes records queryable while keeping instruction artifacts inspectable. It also creates a consistency boundary: a write spanning SQLite and the filesystem is not one atomic transaction in the current design.

Retrieval in the current repository is intentionally dependency-light. The library search ranks skills using weighted token overlap across name, description, tags, and instructions, with small synonym groups and fuzzy token matching for basic paraphrases. Agent lookup and duplicate-suggestion suppression share this local scorer. It does not use an embedding model or vector database, and it is a lightweight lexical relevance approximation rather than model-based semantic understanding. It can miss conceptual matches and return weak matches for ambiguous queries; measured relevance remains future work.

## 2.6 Human oversight and safety boundaries
Human review is a functional part of the lifecycle: Foundry displays a draft, permits field editing, provides test inputs and results, and requires an explicit accept action. An agent-assisted edit produces a proposed revision and field-level diff; the saved skill is unchanged until the user applies it. A failed executable update returns without promotion. This workflow preserves a decision point between model-generated content and reusable capability.

Executable content remains a material risk. Docker mode constrains a container using selected runtime flags and resource controls; local mode uses a child Python process but runs with the Windows account’s permissions and is not a security sandbox. Docker documentation notes that bind mounts have security implications and describes read-only mount behavior [8]. ASF’s technical documentation warns against treating local mode as isolation and notes that neither mode installs dependencies automatically. A complete security assessment is outside this project’s verified scope.

## 2.7 Comparative summary
TABLE|Concept/source|Contribution to background|Relationship to ASF||ReAct [2]|Reasoning and actions can be interleaved in agent workflows.|Context for the model-tool loop; ASF manages reusable procedure artifacts around it.||Toolformer [3]|Studies model decisions about API use.|Motivates explicit tool interfaces; ASF adds governance around reusable skill execution.||Agent Skills specification [4]|Defines a portable SKILL.md-based packaging convention.|Informs the filesystem representation for approved skills.||Deep Agents SkillsMiddleware [5]|Documents skill loading and disclosure in the harness.|Provides the agent construction layer used by the application.||NIST GenAI Profile [6]|Provides risk-management guidance for generative AI contexts.|Background for oversight; ASF makes no compliance claim.||Python sqlite3 documentation [7]|Documents the standard-library SQLite interface.|Relevant to the local lifecycle database.||Docker bind-mount documentation [8]|Explains bind mounts and security implications.|Relevant to sandbox boundaries; local mode remains unsandboxed.|

## 2.8 Research gap and project position
The project gap is framed narrowly: a local agent application benefits from a coherent mechanism that separates skill proposal, review, executable validation, approval, retrieval, execution, versioning, and deprecation. ASF is an implementation prototype combining these steps. It is not a new general algorithm for semantic retrieval, a benchmark of agent-skill quality, or proof that capability persistence improves model performance. The baseline comparison in the synopsis is retained as evaluation work for later completion.

# CHAPTER 3  REQUIREMENTS AND SPECIFICATIONS
## 3.1 Stakeholders and operating context
The primary stakeholder is the student/developer operating the prototype locally. A second role is represented by the two workspaces: a skill curator uses Foundry to prepare and govern reusable capabilities, while a task user uses Runner to interact with an agent. In this prototype these are interaction roles, not separately authenticated accounts. The same local user may access both. The guide or examiner is an academic reviewer of the report and project evidence, not an application user.

The application expects a configured language-model endpoint for agent interaction. Some features, including web search, require optional external credentials. Approved skill execution depends on either a usable Docker Engine and image or deliberate local-runner configuration. The local database and skill directory are expected to be writable by the application process.

## 3.2 Functional requirements
TABLE|ID|Requirement|Current implementation evidence||FR-01|Provide separate skill-management and task-execution workspaces.|Foundry and Runner pages and workspace-specific streaming/clear routes.||FR-02|Create a structured, reviewable candidate skill.|Foundry proposal schema and in-memory draft object.||FR-03|Permit reviewer edits and test inputs before acceptance.|Draft API/UI support edits, tests, feedback, and revision.||FR-04|Prevent unvalidated Python/hybrid candidates from approval.|Acceptance checks for passing test on current source.||FR-05|Persist approved skills with lifecycle metadata.|SQLite record and approved skill folder.||FR-06|Provide approved skill information to Runner.|Approved-only filtering and skill directory loading.||FR-07|Execute approved Python/hybrid skills through a child process.|Execution adapter delegates to configured runner.||FR-08|Create a new version when an approved skill changes.|Version snapshot and promotion logic.||FR-09|Deprecate a skill while retaining history.|Status update and audit event; deprecated skills hidden from Runner.||FR-10|Record lifecycle and execution evidence.|SQLite audit and executions tables; structured logs.||FR-11|Allow provider/model profile configuration.|Configuration routes and UI for compatible/Azure profiles.||FR-12|Stream agent activity and responses to browser.|Server-sent event responses and frontend stream readers.|

## 3.3 Non-functional requirements
TABLE|Quality attribute|Requirement or constraint|Current status||Usability|Make skill governance and task use visibly distinct.|Two separate workspace pages.||Traceability|Retain versions, approvals, deprecations, and execution outcomes.|SQLite records; no cross-resource transaction.||Safety|Do not run unapproved Python through the approved-skill tool.|Approval check exists; sandbox limits depend on backend.||Maintainability|Keep web, agent, lifecycle, and observability concerns in modules.|Separated across app.py, agent.py, skills.py, llm_provider.py, observability.py.||Portability|Run on Python-capable systems with configuration.|Documented; Docker/provider access vary.||Privacy|Do not persist chat transcripts in lifecycle database.|Histories are volatile; debug logs can contain prompts.||Availability|Operate as a local prototype in one process.|Not designed for multi-worker state coordination.||Performance|Bound code-execution time and output.|15-second runner timeout/output limit; end-to-end performance not measured.|

## 3.4 Technology stack actually present
TABLE|Layer|Implemented technology|Role in ASF||Language/runtime|Python 3.12+|Application, agent adapters, lifecycle module, tests.||Web/API|FastAPI, Starlette, Uvicorn|Pages, JSON APIs, server-sent event streams.||Validation/templates|Pydantic, Jinja2, PyYAML|Request/proposal validation, page rendering, skill frontmatter.||Agent/model|Deep Agents, LangChain ChatOpenAI|Agent construction, model requests, tool integration.||Persistence|SQLite via sqlite3; local files|Lifecycle records and approved artifacts.||Execution|Docker by default or local subprocess|Runs Python/hybrid skills outside web server process.||Optional search|LangChain Tavily integration|External search when configured.||Testing|pytest and httpx development dependencies|Automated test coverage; no current report-specific test run claimed.||Not implemented from synopsis|ChromaDB/vector embeddings|Semantic retrieval is future work, not present functionality.|

## 3.5 Hardware and deployment requirements
The prototype requires a computer capable of running the configured Python environment and local web server. A network connection is needed for hosted model endpoints and optional search. Docker mode requires Docker Engine/Desktop and image access. Local mode avoids the Docker requirement but runs skill code with the host account’s permissions. Hardware use and throughput were not benchmarked in this project; specific processor, RAM, and storage claims should not be presented as measured requirements.

## 3.6 Assumptions and constraints
The system assumes the operator can configure a model endpoint and understands that model responses may be nondeterministic. It assumes the local project directory is writable and approved skill records/files remain available. A skill may declare dependencies, but ASF does not install them automatically. Draft and conversation state are process globals. Exposing the application beyond loopback would require controls not present in the current prototype, including authentication, authorization, transport protection, request protections, and rate limiting.

# CHAPTER 4  SYSTEM ANALYSIS
## 4.1 Existing approach
A basic agent application often combines a prompt, tools, and a model call. Developers may add capabilities by editing application code or system prompts, while users may keep successful instructions in conversation history. This can be adequate for a small, fixed task set. As procedures multiply, changes become difficult to review, and ad hoc prompt text does not provide a consistent record of version, test status, approval, or retirement.

In the project context, the existing system is a baseline pattern rather than a named deployed product: static prompts and manually defined tools, without an integrated lifecycle for reusable procedures. The report does not claim an empirical comparison against a production system. The planned baseline-versus-ASF comparison remains #TODO.

## 4.2 Limitations motivating the framework
TABLE|Limitation in static/ad hoc approach|ASF response|Remaining limitation||A successful procedure may need reconstruction later.|Store reusable skill artifacts after review and approval.|No measured reduction in repeated reasoning yet.||Procedures are mixed into prompts or code.|Separate SKILL.md, metadata, tests, and optional source.|Skill contract remains application-specific.||Generated content can be mistaken for trusted content.|Keep draft status separate; gate promotion on review and tests.|Tests cover supplied cases; no formal proof.||Changes can overwrite earlier behavior.|Create version snapshots and retain audit history.|Database and filesystem writes are not atomic together.||A growing library can be hard to scan.|Filter by status and substring across metadata.|No embeddings, ranking evaluation, or duplicate detection.||Execution can affect the host.|Use a child process and optional constrained Docker mode.|Local mode is not isolated; Docker has no formal security review.||Task use and library mutation share one role.|Separate Foundry and Runner tool surfaces.|No authenticated user roles or tenant controls.|

## 4.3 Proposed system
ASF is positioned between an agent application and a repository of reusable capability artifacts. Runner handles task execution and can use approved skills when their purpose appears relevant. Foundry is used when the task is to define or manage a reusable skill. A candidate moves through review and validation before it becomes an approved repository entry. Execution evidence and lifecycle events are recorded. Approved updates create new versions, and a capability can be deprecated when no longer suitable.

The central governance rule is “proposal is not approval.” A model-generated skill is a candidate. The interface displays its name, purpose, instructions, contract, tests, and executable code when applicable. The user can edit, test, revise, reject, or accept it. Python/hybrid code must have a passing test before acceptance. Approved edits are validated before promotion. This is a bounded governance workflow, not autonomous self-improvement.

## 4.4 Workflow analysis
> Figure 4.1 Current and proposed capability workflow
TABLE|Step|Foundry lifecycle path|Runner task path||1|User asks to create or manage a reusable capability.|User submits an ordinary task.||2|Agent produces a structured candidate proposal.|Agent checks whether task plausibly matches a reusable capability.||3|Candidate stays in volatile draft state for review.|Only approved skill information is available for selection.||4|User edits and tests candidate; executable code runs in child process.|If an approved executable skill is selected, Runner calls the execution tool.||5|Passing current code plus explicit acceptance promotes candidate.|Tool result is returned to the agent; response should reflect actual result.||6|SQLite records version and approval; files store approved artifact.|Execution outcome is recorded; lifecycle mutation is unavailable to Runner.|

## 4.5 Feasibility analysis
Technical feasibility is supported by the Python codebase, local SQLite storage, compatible model integrations, and filesystem skill representation. Operational feasibility is supported by a local start command and browser interface. Economic feasibility depends on the selected model provider and optional search; local code testing itself has no hosted inference charge, although proposal/revision requires model calls. Security feasibility is conditional: the project is intended for local use, and the local runner is explicitly not isolated. Broader deployment requires additional security and operational work.

## 4.6 Use cases and role boundaries
Foundry supports proposing a skill, inspecting approved skills, editing a draft, running tests, requesting revision, approving candidates, revising approved skills, and deprecating skills. Runner supports ordinary tasks, selecting approved skills, executing Python/hybrid skills, and optional search. Runner does not receive tools to create, approve, revise, or deprecate skills. Foundry does not execute an approved skill to perform a one-off task. The code registers role-specific tools, so the boundary is reflected in available tools rather than relying only on descriptive wording.

## 4.7 Analysis summary
The analysis shows why lifecycle governance belongs beside the agent interface. A reusable artifact needs a stable representation, review, a method for checking executable behavior, version history, and controls over which agent may use it. The current solution implements these elements but uses simple retrieval, process-local drafts, local persistence, and a single-user operational model. Chapter 5 describes the design.

# CHAPTER 5  SYSTEM DESIGN
## 5.1 Design goals
The design aims to keep the prototype understandable and inspectable. Skill management and task execution are separate workspaces; lifecycle logic is centralized; persistent records live in SQLite; approved artifacts live in skill directories; and executable source runs outside the web server process. The model provider is configurable. The project uses a local database and single application process.

## 5.2 High-level architecture
> Figure 5.1 ASF high-level architecture
TABLE|Layer/component|Responsibility|Principal connection||Browser UI: Foundry and Runner|Render chat, skill review, library, settings, activity, and logs.|Same-origin HTTP and SSE routes.||FastAPI application|Validate requests, select workspace, stream events, expose lifecycle APIs.|Calls agent layer and skills module.||Agent layer|Construct role-specific model agent, prompts, tools, and stream events.|Configured model endpoint; lifecycle/execution adapters.||Lifecycle module|Manage drafts, SQLite, files, versions, audit, retrieval, sandbox invocation.|SQLite and approved-skill directory.||Model provider|Generate responses, proposals, revisions, and tool decisions.|External endpoint; credentials remain server-side.||Sandbox runner|Execute Python/hybrid code in Docker or local subprocess.|Receives source and JSON inputs; returns status/result.||Observability|Record request IDs, request/tool/lifecycle activity and dashboard summaries.|Console and rotating local log files.|

## 5.3 Workspace separation
The application serves a Foundry page and a Runner page. Each workspace has separate chat routes, clear actions, agent instructions, and process-memory message history. Provider profiles, approved skill storage, SQLite records, sandbox configuration, and logs are shared. A compatibility route maps the older generic chat path to Runner.

Foundry supports approved-skill listing for library work and a structured proposal tool. Runner receives approved-skill listing and execution tools and may receive optional web search. An approved-skill revision is returned with a field diff; applying it uses a separate route. Until application, the saved skill is unchanged. This separates generation from commitment of a change.

## 5.4 Skill artifact model
A candidate skill contains a human-readable name and description, skill type, instructions, optional Python code, input definitions, expected output, tests, dependencies, permissions, tags, category, and tool metadata. A slug derived from the name serves as a stable directory identifier. Approved SKILL.md files contain YAML frontmatter and an instruction body. Python/hybrid skills also have a skill.py artifact. SQLite stores the current serialized content/metadata and version snapshots.

The Python/hybrid contract expects a synchronous run(inputs) entry point and a JSON-serializable return value. Print output is captured separately. Code that only defines main() or prints without returning a structured result is not treated as a valid implementation. These constraints make the execution interface explicit.

## 5.5 Lifecycle model
TABLE|State|Meaning in project|Transition/availability||Draft|Candidate exists in in-memory draft store.|Visible in Foundry; unavailable to Runner; lost on restart.||Validation pending|Candidate is being reviewed or needs current-source testing.|May be edited, tested, revised, accepted, or rejected.||Approved|Candidate passed required admission conditions and was persisted.|Loaded by Runner if SQLite status and approved file agree.||Needs improvement|Conceptual state for a capability requiring changes.|Do not claim a distinct persisted status unless code adds it.||Deprecated|Existing skill is retired from normal Runner loading.|Remains in SQLite/history; hidden from Runner.||Archived|Conceptual future state for inactive records.|Not implemented as a distinct current status.|

The synopsis listed additional conceptual statuses. Current implementation uses statuses supported by code, including approved and deprecated, while draft state is held separately in memory. “Needs improvement” and “archived” are not presented as implemented persisted statuses.

## 5.6 State transition and admission logic
> Figure 5.2 Skill lifecycle state model
TABLE|From|Event / guard|To|Persistent effect||Request|Foundry proposal validates|Draft|In-memory object; not approved.||Draft|Reviewer edits or requests changes|Draft|Updates candidate; clears stale critique/test state as applicable.||Draft|Python/hybrid test passes for current source|Draft ready for review|Attempt retained on draft; does not itself approve.||Draft|Explicit accept and admission conditions pass|Approved|Write files, current row, version snapshot, approval audit.||Draft|Reject|Removed from active draft view|Rejection audit may be recorded; no approved artifact.||Approved|Executable edit passes validation|Approved at next version|Promote revised content and retain old version record.||Approved|Deprecation action|Deprecated|Status update and audit event; hidden from Runner.|

## 5.7 Data design
TABLE|Table|Key fields/content|Purpose||skills|slug, name, description, type, status, version, content, metadata, timestamps, latest test/execution|Current record per skill.||versions|slug, version, serialized content/metadata, timestamp, actor, note|Historical snapshots at approval/update.||audit|optional slug, action, JSON detail, timestamp|Lifecycle decision trail.||executions|optional slug, source hash, success, output, error, duration, timestamp|Execution-attempt evidence.|

The schema is created using CREATE TABLE IF NOT EXISTS and Python’s sqlite3 module. The code has no explicit schema-migration framework, foreign-key constraints, or automatic reconciliation between database rows and files. These are design constraints discussed later.

## 5.8 Retrieval and selection design
The current library list ranks queries with a local scorer over skill name, description, tags, instructions, expected output, and category. It uses field weights, token overlap, small synonym groups, and fuzzy token matching; the same search function supports duplicate-suggestion suppression and task-directed approved-skill lookup. Runner can load approved SKILL.md content through the configured skill directory and call approved-skill list/execution tools. The design does not compute embeddings or vector similarity and has no measured relevance evaluation. Describe it as lightweight lexical relevance ranking, not model-based semantic retrieval.

This implementation favors transparency and a small dependency footprint. The trade-off is weaker recall where task and skill descriptions use different language, and possible false positives from generic overlap. A future semantic or hybrid system should define a relevance dataset, ranking method, threshold policy, and manual relevance judgments before reporting precision or recall.

## 5.9 Execution design
The execution path checks that a record exists, has approved status, and is Python or hybrid type. The lifecycle module creates a working directory under the data sandbox path and launches a child process. Both modes use a fixed timeout, capture standard output/error, validate the result envelope, compute a source hash, and store an execution record. Docker mode uses a Python image and applies container settings including a non-root user, resource restrictions, read-only mounts, dropped capabilities, and a restricted temporary filesystem. Local mode uses the project Python executable with isolated startup flags and a restricted environment, but still has the account’s normal filesystem, program, and network permissions.

This keeps generated code out of the web server process and makes outcomes observable. It does not prove containment against adversarial code. Dependencies are not installed automatically; an unavailable Docker service can prevent execution; local mode must be used only with trusted code. The final report does not call both modes equally secure.

## 5.10 API and event design
FastAPI routes expose workspace pages, configuration, skill listing/details, draft lifecycle actions, approved skill testing and deprecation, and streamed Foundry/Runner chat. Chat uses server-sent events. The application can emit progress/tool activity, draft information, critique outcomes, skill offers, completion, and keepalive frames. The frontend reads stream frames incrementally and renders response text and activity. Each response includes a request identifier for log correlation.

## 5.11 Security and privacy design
The application binds to loopback by default. API keys stay in server configuration and are not returned by the configuration endpoint. Chat transcripts are not persisted in SQLite or browser local storage, but debug logs may contain prompts, tool payloads, or generated code and require protection and redaction before sharing. Approved skill Markdown is loaded only when its directory has an approved SQLite record. Python source is obtained for execution only after an approved-skill tool call.

The design is not a production access-control system. It lacks authentication, authorization, CSRF protections, rate limiting, tenant separation, protected secret storage, and formal threat assessment. Network exposure or multi-user deployment is outside current assumptions. Docker is a restriction layer but has not been formally reviewed; local mode is explicitly not a sandbox.

# CHAPTER 6  IMPLEMENTATION
## 6.1 Project structure
TABLE|File or directory|Implementation responsibility||app.py|FastAPI routes, workspace state, provider configuration, SSE streams, lifecycle endpoints, log dashboard.||agent.py|Structured proposals, role-specific agents, tool boundaries, agent execution and streaming.||skills.py|SQLite, retrieval, draft/promotion logic, skill files, version/audit records, subprocess execution.||llm_provider.py|Provider profile loading and compatible/Azure model construction.||observability.py|Logging, rotating files, request ID correlation, middleware.||templates/index.html; runner.html|Foundry and Runner page shells.||static/app.js; runner.js; styles.css|Browser clients, SSE parsing, skill review, library and presentation.||skills/approved/<slug>/|Approved skill Markdown and optional Python source.||data/skills.sqlite|Local lifecycle and execution database.||tests/|Automated tests for lifecycle, routes, agents, sandbox and observability.|

## 6.2 Request and response path
When a chat request arrives, the route validates the message, selects the workspace’s conversation list, appends the user message, and starts the role-specific stream function. Agent events are transferred through an asynchronous queue and encoded as SSE frames. The frontend reads the response body, parses frames, and updates the conversation and activity display. When a Foundry proposal is created, the stream can deliver the draft and an automatic critique event before the final completion event. The clear route removes only the selected workspace history; clearing Foundry also drops its unapproved active draft from memory.

In-memory history is bounded by route logic and is not durable. A server restart clears workspace histories and unsaved drafts. Approved skills remain because they have filesystem and SQLite persistence. This difference between volatile interaction state and persistent lifecycle state is documented behavior.

## 6.3 Proposal validation and draft handling
The Foundry agent is configured with a structured proposal tool. The tool normalizes supported input-definition shapes, validates required fields with Pydantic, and checks code-specific constraints for Python/hybrid proposals. A single focused source repair may be attempted when basic syntax or entry-point checks fail. Proposal checks can reject incomplete contracts or repeated invalid attempts. On success, the candidate is stored in the DRAFTS dictionary and returned to the interface.

Draft creation does not write an approved skill. Users can edit fields, provide test inputs, request revisions, or reject. Accepting an executable candidate checks that the latest successful test refers to the same source code as the candidate. If code changes after testing, the test is stale and does not satisfy the gate. This current-code logic reduces accidental approval of untested changes.

## 6.4 Approval, versioning, and deprecation
On approval, the lifecycle module derives a slug, writes the approved skill document and optional Python file, updates the current skill row, records a version snapshot, and inserts an approval audit event with version/source-hash details. Updating an approved skill merges new content, tests Python/hybrid code using supplied or declared inputs, and promotes the revision as a new version only if validation succeeds. Deprecation changes status and writes an audit row. Deprecated skill instructions are omitted from Runner loading.

There is a failure window because filesystem writes and database updates do not form a single cross-resource transaction. The code checks SQLite approval state before exposing a skill file, which limits the effect of an orphaned file on agent loading, but there is no automated reconciliation job. This is a known reliability limitation.

## 6.5 Agent revision flow
The approved-skill revision route accepts user feedback and optional proposed content. It requests a structured update using the existing skill identity, produces a field-level difference, and discards temporary draft state. The approved record is unchanged until the user applies the proposal through the update route. For Python/hybrid content, the update route validates code using explicit inputs or a declared test case before promoting it. If validation fails or the sandbox is unavailable, the prior approved version remains current.

## 6.6 Runner skill execution
Runner’s agent can load approved SKILL.md content and call an approved-skill execution tool with a slug and JSON input. The adapter checks eligibility through the lifecycle module, delegates execution, and serializes the returned status/result. Tool results are presented to the model and then to the user. Project prompts instruct Runner to ground execution claims in the actual returned result and not claim code ran without a successful tool response. These are behavioral controls; independent model-level reliability measurement remains future work.

## 6.7 Provider and configuration support
The application reads provider profiles from environment-backed configuration and exposes settings routes. A profile includes provider type, endpoint, model or deployment, and the environment variable that holds its key. Compatible endpoints and Azure OpenAI profiles are supported. Key values are kept in environment variables and omitted from configuration responses. Settings can be edited through the UI; values stored in the local .env file require filesystem protection. The active provider used in a future evaluation should be recorded in the #TODO worksheet.

## 6.8 Logging and observability
The observability module configures console and rotating file logs, attaches request IDs, and supports a dashboard that summarizes request and AI activity. The dashboard includes HTTP request counts/failures/duration and available model/tool usage details. Provider token values are used when returned; missing values are shown as unavailable rather than estimated. Logs can contain sensitive prompts, proposal payloads, tool results, or code; the README warns that they must be protected and redacted before sharing.

## 6.9 Implemented skill examples
The project repository contains approved examples including a basic Python calculator, a JSON validator, a city weather lookup, and a Basic Auth POST API caller. These demonstrate different input/output contracts and skill purposes. One database record is marked deprecated and should not be described as available to Runner. These examples demonstrate application behavior, but they are not a representative benchmark and do not prove broad skill quality.

## 6.10 API surface
TABLE|Route group|Representative paths|Purpose||Workspace pages|GET /foundry; GET /runner|Render the two user experiences.||Configuration|GET /api/config; PUT /api/config/provider; POST/PUT /api/config/model-profile|Read safe configuration state and update profiles.||Chat streams|POST /api/foundry/chat/stream; POST /api/runner/chat/stream|Stream agent activity and responses as SSE.||Workspace clear|POST /api/foundry/chat/clear; POST /api/runner/chat/clear|Clear selected volatile transcript.||Skill library|GET /api/skills; GET /api/skills/{slug}|List, filter, and inspect skills.||Draft lifecycle|POST /api/skills/drafts; PUT .../{id}; POST .../test; POST .../review; POST .../revise|Create, edit, test, critique, revise, accept, or reject.||Approved lifecycle|PATCH /api/skills/{slug}; POST .../test; POST .../deprecate; POST .../agent-revision|Test, revise/version, deprecate, or propose an edit.||API documentation|GET /docs|Interactive FastAPI documentation.|

## 6.11 Interface and usability
The browser interfaces display conversation text and activity separately. Foundry includes draft cards for name, purpose, instructions, inputs, expected output, tests, code, feedback, and review actions. The library supports filtering, viewing details, testing, editing, agent-assisted editing, and deprecation. Runner focuses on ordinary task conversation, optional tool activity, and skill use; it does not expose lifecycle editor actions. Both clients parse SSE incrementally and escape tool activity before rendering it as text. Conversations are lost on refresh because persistence is server-memory-only.

# CHAPTER 7  TESTING AND EVALUATION PLAN
## 7.1 Verification approach
The repository includes a pytest suite organized around agent helpers, application routes, skill lifecycle rules, sandbox execution, log handling, and opt-in live model interaction. This report describes the existence and apparent scope of those test files. As requested, this draft does not concentrate on automated test outcomes and does not claim a new test run. The current test count/status should be supplied only if the student later chooses to record a reproducible run. Planned evaluation sections are deliberately marked for future work.

## 7.2 Test coverage represented in the repository
Agent tests address helper behavior, proposal data, approved skill delegation, model setup, and progress labels. Route tests cover configuration and workspace behavior, draft lifecycle routes, acceptance conditions, and revision proposals. Lifecycle tests cover persistence, version history, searching, deprecation, and audit details. Execution tests cover accepted return contracts, failures, timeouts, local execution, Docker argument configuration, and unavailable runner conditions. Observability tests cover request IDs, logging, and dashboard summaries. An integration file contains opt-in live-provider checks. These categories show engineering concerns addressed by the suite, but not the quality of model-generated procedures in real-world settings.

## 7.3 Planned controlled evaluation
The synopsis proposes comparing an agent without persistent skill reuse against the ASF-assisted agent. To make a fair comparison, both conditions should use the same provider, model, task set, task instructions, tool access apart from the intended skill treatment, and scoring rubric. The task set should include repeated task families where a reusable skill is plausibly useful, plus negative-control tasks where no skill should be selected. A reviewer should score outputs against task-specific criteria, and the record should distinguish model failure, retrieval failure, skill execution failure, and evaluator disagreement.

Candidate measures include task success, selected-skill relevance, skill reuse frequency, tool/model usage where exposed, wall-clock latency, validation effort, execution failures, and regression outcomes between versions. Measurements should include task counts and repetitions, model configuration, scoring definitions, and limitations. Averages should not hide per-task failures. No claim of improvement is made in this draft.

## 7.4 Evaluation worksheet #TODO
TABLE|Item to complete|Required record||Test run #TODO|Command, date, Python/dependency environment, result summary, skipped/failed tests, saved output.||Baseline #TODO|Provider, model, prompt, enabled tools, task set, repeated-run policy.||ASF condition #TODO|Same provider/model and task instructions; approved skill set and versions.||Task set #TODO|Task ID, expected behavior, required inputs, objective scoring rubric, ground truth.||Retrieval #TODO|Relevant skill label, selected result, relevance judgment, false positive/negative.||Outcome #TODO|Success criterion, observed result, evaluator, failure category.||Efficiency #TODO|Latency, model/tool calls, token counts if reported, validation time.||Version regression #TODO|Old/new version, fixed regression cases, pass/fail evidence.||Analysis #TODO|Per-task table, summary statistics, limitations, no unsupported causal claims.|

## 7.5 Evaluation risks and validity
Potential threats include provider/model variation, stochastic output, task selection bias, ambiguous scoring, uneven familiarity with the system, mismatch between skill applicability and task design, and logging limitations. A skill may be selected because of generic text overlap rather than true relevance. Token usage may be absent from provider responses. Latency may combine local processing with network delay. A small convenience task set cannot establish general performance. The report should state these limitations alongside later results and avoid claiming a difference was caused only by skill reuse unless the design supports that interpretation.

## 7.6 TODO items for student and guide
#TODO Run or document a selected verification procedure only if required for final submission; preserve raw output.

#TODO Define and run the baseline-versus-ASF task comparison, or obtain guide approval to leave it as proposed future evaluation.

#TODO Insert genuine screenshots of Foundry, Runner, a reviewed draft, approved library, and execution result after checking that no credentials or private data are visible.

#TODO Ask the guide whether the results/discussion chapter may present implementation evidence plus a future evaluation plan when no controlled benchmark has been run.

#TODO Review claims, references, page numbers, certificates, signature fields, and DAP/department requirements before printing.

# CHAPTER 8  NOVELTY, DISCUSSION, LIMITATIONS AND FUTURE WORK
## 8.1 Project contribution and novelty
The project’s contribution is an integrated prototype workflow for local skill lifecycle management in an agent application. Its implementation combines role-specific Foundry and Runner experiences, structured candidate review, current-source validation gates for executable skills, explicit user approval, SQLite version and audit records, approved-only skill exposure, controlled child-process execution, versioned edit proposals, deprecation, and request/tool observability. The contribution is system integration and governance workflow design, not a new foundation model or retrieval algorithm.

A central design principle is that acquisition does not imply trust, and improvement does not imply replacement. Candidates remain drafts until the user reviews them and required code validation passes. An edit becomes a proposed change with a diff; it does not directly overwrite the approved record. A successful update forms a new version, and a failed test blocks promotion. This is a concrete software policy encoded in routes and lifecycle logic.

## 8.2 Discussion of design trade-offs
Separating workspaces makes lifecycle operations less likely to be confused with ordinary task execution, but it adds navigation and maintains two prompts, histories, and stream paths. SQLite plus readable files is easy to inspect, but cross-resource consistency is not transactional. Local retrieval has low operational complexity, but a larger library may require a measured semantic or hybrid method. Docker improves process and filesystem constraints relative to local execution, but creates a Docker dependency and is not presented as formally secure. Local mode is convenient on a Windows workstation but executes with the account’s permissions. Each trade-off reflects a prototype focused on transparency and local operation.

## 8.3 Current limitations
Retrieval uses lightweight local lexical relevance ranking; it has no embeddings, vector store, ranking benchmark, or measured semantic relevance evaluation. Draft and chat state is process-memory-only and is lost on restart; multi-worker coordination is absent. Security controls such as authentication, authorization, CSRF protection, rate limiting, and a formal threat model are not implemented. Local execution is not isolated. SQLite and filesystem updates are not atomic together, and there is no schema migration framework. Test files exist, but this report does not claim a new run. No controlled baseline comparison has been supplied. Model tool-calling behavior can vary, dependencies are not installed automatically, and logs may contain sensitive material. The prototype is designed for local single-user use, not a high-concurrency service or public marketplace.

## 8.4 Future enhancements
A retrieval enhancement could add embeddings or hybrid ranking while keeping status/type/version filters. Evaluation should precede adoption: define relevance judgments, compare lexical and semantic retrieval on a fixed query set, set thresholds, and measure false matches. Duplicate detection and skill composition could be explored after stable metadata and regression cases are available.

A persistence enhancement could assign explicit conversation/session IDs, decide which draft state should survive restarts, introduce schema migrations, and implement reconciliation for file/database consistency. Multi-user operation would require identity, access control, tenant isolation, concurrency rules, and audit attribution. Sensitive configuration should move from plain local environment-file storage to protected secret storage appropriate to the deployment.

A safety enhancement could formalize the skill threat model, require least-privilege declared permissions, isolate filesystem/network access more strictly, pin dependencies, use reproducible execution images, add resource limits, and conduct adversarial review. Sandbox policies should be documented per backend rather than describing every child process as secure isolation.

An evaluation enhancement could execute the planned baseline study with fixed tasks, repeated runs, and documented scoring, alongside version regression tests. A future self-improvement workflow could propose a new version from feedback but should retain human review and validation gates. Automatic skill composition, controlled distributed sharing, enterprise policy, utility ranking, and archival states remain ideas from the synopsis rather than delivered features.

## 8.5 Responsible-use considerations
A skill repository can concentrate procedural knowledge and executable code. Reviewers should consider whether a skill handles personal or confidential data, contacts external services, changes files, or calls privileged programs. Data minimization, clear input/output boundaries, documented permissions, and transparent execution results help users judge a capability before reuse. Model outputs and web results may be inaccurate or untrusted. Users should not submit secrets in prompts that may appear in logs. These are design considerations; the prototype does not implement a comprehensive ethical review process or claim regulatory compliance.

# CHAPTER 9  FINDINGS AND CONCLUSION
## 9.1 Findings supported by repository evidence
The repository supports the conclusion that ASF is a local-first skill lifecycle prototype with distinct Foundry and Runner workspaces. It can prepare a candidate skill, hold it for review, test executable content through a child process, require explicit approval, persist an approved record and version history, expose approved skills to Runner, record lifecycle/execution events, and deprecate a capability. Agent-assisted revisions are proposed separately from their application. These are implementation findings based on code and project documentation.

The repository does not support claims that semantic retrieval is implemented, that ASF reduces model usage or latency, that it improves task success, or that generated skills become more reliable over time. Those claims require designed evaluation and are marked #TODO. Automated tests are present, but this draft does not report a freshly executed result.

## 9.2 Conclusion
Agent Skill Foundry addresses a practical software-engineering problem in agent applications: reusable procedures need more than a prompt or successful conversation. They need a representation, review path, validation conditions, controlled access, version history, and a way to retire outdated content. The project implements these elements in a local web application that separates skill governance from ordinary task execution.

The prototype’s important design choice is to preserve a human decision point before reusable skill promotion and to keep failed revisions from replacing the current approved version. Its limits are also clear: retrieval remains lexical/metadata-based, draft and conversation state is volatile, sandbox strength depends on the configured backend, and no controlled comparative evaluation has been recorded. The next work is to complete the #TODO evaluation and verification, review the draft with the guide, add real interface evidence, and align the final artifact with department submission requirements.

## 9.3 Results and discussion record #TODO
#TODO After evaluation, replace this subsection with the task set, study conditions, observed data, results table, discussion, limitations, and evidence-file location. Do not report expected results as observed results.

# REFERENCES
[1] Karnataka State Open University, Department of Studies and Research in Computer Science, “M.Sc. Computer Science Programme Guide and Syllabus,” KSOU, Mysuru, 2022, pp. 43–44. Available: https://app.ksoumysuru.ac.in/Website_Documents/PROGRAMME%20GUIDE/MSC-Computer%20Science%20Unit%20wise%20CBCS%20-final%20syllabus%20and%20program%20guide%20%281%29.pdf (accessed 1 November 2026).

[2] S. Yao, J. Zhao, D. Yu, N. Du, I. Shafran, K. Narasimhan, and Y. Cao, “ReAct: Synergizing Reasoning and Acting in Language Models,” arXiv:2210.03629, 2022. Available: https://arxiv.org/abs/2210.03629 (accessed 1 November 2026).

[3] T. Schick et al., “Toolformer: Language Models Can Teach Themselves to Use Tools,” arXiv:2302.04761, 2023. Available: https://arxiv.org/abs/2302.04761 (accessed 1 November 2026).

[4] Agent Skills, “Agent Skills Specification,” official specification. Available: https://agentskills.io/specification (accessed 1 November 2026).

[5] LangChain, “SkillsMiddleware | Deep Agents Python Reference,” LangChain Reference Documentation. Available: https://reference.langchain.com/python/deepagents/middleware/skills/SkillsMiddleware (accessed 1 November 2026).

[6] E. Tabassi, ed., “Artificial Intelligence Risk Management Framework: Generative Artificial Intelligence Profile,” NIST AI 600-1, National Institute of Standards and Technology, 2024. doi:10.6028/NIST.AI.600-1. Available: https://nvlpubs.nist.gov/nistpubs/ai/NIST.AI.600-1.pdf (accessed 1 November 2026).

[7] Python Software Foundation, “sqlite3 — DB-API 2.0 interface for SQLite databases,” Python Documentation. Available: https://docs.python.org/3/library/sqlite3.html (accessed 1 November 2026).

[8] Docker, “Bind mounts,” Docker Engine Documentation. Available: https://docs.docker.com/engine/storage/bind-mounts/ (accessed 1 November 2026).

[9] Deep Agents, “Skills,” LangChain Documentation. Available: https://docs.langchain.com/oss/python/deepagents/skills (accessed 1 November 2026).

[10] S. Goutham, “Agent Skill Foundry: A Dynamic Skill Lifecycle Management Framework for Agentic AI Systems,” project synopsis submitted to Karnataka State Open University, September 2026, unpublished student document.

[11] S. Goutham, “Agent Skill Foundry Project Repository,” source code, test files, approved skill artifacts, README, and technical architecture documentation, local project directory, inspected 1 November 2026.

PAGEBREAK
# APPENDIX A  USER GUIDE
## A.1 Starting the application
The repository README documents Windows setup using Python 3.12 or newer, a virtual environment, dependency installation, and the run.py entry point. The operator copies .env.example to .env, configures the model endpoint/key/model in Settings, and starts the local server. Foundry is available at the root or /foundry; Runner is available at /runner. Check the current repository instructions before final submission.

python -m venv .venv

.\.venv\Scripts\Activate.ps1

python -m pip install -r requirements.txt

Copy-Item .env.example .env

python run.py

Do not include .env or real API credentials in a printed report, screenshot, or shared project archive. Web search requires an optional key. The application binds to loopback by default. Do not expose it to a shared network without additional security controls.

## A.2 Creating and approving a skill
1. Open Skill Foundry and request one reusable capability with a clear purpose and input/output behavior.

2. Review the generated candidate fields: name, description, type, instructions, inputs, expected output, tests, dependencies, permissions, tags, and code when applicable.

3. Edit unclear or overly broad requirements. Use concrete input examples and expected outputs.

4. For Python/hybrid skills, provide test inputs and run a test. Inspect the returned value, captured output, error, duration, and status.

5. If executable source changes, run a fresh test for the current source. A previous passing test does not validate changed code.

6. Accept only when the candidate is understood and required checks pass. Rejection discards the candidate.

7. Confirm that the approved skill appears in the library with the intended version and status.

## A.3 Revising and deprecating
Use the skill detail screen to inspect an approved capability. Manual editing and “Edit with agent” create a proposed change. Review the field-level difference before applying it. Executable changes must pass validation before the next version is promoted. If testing fails or the runner is unavailable, retain the current approved version and revise the candidate. Deprecation removes the skill from normal Runner loading but preserves a status/audit record.

## A.4 Sandbox selection
Docker is the default backend. It requires a working Docker Engine and image access. Local mode can interact with installed Windows programs but runs with the current account’s permissions and is not isolated. Use local mode only with code you trust. Python dependencies declared in a skill are not installed automatically. Both modes have a 15-second execution timeout in the current project.

## A.5 Evidence capture for final report
Capture genuine screenshots from the running project after preparing a safe demonstration state. Include Foundry, Runner, candidate review, test result, approved skill detail/version history, and a representative execution. Do not alter displayed results. Remove or obscure API keys, account details, private URLs, and unrelated chat content. Add numbered captions and refer to each screenshot in the report.

PAGEBREAK
# APPENDIX B  API SUMMARY
The route list below summarizes the prototype. The interactive documentation at /docs is generated by FastAPI and should be treated as the current source for request schemas.

GET /foundry — Render the skill-management workspace.

GET /runner — Render the task-execution workspace.

GET /api/config — Return safe configuration state without API key values.

POST /api/foundry/chat/stream — Stream Foundry events and final reply.

POST /api/runner/chat/stream — Stream Runner events and final reply.

POST /api/foundry/chat/clear — Clear Foundry history and unapproved session draft.

POST /api/runner/chat/clear — Clear Runner volatile history.

GET /api/skills?q=&status= — List and filter skills.

GET /api/skills/{slug} — Return skill and lifecycle details.

POST /api/skills/drafts — Create a draft.

PUT /api/skills/drafts/{draft_id} — Edit draft fields.

POST /api/skills/drafts/{draft_id}/test — Test candidate source.

POST /api/skills/drafts/{draft_id}/review — Accept, reject, or return feedback status.

POST /api/skills/drafts/{draft_id}/revise — Request structured revision.

PATCH /api/skills/{slug} — Update and version approved content after validation.

POST /api/skills/{slug}/test — Test approved code or report instruction readiness.

POST /api/skills/{slug}/deprecate — Deprecate an approved skill.

POST /api/skills/{slug}/agent-revision — Return an unsaved revision proposal and difference.

PAGEBREAK
# APPENDIX C  DATA DICTIONARY
TABLE|Entity / field|Description|Notes||skills.slug|Stable identifier derived from skill name.|Primary key; filesystem directory uses it.||skills.skill_type|Instruction, Python, or hybrid skill class.|Controls whether executable testing applies.||skills.status|Current lifecycle status.|Approved skills are exposed; deprecated skills are hidden.||skills.version|Current version integer.|Incremented through promotion.||skills.content|Serialized skill body and contract.|Contains instructions and source metadata.||skills.metadata|Serialized labels and categorization.|Used for display and search.||versions.actor / note|Who changed content and why.|Current source records actor and note.||audit.action / detail|Lifecycle action and structured context.|JSON detail may include validation/version evidence.||executions.source_hash|Hash of tested source snapshot.|Identifies exact code tested.||executions.success / duration_ms|Execution outcome and elapsed milliseconds.|Operational history, not automatically a controlled benchmark.|

PAGEBREAK
# APPENDIX D  REQUIREMENTS TRACEABILITY
TABLE|Project objective|Code location|Current evidence|Outstanding evidence||Skill representation|skills.py; approved SKILL.md directories|Structured fields and generated frontmatter.|Finalize schema explanation and compatibility claims.||Dynamic proposal|agent.py; app.py|Foundry proposal tool and draft delivery.|Study candidate completeness and failure rate.||Validation|skills.py; app.py|Python entry-point/source checks and child-process tests.|Complete documented verification evidence.||Approved reuse|agent.py; skills.py|Runner skill loading/list/execution tool.|Measure relevance and correct selection.||Lifecycle governance|skills.py; data/skills.sqlite|Version snapshots, audit rows, status transitions.|Assess consistency/recovery limitations.||Feedback/evolution|agent.py; app.py|User feedback and proposed revision/diff flow.|Evaluate accepted revisions and regressions.||Semantic retrieval|Not present in current implementation|Lexical/metadata matching only.|#TODO Design and evaluate if retained in final scope.||Comparative evaluation|Test files and project documentation|Test infrastructure exists; no study supplied.|#TODO Complete study or formally scope out.|

PAGEBREAK
# APPENDIX E  TEST AND EVALUATION TODO TEMPLATE
#TODO Copy this table for each experiment after defining the protocol. Keep raw outputs in a separate evidence folder and record its path in the final report.

TABLE|Field|Value to complete||Experiment ID/date|#TODO||Purpose/research question|#TODO||Provider/model/endpoint type|#TODO||Application commit or code snapshot|#TODO||Task set/inclusion criteria|#TODO||Baseline condition|#TODO||ASF condition and skill versions|#TODO||Run count and order|#TODO||Scoring rubric/evaluator|#TODO||Raw evidence location|#TODO||Summary results|#TODO||Failure analysis/limitations|#TODO||Guide review/approval|#TODO|

PAGEBREAK
# APPENDIX F  GLOSSARY AND ABBREVIATIONS
TABLE|Term|Meaning||Agentic AI|An application pattern in which a model selects actions or tools to pursue a task.||ASF|Agent Skill Foundry, the project framework and application.||Candidate skill|A proposed capability held for review and not yet approved.||Lifecycle|Governed stages and transitions a skill passes through.||Model provider|Configured service/endpoint supplying language-model responses.||SSE|Server-Sent Events, the streaming format used by chat routes.||Skill artifact|Structured capability represented by instructions and optional code/resources.||Skill slug|Lowercase identifier used for a skill record and directory.||Source hash|Digest used to identify the exact executable code tested.||Vector retrieval|Similarity search over embeddings; not implemented in current ASF.||Version snapshot|Stored content/metadata record for a previously approved revision.|

PAGEBREAK
# APPENDIX G  SCREENSHOTS AND FINAL PRINT CHECKLIST
#TODO Insert genuine numbered screenshots here. Captions should describe only what is visible, and each figure must be cited in the relevant chapter.

Figure G.1 Skill Foundry workspace — #TODO

Figure G.2 Candidate skill review — #TODO

Figure G.3 Candidate test result — #TODO

Figure G.4 Approved skill detail and version history — #TODO

Figure G.5 Skill Runner executing an approved skill — #TODO

Figure G.6 Logs dashboard with safe, non-sensitive sample data — #TODO

## G.1 Final print checklist
☐ Confirm all #TODO items are completed or intentionally retained with guide approval.

☐ Update the contents table and verify page numbers in Word.

☐ Verify one-inch margins, Times New Roman, prescribed sizes, justified content, and 1.5 spacing.

☐ Ensure figures/tables are numbered, titled, and referred to in the text.

☐ Obtain original guide/department signatures and use approved certificate text.

☐ Check references and in-text citations; remove any unused source.

☐ Remove secrets from screenshots and logs.

☐ Print a proof copy and check page order and binding-side margins.

PAGEBREAK
# APPENDIX H  DETAILED USE CASES
## H.1 Use case UC-01: Propose a reusable skill
Primary actor: skill curator. Preconditions: the Foundry workspace is open and the model provider is configured. Trigger: the user describes a repeatable procedure and asks to turn it into a skill. The agent clarifies essential missing details when needed and prepares a candidate with a name, purpose, type, instructions, input contract, expected output, tests, dependencies, permissions, tags, and optional source. The result is a draft. Postcondition: the draft is visible for review but is not available in Runner and has not been written as an approved skill. Exception cases include missing provider configuration, invalid proposal structure, repeated proposal validation failure, and inability to repair code source.

## H.2 Use case UC-02: Review and test a candidate
Primary actor: skill curator. Preconditions: a candidate draft is displayed. The curator inspects each contract field, edits inaccurate or overbroad text, and chooses representative valid and invalid inputs. For Python/hybrid candidates, the curator runs the candidate through the configured backend and inspects both the returned value and captured output. A failing test should lead to revision or rejection. A passing test is limited to its input case and should be followed by additional meaningful cases when the behavior has edge conditions. Postcondition: the draft holds test history; it remains unapproved until a separate accept action.

## H.3 Use case UC-03: Approve a tested candidate
Primary actor: skill curator. Preconditions: the candidate has been reviewed and, if executable, has a passing test for its current source. The curator explicitly accepts the draft. The application checks the relevant gate, persists the approved content and metadata, writes the skill files, creates a version history row, and adds an approval audit event. Postcondition: the approved record can be discovered by the library and made available to Runner. If code has changed after the passing test, approval must not proceed until a fresh test passes. A tool error or missing sandbox should be reported as an unsuccessful transition, not implied approval.

## H.4 Use case UC-04: Run an approved skill
Primary actor: task user through Runner. Preconditions: a relevant skill is approved and its required runtime is available. The user submits a task. The Runner agent may inspect approved capabilities and select a plausible match. For a Python/hybrid skill, it supplies JSON inputs to the execution function. The execution path verifies approval/type, invokes the child process, captures status/output/error and duration, and records the attempt. Postcondition: the agent receives an execution result and should describe only what that result supports. If no relevant skill exists, Runner can answer using its available model/tools without silently creating or approving a skill.

## H.5 Use case UC-05: Revise an approved skill
Primary actor: skill curator. Preconditions: an approved skill exists. The curator requests a manual or agent-assisted change. An agent-assisted proposal returns changed fields and a diff while leaving the stored skill unchanged. The curator reviews and applies the proposed content. Executable changes are tested before promotion. Success creates a new version and preserves the prior snapshot; failure leaves the prior approved version current. Postcondition: the library shows the new version only after the guarded update succeeds.

## H.6 Use case UC-06: Deprecate a skill
Primary actor: skill curator. Preconditions: a skill record exists. The curator selects deprecation after determining that a capability is stale, redundant, or unsuitable for normal use. The application changes its status and records an audit entry. Postcondition: the skill is omitted from normal Runner loading while its record remains available for administrative inspection. The current interface does not implement a separate archive state or automatic deletion policy.

## H.7 Use case UC-07: Configure provider and runtime
Primary actor: local operator. Preconditions: project dependencies are installed and the user can edit local settings. The operator chooses a compatible provider profile or Azure deployment, ensures the key remains in the designated environment variable, and verifies the display state without exposing the secret. The operator chooses Docker or local execution using ASF_SANDBOX_BACKEND. Postcondition: subsequent agent calls use the selected profile and skill execution uses the selected runner. Provider compatibility, network access, Docker availability, and endpoint support are environmental dependencies rather than guarantees made by ASF.

PAGEBREAK
# APPENDIX I  ALGORITHMIC WORKFLOWS
## I.1 Candidate promotion logic
The promotion rule can be represented as a sequence of guards. First, confirm a draft exists and its fields satisfy the proposal contract. Second, if the skill is Python or hybrid, locate the most recent successful test attempt and compare the tested code snapshot with the current candidate code. Third, require an explicit user accept action. Fourth, generate the stable slug and determine the next version number from the current record. Fifth, write the approved artifact and database records. Sixth, add an audit event. The sequence is an explanation of the current code path; it is not a claim that every operation is part of one atomic transaction.

The current implementation’s order of file and database writes leaves a possible partial-update condition if the process stops between them. An operational repair strategy could verify the SQLite status and directory contents at startup, but no automated reconciliation process currently exists. A future implementation could write to temporary paths, commit a database transaction, atomically rename the files, and record repairable operation state. Such a change would need careful handling when a process fails at each transition point.

## I.2 Candidate test flow
The test function receives Python source and a JSON input object. It prepares a temporary execution directory under the sandbox data area, writes the source and input envelope, launches the configured runner, and waits up to the configured time limit. It captures standard output and error, reads the return envelope, checks whether the returned value is JSON-serializable, and constructs an outcome containing success/status, duration, source hash, and available output/error fields. It records the attempt in SQLite. When testing an in-memory draft, the route also stores the result alongside a snapshot of the skill that was tested.

This process is useful for reproducible interface checks but does not establish general correctness. The test harness runs only the provided inputs. It does not automatically install dependencies, inspect all possible side effects, or prove that external requests are appropriate. More extensive validation could use declared test suites, dependency locks, filesystem/network policy, and adversarial cases.

## I.3 Version update flow
For an approved-skill edit, ASF reads the existing record, combines it with the proposed content, selects the supplied validation input or a declared test case, and runs executable source when the type requires it. If testing fails, the function returns the failure and does not promote the content. If it passes, the promotion routine computes the next version and records a snapshot. This preserves a historical state that can be compared with the current record. The present interface does not implement a one-click rollback workflow, although stored versions provide a basis for one.

## I.4 Retrieval boundary
The approved library filter searches text fields and tags. It is distinct from the model’s interpretation of a task. The application can expose a filtered library or approved skill files to Runner, after which the agent may choose a skill. This architecture contains two decisions: software-level discovery and model-level task fit. Future evaluation should record both the retrieved candidates and the one chosen, so that retrieval failures can be distinguished from selection failures. A single success/failure outcome cannot explain which stage failed.

PAGEBREAK
# APPENDIX J  DEPLOYMENT AND CONFIGURATION NOTES
## J.1 Local development environment
The project uses Python 3.12 or newer according to the package metadata and README. A virtual environment isolates Python dependencies from other projects. requirements.in is the human-maintained list and requirements.txt is the install file. A local .env file contains provider configuration and must remain outside version control. The source tree includes .gitignore rules for local environment and runtime data. The application should be started from the project root so data paths resolve as expected; run.py also establishes the project working directory.

## J.2 Provider profile fields
The provider profile represents provider type, a base URL or Azure endpoint, model/deployment name, API version where applicable, and an environment variable containing the key. Multiple profiles can appear in the model selector. The configuration API returns safe display fields but not the secret value. The developer should record the provider/model used for any experiment without including key material. Since model endpoints can differ in tool-calling or structured-output support, a profile being syntactically valid does not guarantee that every model feature works.

## J.3 Persistent and volatile state
TABLE|Data class|Storage location|Effect of process restart||Approved skill record|SQLite database|Persists.||Approved skill instructions/source|skills/approved directory|Persists as files.||Version, audit, execution entries|SQLite database|Persist unless database is removed.||Unapproved draft|In-memory dictionary|Lost.||Foundry conversation|Process-memory list|Lost.||Runner conversation|Process-memory list|Lost.||Provider configuration|Environment/.env-backed settings|Depends on saved configuration path.||Logs|Rotating file under data/logs by default|Persist and may contain sensitive debugging details.|

## J.4 Backup considerations
A manual backup should include the SQLite database, approved skill folders, and any configuration sample needed to reconstruct settings, while excluding secrets unless stored under an explicitly protected backup policy. A database-only backup may omit source files; a folder-only backup may omit lifecycle history and status records. Because the two stores are not written atomically together, a restore should compare each approved database record with its expected skill directory and source file. The prototype does not provide a backup/restore command or an integrity reconciliation report.

PAGEBREAK
# APPENDIX K  MANUAL SCENARIO PLAN #TODO
The following scenarios are a proposed manual check list, not a record of executed tests. Mark the observed result only after performing the step against the report’s identified code version.

TABLE|Scenario|Procedure|Expected observation|Observed result||K-01 Workspace split|Open Foundry and Runner and inspect available controls.|Foundry exposes lifecycle controls; Runner exposes task use.|#TODO||K-02 Draft isolation|Create a candidate and check the approved library/Runner.|Candidate remains unapproved and is not loaded by Runner.|#TODO||K-03 Current-source gate|Run a passing test, alter code, then attempt acceptance.|Stale result does not satisfy current-code approval gate.|#TODO||K-04 Explicit approval|Accept a reviewed candidate after conditions pass.|Approved record, version snapshot, and audit entry exist.|#TODO||K-05 Execution failure|Use an input expected to fail or an unavailable runner.|Failure is reported and no success is claimed.|#TODO||K-06 Version update|Revise approved code with a passing test.|New version is recorded; earlier version remains in history.|#TODO||K-07 Failed revision|Submit a revision that fails its test.|Prior approved version remains current.|#TODO||K-08 Deprecation|Deprecate a skill and query Runner loading.|Deprecated skill is excluded from normal loading.|#TODO||K-09 Restart behavior|Create draft/chat, restart process, inspect state.|Draft/history are absent; approved persisted records remain.|#TODO||K-10 Secret display|Inspect settings responses and UI with a configured key.|Key value is not returned in safe display state.|#TODO|

PAGEBREAK
# APPENDIX L  REPORT SOURCE AND EVIDENCE REGISTER
TABLE|Source/evidence|Report use|Status||Submitted project synopsis PDF|Project title, student/guide details, aims, scope, proposed methodology.|Reviewed; treated as proposal context, not proof of implementation.||Project README|Setup, application behavior, documented limitations, technology references.|Reviewed in project directory.||Technical architecture document|Routes, state, lifecycle, database schema, sandbox, tests, security boundaries.|Reviewed in project directory.||Application and lifecycle code|Implementation claims and module responsibilities.|Inspected; tests not rerun for this report.||Existing database inventory|Presence of lifecycle/version/audit/execution data.|Read-only inventory; not used as a controlled evaluation.||KSOU M.Sc. Computer Science programme guide|System-project chapter structure and reference formatting example.|Official public PDF reviewed; instructor note takes precedence on typography.||Primary technical sources [2]–[9]|Background on agent/tool use, skill format, risk management, database and container documentation.|Checked online on 1 November 2026.||Screenshots|Visual evidence of the actual user interface.|#TODO Capture genuine safe screenshots.||Evaluation dataset/results|Comparative performance evidence.|#TODO Not provided; do not claim measured benefits.||Publication|Publication details.|Not applicable; student confirms no paper was published or required.|

PAGEBREAK
# APPENDIX M  ABSTRACT OF KNOWN IMPLEMENTATION LIMITS
This appendix condenses operational boundaries for reviewers. It is not a substitute for the detailed discussion in Chapters 5, 6, and 8.

The application is a local, single-process prototype. Chat transcripts and unsaved candidates are volatile. The persistent library is split between SQLite and filesystem artifacts. There is no cross-store transaction or automatic reconciliation. Search is based on metadata and lexical matching, not vector embeddings. Agent results depend on an external model endpoint, and some providers may not support all structured tool behavior in the same way.

The executable skill runner supports Docker and local modes. Docker applies constraints but has not undergone formal security review. Local mode launches a child process but does not remove the Windows account’s permissions. Both modes have external dependency and network implications. The skill contract constrains expected inputs and return values but cannot guarantee that a candidate is harmless or correct for all possible inputs.

No controlled comparison has been completed for this report. Test source files are present, but no new run is claimed. Stored database execution records reflect application activity and are not a benchmark. Claims about reduced latency, model tokens, improved success, retrieval quality, or general reliability must wait for a documented evaluation.

PAGEBREAK
# APPENDIX N  FINALIZATION LOG #TODO
Use this table while completing the draft. Record changes and evidence so that the final report can be reviewed quickly.

TABLE|Item|Owner|Status/date|Evidence or action||Guide certificate wording|Student and guide|#TODO|Confirm current departmental template.||Chairperson certificate/signature|Department|#TODO|Obtain original approval/signature.||Acknowledgement|Student|#TODO|Write and proofread personal text.||Test run record|Student|#TODO|Optional/report only if useful and required.||Baseline comparison|Student with guide|#TODO|Define protocol or remove claims and retain as future work.||Screenshots|Student|#TODO|Capture safe current implementation views.||References|Student|#TODO|Verify source metadata and citation consistency.||TOC/page numbers|Student|#TODO|Refresh in Word after final content edits.||Print proof|Student|#TODO|Review before binding/courier.||Submission date|Student/guide|#TODO|Confirm exact expected date.|

PAGEBREAK
# APPENDIX O  ARCHITECTURAL DECISION RECORDS
## O.1 One application with two workspaces
Decision: serve Foundry and Runner from one FastAPI application and one local process while giving them separate pages, routes, prompts, tool sets, and conversation lists. The motivation is to make user intent and agent permissions clearer without duplicating the skill library or persistence layer. Shared configuration and approved skill records simplify local setup. The cost is that the prototype’s process-global state is not coordinated across multiple workers and the two roles are not authenticated identities. This choice is suitable for a local single-user demonstration; it should be revisited before concurrent or network deployment.

## O.2 SQLite plus readable skill files
Decision: keep structured state in SQLite and approved instructions/source in per-skill filesystem folders. SQLite supports status/version/audit queries; files keep skill instructions inspectable and compatible with the SKILL.md convention. The trade-off is a consistency boundary across two storage mechanisms. Current writes are not committed as one cross-resource transaction. A recovery-capable design would use staged writes, operation identifiers, reconciliation, and backups. The report describes the current implementation and does not imply those recovery features already exist.

## O.3 Local lexical retrieval in the first runnable build
Decision: use local weighted token matching with small synonym groups and fuzzy token matching rather than add an embedding model or vector database. This keeps the project dependency-light and deterministic for a small local library while helping with basic paraphrases. Its cost is limited conceptual understanding and possible false positives; no relevance benchmark has been run. Future evaluation should compare this scorer with labeled queries and report retrieval errors separately. ChromaDB is not in the installed project dependencies and is not claimed as implemented.

## O.4 Child-process execution
Decision: run Python code outside the FastAPI process. Docker mode is the default and applies resource/filesystem controls; local mode provides a compatibility option for a Windows host. The trade-off is that local mode is not isolation and Docker still requires operational setup and threat review. The application exposes a warning to distinguish the backends. A production deployment would need a more restrictive execution boundary, dependency policy, and security assessment.

## O.5 Explicit review before promotion
Decision: keep candidate creation separate from approval. Model-generated content remains a draft; the user sees its fields and tests, then accepts or rejects. Executable acceptance requires a passing test for current source. The trade-off is additional human effort and slower lifecycle throughput. That effort is intentional in the prototype because syntactic validity does not establish correctness or safe behavior. Future automation should gather evidence and propose changes without silently removing the approval boundary.

PAGEBREAK
# APPENDIX P  OPERATIONAL FAILURE MODES
## P.1 Model provider unavailable
If provider settings are missing or an endpoint rejects a request, the agent cannot complete proposal, revision, or chat work as expected. The application reports configuration/invocation errors through its routes or stream. The operator should verify endpoint, model/deployment, credentials, network access, and provider feature support. A missing model call must not be represented as a successful skill proposal.

## P.2 Docker unavailable
When Docker is selected but the engine or image is unavailable, executable tests and runs may return a sandbox-unavailable outcome. The interface should preserve this distinction from a skill-level test failure. A reviewer should not approve executable source on the assumption that it passed. The project offers local mode as a compatibility alternative, but its permission boundary is materially weaker and requires trusted code.

## P.3 Invalid input or runtime exception
A skill can reject inputs, raise an exception, exceed the timeout, emit too much output, or return a non-JSON-serializable value. These are execution outcomes. The caller should inspect the structured status and error and avoid presenting partial stdout as the skill’s returned result. A test plan should include malformed inputs and expected error behavior when such inputs are within scope.

## P.4 File/database inconsistency
An interruption during approval or update can leave filesystem and database state out of sync. The approved-file loader checks the database record/status before exposing a Markdown file, but there is no automatic consistency repair. Before manually recovering a project copy, preserve a backup of both the database and approved folders, inspect current records and files, and record any correction. This draft does not claim a recovery procedure has been tested.

## P.5 Process restart
An application restart discards draft and conversation globals. Users should save any required proposal details outside the chat before restarting or use the approved library once a skill is accepted. The SQLite database and approved folders persist, subject to ordinary disk protection and backup. This behavior is a product constraint and should be included in user instructions.

## P.6 Sensitive information in logs
The logs are useful for debugging and request correlation, but verbose logging can record prompts, proposal payloads, tool inputs/outputs, and generated source. Before sharing a log file or screenshot, inspect it for credentials or personal information and redact them. The current application does not provide a complete log-retention or redaction interface. Keep local log files under appropriate account permissions.

PAGEBREAK
# APPENDIX Q  EVALUATION DESIGN DETAIL #TODO
## Q.1 Research question
#TODO Confirm with the guide whether the final report will include a small comparative study or only a documented verification plan. A possible question is: for a fixed set of repeated procedural tasks, how does allowing Runner to use a previously approved ASF skill affect task outcome and operational overhead compared with the same baseline agent without persistent skill reuse?

## Q.2 Conditions
The baseline condition should use the same model/provider and a comparable prompt/tool environment while withholding the approved reusable skill. The ASF condition should use the same request and tool capabilities with a specific approved skill version available. If the Foundry generation process itself is under study, define a separate condition rather than combining skill generation and reuse into a single treatment. Record model identifier, provider configuration, temperature or other generation settings, tool availability, application source revision, and any retries.

## Q.3 Task selection
Use a small task set that is sufficiently varied to avoid testing one narrow example while still allowing objective scoring. Include tasks for which the skill is relevant, tasks where near-match wording tests retrieval, and tasks where no skill should be selected. Store each task prompt, expected result/criteria, required inputs, relevant skill, and scoring rule before running either condition. Do not tune one condition after observing results unless the change is documented and both conditions are rerun.

## Q.4 Outcome definitions
Define success before executing the experiment. A task may require an exact structured output, valid API call outcome, or rubric-based result. Retrieval relevance should be scored independently from final task success. Efficiency measures should specify start/end timestamps and whether network/model latency is included. Token counts should be reported only when the provider supplies them. Record failures such as no skill selected, wrong skill selected, skill invocation error, model response error, incorrect result, and evaluator disagreement separately.

## Q.5 Repetition and analysis
Repeat each condition enough times to observe variation from nondeterministic model responses. Randomize or counterbalance order where practical to reduce order effects. Keep raw per-run results; summarize counts and suitable descriptive statistics, and avoid overinterpreting small samples. If a human rubric is used, document who scored outputs and how disagreements were resolved. Report the task count, exclusions, retries, missing data, and protocol deviations.

## Q.6 Reporting template
TABLE|Task ID|Condition|Skill/version|Retrieval judgment|Outcome score|Latency|Model/tool usage|Failure category||#TODO-01|Baseline / ASF|#TODO|#TODO|#TODO|#TODO|#TODO|#TODO||#TODO-02|Baseline / ASF|#TODO|#TODO|#TODO|#TODO|#TODO|#TODO||#TODO-03|Baseline / ASF|#TODO|#TODO|#TODO|#TODO|#TODO|#TODO|

## Q.7 Interpretation limits
Even if one condition performs better on a small task set, conclusions must be restricted to the tested model, skill versions, tasks, and environment. A result may reflect prompt differences, provider changes, execution reliability, retrieval behavior, or evaluator judgment. The study should not claim that ASF universally improves agent quality. Report both benefits and costs, including review effort, setup overhead, execution errors, and failure cases.
