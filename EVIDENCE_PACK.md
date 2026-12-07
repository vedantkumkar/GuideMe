# GuideMe Codex Evidence Pack

GuideMe is a proposed screen-aware digital tutor that lets users perform each guided action themselves. This index records discovery and repository initialization. S002 rechecked the official stage order in the [organizer submission form](https://docs.google.com/forms/d/e/1FAIpQLScmhNGybHj5MBDIqfYy_u_bZWBR7xec9_VbiInaSVbRYESVjg/viewform).

## Session S001 — Understand

The first attempt stopped when the workspace was empty, Git was absent and `PROJECT_BRIEF.md` was missing. The user reported that they resolved the prerequisites. On resumption, Codex observed the initialized repository, unborn `master`, and the untracked 50,339-byte brief. The brief and official sources informed the requirements, scope, risks and experiment proposal. No technical experiment was executed.

- [Original prompt](evidence/sessions/S001-understand/prompt.md)
- [Session report with blocker history, source trail and verification](evidence/sessions/S001-understand/session-report.md)
- [Machine-readable S001 metadata](evidence/sessions/S001-understand/metadata.json)
- [Project analysis](docs/understanding/PROJECT_ANALYSIS.md), [primary research record](docs/RESEARCH.md) and [competition audit](docs/COMPETITION.md)
- [Requirements](docs/understanding/REQUIREMENTS.md), [risk register](docs/understanding/RISK_REGISTER.md), [MVP scope](docs/understanding/MVP_SCOPE.md) and [proposed experiment](docs/understanding/FEASIBILITY_PROPOSAL.md)

## Session S002 — Repository initialization

Established persistent repository guidance, decision and handoff records, a development workflow, and an evidence manifest. The initial guide from the preceding chat turn was preserved byte-for-byte. A literal `/init` invocation was not observed. Plan was still pending at S002 close.

- [Prompt](evidence/sessions/S002-init/prompt.md), [initial guide](evidence/sessions/S002-init/agents-initial.md), [session report](evidence/sessions/S002-init/session-report.md), and [metadata](evidence/sessions/S002-init/metadata.json)
- [Repository guide](AGENTS.md), [current context](.agent/CONTEXT.md), [decisions](docs/DECISIONS.md), and [development workflow](docs/DEVELOPMENT_WORKFLOW.md)
- [Manifest](evidence/manifest.json), [manifest schema](evidence/schema.json), and [model-usage log](evidence/model-usage.jsonl)

The exact prompt snapshots contain a local workspace path. Review raw evidence for publication and use a redacted public copy where needed.

## S003A and S003B — Plan

The operator subsequently confirmed S001/S002 review, approved S003A with amendments and authorized persistence. Local baseline `482c82600067cb1c5b615460fb3e5ed661b3055c` predates persistence. Public GitHub publication remains pending. The premature implementation instruction was cancelled with a clean worktree.

- S003A [prompt](evidence/sessions/S003A-plan/prompt.md), [plan response](evidence/sessions/S003A-plan/plan-response.txt), [report](evidence/sessions/S003A-plan/session-report.md), and [metadata](evidence/sessions/S003A-plan/metadata.json)
- S003B [amendment prompt](evidence/sessions/S003B-persist/prompt.md), [report](evidence/sessions/S003B-persist/session-report.md), and [metadata](evidence/sessions/S003B-persist/metadata.json)
- [Approved master plan](.agent/plans/S003-MASTER-PLAN.md) and [S004 smoke ticket](docs/tickets/TICKET-001-WINDOWS-FEASIBILITY.md)

Review the originals for local workspace details before publication. Raw session logs stay private.

## Lifecycle evidence

| Stage | Status | Evidence |
|---|---|---|
| Understand | Complete and subsequently reviewed | [Session report](evidence/sessions/S001-understand/session-report.md) |
| Plan | Complete in S003A/S003B | Approved architecture, amended roadmap and S004 smoke ticket. |
| Build | Pending | No application source or artifacts. |
| Test | Pending | S001 verified documentation and repository scope. Product tests remain pending. |
| Review | Pending | Independent implementation review has yet to occur. |
| Document | Pending | Discovery documents support Understand. The dedicated product documentation stage remains pending. |
| Ship | Pending | No published release or hosted product demo. |
| Automate | Pending | No project CI or release workflows executed. |

## Judging evidence available now

| Rubric area | Evidence to date |
|---|---|
| Lifecycle coverage | Understand artifacts and verification above. |
| Codex capability fit | Workspace inspection, primary-source lookup, documentation editing and repeatable checks for evidence integrity. |
| Model and effort discipline | S001/S002 requested Sol with High/Medium respectively. S003A requested Astra High and S003B requested Sol Medium. Runtime models are documented for S003A/B and per-request effort remains unconfirmed. |
| Working result and engineering craft | Product results, tests, benchmarks and release evidence are pending. |
| Problem and originality | Primary survey context and source corrections, and public competitor/prior-art research. User and comparative outcome measurements are pending. |

Commit references and release information will be added when they exist and can be verified. [Competition audit and source links](docs/COMPETITION.md)
