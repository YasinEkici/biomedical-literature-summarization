# Agent Workflow — Biomedical Scientific Summarization
Version 1.1 · 2026-12-08

## 1. Purpose and authority
This is the project-specific working agreement for coding agents, not a scientific protocol. The course brief defines mandatory deliverables; Ultimate Project Guide v1.1 defines the current scientific approach; Model Training Protocol specifies operational training. If inconsistent, report the conflict and propose a resolution rather than silently changing scope. The immediate objective is a completed course project; publication is a possible later extension. Do not optimize for publication at the expense of delivery.

## 2. Roles
- Researcher: approves scientific scope, key decisions and experiment plans; runs authorized Colab jobs; reviews results and claims.
- Coding agent: inspects the repository, proposes plans, implements approved slices, tests, records evidence and handoff. Never claim an unobserved GPU run succeeded.
- Review assistant: independently critiques plans, scientific reasoning, results and literature. Keep decisions in the repo rather than relying on chat memory.
- Coding agent manages routine Git operations within approved execution plans under the canonical Git and authorship policies in §7. GitHub Desktop is the researcher's monitoring, review and manual control interface; the researcher explicitly approves merges into main.

## 3. Minimal documentation map

| File | Owns | When |
|---|---|---|
| AGENTS.md | Short reading map, active plan, guardrails | Initialization |
| CLAUDE.md | Pointer to AGENTS.md if Claude Code used | Initialization |
| README.md | Human entry, setup, status | Initialization |
| docs/PROJECT_CONTEXT.md | Short stable scope and document pointers | Initialization |
| docs/AGENT_WORKFLOW.md | This agreement | Initialization |
| docs/ULTIMATE_PROJECT_GUIDE_v1.1.md | Scientific plan and research rationale | Input |
| docs/MODEL_TRAINING_PROTOCOL.md | Training/inference and runtime contract | Input |
| docs/DECISIONS.md | D-IDs, rationale, alternatives, consequences | Initialization |
| docs/exec-plans/TEMPLATE.md | Plan structure | Initialization |
| docs/exec-plans/active/, completed/ | Execution plans and evidence | Initialization |
| docs/exec-plans/tech-debt.md | TD-IDs, impact, next action | Initialization |
| docs/CLAIMS.md | Supported, unsupported, qualified claims | Initialize empty; populate with evidence |
| docs/literature/registry.yaml + papers/<category>/<id>/note.md | Bibliographic records and explicitly verified claim anchors | As sources are used |
| docs/DATA.md | Collection, licenses, schema, exclusions, split references | First data plan |
| docs/EVALUATION_PROTOCOL.md | Metric definitions, selection, leakage and comparison rules | Draft before pilot; finalize before main test |
| configs/ | Actual settings, one source of truth | As needed |
| results/registry.csv | Small canonical run/metric index | First experiment |

Do not duplicate the Guide as a separate RESEARCH_PLAN. Keep AGENTS.md concise (aim <80 lines); link to deeper material. No placeholder-only document explosion. Do not maintain a second results table manually. No mandatory automated doc audit, CI/CD, experiment tracker or extra documentation unless useful.

## 4. Execution plans
Use numbered plans with status, objective, scope/non-goals, relevant source/decision IDs, inputs, slice acceptance criteria, proposed outputs, risks and closure. Plans 000–002 completed; Plan 002 broad S3/S4 reviews deferred, not scientifically completed (D-014). **Plan 003 — Parkinson Corpus Construction and Data Quality** is completed and researcher-approved through S6 (11 December 2026): D-006 is closed at 300 main records, 10 independent pilot records and 7 accepted reserves. The researcher authorized closure commit/push and merge/push into updated main. Plan 004 closed with researcher approval on 12 December 2026. Plan 004 S0–S4 are complete, including observed Colab runs and pilot analysis. Plan 007 is active under D-034. The local histories of 005 and 006 are integrated on the dedicated 007 branch. Training, generation and offline evaluations are recorded. Both S6 researcher reviews remain open. Consult [the reporting entry point](reporting/README_FIRST.md) before any writing or presentation work. No new experiment or acquisition. See D-004/D-024 for the reported oral guidance and D-011 for pending instructor approval. D-017 supersedes historical 200-candidate/checkpoint limits and separates corpus acceptance from input readiness. Shared database names alone do not establish study-family membership. P-049 Xia belongs to later biomedical representation preparation. Plan 001 S4 remains canonical for corpus/parser requirements; Guide phase IDs and execution plan numbers are distinct.

Before drafting each scientific development plan (D-014), identify relevant existing registry records, DR sections and paper notes. Reuse verified claims unless new evidence, a version change or a different application boundary warrants rechecking; where needed read the archived primary sections, tables and supplements to the depth required by the decision. Record claim evidence and scope in the existing note/registry before using it to design the plan; separate source findings, project inferences and untested hypotheses. Combine this evidence with actual data properties, experiment results and compute budget, then submit the plan for researcher review. Unverified DR claims are leads, not implementation grounds. Expand the inventory only for a concrete decision that existing evidence cannot support. This is a planning input, not a post-implementation formality; no separate literature reports or mandatory full-paper audits.

Plan draft → researcher review → approved slices → evidence → closure. For each slice: state intended changes and acceptance checks; implement within scope; show exact commands, pass/fail, artifact identifiers and remaining issues. Routine reversible fixes within the approved slice need no separate approval; changes to research design, budget, data, evaluation, external services or destructive actions require explicit decision. Logical commits, not a mandatory commit per tiny action. No next plan without review.

At closure record outcomes, tests, run IDs, decisions/debt changes and next step; move completed plan, update AGENTS/README status. Status must reflect actual execution.

## 5. Decisions, debt, claims and literature
- D-001 etc.: date, context, options, selected decision, rationale, impact, related plan/run, status. Supersede; do not erase history. Routine implementation details belong in config, not separate decisions.
- TD-001 etc.: date, concrete issue, impact on science/reproducibility, severity, fix-before stage, status and evidence. Unresolved blockers must not be disguised as done.
- C-001 etc.: exact qualified claim, evidence IDs, scope and limitations. Separate unsupported claims. No pure parameter-count causality from heterogeneous models; no claims of systematic review/meta-analysis from Task B; no publication-level generalization from a small pilot.
- Literature files (D-013): use docs/literature/papers/<category>/<paper_id>/ for tracked note.md and ignored full texts/raw supplements. One primary category, unchanged paper IDs and priorities; cross-topics stay in the single registry. Verify target hashes before retiring old copies; preserve manual acquisition and unknown rights.
- Literature registry entry: stable paper ID, citation/DOI/URL, role, verification status, note path. Note: research question, data/split/model/metric, exact result and table/page if verified, what is adapted, what differs, caveats. Deep Research reports are leads, not verified primary publications. Keep legacy and current reports separately; read only relevant sources. Respect paper licenses; do not commit restricted PDFs/full text.
- A run result requires actual artifacts, provenance and metric validation; unit tests alone are not proof of scientific validity.

## 6. Lightweight scientific guardrails
Draft evaluation before pilot; refine using independent pilot or fold-local validation. Do not repeatedly freeze and version every exploratory change. Before the main external tests, record selected representation, splits, comparison rules, config and metric definitions; no test-driven selection. Group isolation, target leakage prevention and licensed data access apply from day one. Any later change with test exposure is explicitly exploratory or requires fresh independent evaluation. Do not invent scores, papers, PMIDs or evidence. Never conflate A-generated summaries with original abstracts used in B.

## 7. GitHub, Colab and Drive
Private GitHub repo contains code, configs, notebooks, docs, safe small manifests and results indexes. Drive contains approved raw/processed data, splits, model/checkpoint artifacts and logs. Refer to Drive artifacts by logical path, version and hash, not machine-specific absolute path. Colab is the GPU runner; core Python logic belongs in src/ and notebooks orchestrate execution. Local machine is for coding and CPU tests, not required GPU training.

Use uv with pyproject.toml and a single uv.lock for local development and Colab (D-002); do not keep independent requirements or locks. Record actual GPU/runtime/software revisions and run IDs. Follow Model Training Protocol for checkpoint/resume, selection, prediction completeness and OOF verification. Never commit secrets, access tokens, checkpoint weights or restricted data; clear notebook outputs containing sensitive content. Private repo access in Colab must use authorized credentials, never embed them in notebooks. The researcher controls GPU execution; Git operations follow the policy below.

Suggested structure: src/ (collect, parse, representation, training, inference, evaluation, synthesis), notebooks/, configs/, tests/, results/, docs/, gitignored scratch/. Create directories when needed, not merely for appearance.

### Git and branch policy

- Create a dedicated branch from updated main for every approved execution plan: plan/<NNN>-<short-name>.
- Complete all slices within the corresponding plan branch.
- Never implement an active plan directly on main.
- You are authorized to perform routine Git operations, including fetch, safe pull, branch creation, selective staging, commits and pushes to the active plan branch.
- Inspect staged changes before every commit.
- Never commit credentials, restricted documents, raw datasets, model weights or unintended user changes.
- Respect the project's .gitignore and document sharing policy.
- Use meaningful English commit messages at logical implementation checkpoints.
- Do not request separate approval for every routine commit or push within an approved execution plan.
- Verify acceptance criteria, tests and documentation before requesting plan closure.
- Merge into main only after explicit researcher approval.
- After approval, execute the merge and push the updated main.
- Start every new plan from the updated main branch.
- Never force-push, perform destructive resets, rewrite shared history or discard user changes.
- Do not silently resolve significant merge conflicts.
- GitHub Desktop remains the researcher's monitoring and manual control interface.

Safe pull uses fast-forward-only updates; divergence or significant conflicts must be reported without resetting, rebasing shared history or discarding changes. A plan approval authorizes routine Git work, not a merge into main.

### Git authorship and collaborator policy

- Never add Claude, Anthropic, Codex, OpenAI or any other AI agent as a GitHub repository collaborator or contributor through repository settings.
- Do not add unsolicited Co-authored-by trailers, AI signatures or "Generated by Claude Code" messages to commit messages.
- Preserve the researcher's configured Git author identity.
- Do not modify Git user.name or user.email.
- Do not modify repository access permissions.
- Do not invite external users or services to the repository.

These sections are the canonical project Git policy (D-007). AGENTS.md provides concise mandatory reminders; CLAUDE.md inherits them through AGENTS.md. Repository documentation is authoritative; any available persistent project memory is supplementary. Keep this policy in existing project files rather than creating parallel policy documents.

## 8. Initial agent prompt
Read the supplied course brief, Ultimate Project Guide v1.1, Model Training Protocol and this workflow. Inspect the existing local repository. Draft Plan 000 for minimal initialization: document inventory and canonical ownership, initial structure, dependency and Colab bootstrap strategy, .gitignore, scientific safeguards, slice acceptance criteria and open decisions. Preserve source files. Identify conflicts without resolving them silently. Do not collect data, select a disease, run GPU training or publish an unapproved draft. Present the plan for review before implementation; after approval, use the Git policy above.

## 9. Typical handoff prompt
Read AGENTS.md and the active plan. Implement only the approved slice. Use the relevant source documents and verify dependencies. Report changes, exact tests and actual outputs, limitations, decisions/debt entries and next step. Inspect staged changes and commit/push logical checkpoints to the active plan branch under §7. Request explicit researcher approval before merging into main. Do not duplicate scientific details across docs or expand scope without approval.
