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

Established persistent repository guidance, decision and handoff records, a development workflow, and an evidence manifest. The initial guide from the preceding chat turn was preserved byte-for-byte. A literal `/init` invocation was not observed. S002 is preparation for Plan and leaves Plan pending.

- [Prompt](evidence/sessions/S002-init/prompt.md), [initial guide](evidence/sessions/S002-init/agents-initial.md), [session report](evidence/sessions/S002-init/session-report.md), and [metadata](evidence/sessions/S002-init/metadata.json)
- [Repository guide](AGENTS.md), [current context](.agent/CONTEXT.md), [decisions](docs/DECISIONS.md), and [development workflow](docs/DEVELOPMENT_WORKFLOW.md)
- [Manifest](evidence/manifest.json), [manifest schema](evidence/schema.json), and [model-usage log](evidence/model-usage.jsonl)

The exact prompt snapshots contain a local workspace path. Review raw evidence for publication and use a redacted public copy where needed.

## Lifecycle evidence

| Stage | Status | Evidence |
|---|---|---|
| Understand | Complete in S001, human review pending | [Session report](evidence/sessions/S001-understand/session-report.md) |
| Plan | Pending | S002 established repository conventions. The execution plan and feasibility ticket await S003. |
| Build | Pending | No application source or artifacts. |
| Test | Pending | S001 verified documentation and repository scope. Product tests remain pending. |
| Review | Pending | Independent implementation review has yet to occur. |
| Document | Pending | Discovery documents support Understand. The dedicated product documentation stage remains pending. |
| Ship | Pending | No release, hosted product demo or commit references. |
| Automate | Pending | No project CI or release workflows executed. |

## Judging evidence available now

| Rubric area | Evidence in S001 |
|---|---|
| Lifecycle coverage | Understand artifacts and verification above. |
| Codex capability fit | Workspace inspection, primary-source lookup, documentation editing and repeatable checks for evidence integrity. |
| Model and effort discipline | GPT-6.2 Sol was requested for S001 and S002, with High for discovery and Medium for initialization. Actual model and effort remain unconfirmed for both. Each used one agent. |
| Working result and engineering craft | Product results, tests, benchmarks and release evidence are pending. |
| Problem and originality | Primary survey context and source corrections, and public competitor/prior-art research. User and comparative outcome measurements are pending. |

Commit references and release information will be added when they exist and can be verified. [Competition audit and source links](docs/COMPETITION.md)
