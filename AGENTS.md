# Repository Guidelines

## Purpose and priorities

GuideMe helps older adults and people with limited digital literacy or English proficiency learn digital tasks by performing each guided action themselves. Develop Windows first. The proposed File Explorer and Settings trials qualify targeting and verification for two controlled tasks. The broader product retains Gemini contextual guidance, natural voice interaction, English/Hindi/Marathi support, and personalized learning. Android depends on Windows reliability and time.

## Start here

1. Read this file, then [current context](.agent/CONTEXT.md), [decisions](docs/DECISIONS.md), and the assigned ticket. Inspect the workspace and Git state before editing.
2. Use the [project brief](PROJECT_BRIEF.md) for product intent, [S001 discovery](docs/understanding/) for requirements, risks and proposals, and the [research record](docs/RESEARCH.md) and [competition audit](docs/COMPETITION.md) for sourced claims. Current approved decisions govern scope. Preserve the brief and historical records, and log corrections in new records.
3. Use the [approved plan](.agent/plans/S003-MASTER-PLAN.md), [workflow](docs/DEVELOPMENT_WORKFLOW.md) and [ticket template](docs/tickets/TEMPLATE.md). Use a fresh Codex chat for significant tickets and one active agent by default. Parallel subagents require explicit human approval.

## Engineering boundaries

- Preserve offline Verified Skill Mode and Adaptive AI Mode. Adaptive guidance may synthesize a bounded step for a supported request with no bundled lesson. Independently verify target and outcome in both modes. [Architecture](docs/ARCHITECTURE.md)
- Require dynamic recognition and TTS in English, Hindi and Marathi with text alternatives and separate consent for any cloud audio. Complete the accessible UI/UX design ticket before final UI. [Roadmap](docs/ROADMAP.md)

- Keep guidance, platform observation, overlays, state verification, and runtime-provider integration separate. Start by evaluating read-only Windows UI Automation in a consented window. Python, Qt bindings, and Pytest are candidates. Choose tools after feasibility, compatibility, and licensing review.
- Use deterministic checks to resolve a unique, current and actionable target and confirm the resulting state. Keep overlays click-through, refresh or hide stale highlights, and pause or offer verified recovery for ambiguity. Validate AI output against a typed schema and the current allowed intent, target identifiers, and state. Treat model and screen text as untrusted data. Model coordinates or confidence alone cannot authorize a highlight or step advance.
- Offer one plain-language instruction at a time, equivalent text and speech, repeat and adjustable pace, keyboard navigation, visible focus, high contrast, large targets, screen-reader labels, and reduced motion. Check the three target languages with fluent reviewers and qualify Windows interface locales independently.
- Scope observation to explicit consent with visible status and pause/stop. Minimize data, prefer local processing for verified lessons, and require explicit consent for capture, microphone use, or cloud transfer. Keep credentials in an OS-backed store when implemented. Keep personal data, raw captures, audio, and secrets out of logs, commits, and public evidence. Use synthetic fixtures and user-reviewable, deletable learning data.
- Preserve existing behavior and favor small changes with clear interfaces. For Python use four spaces, `snake_case` functions/modules, `PascalCase` classes, and `test_*.py` test files. Use repository-relative links in docs. Justify dependencies, verify supported versions and direct/transitive licenses and asset rights, and retain required notices. Reuse of JARVIS, SARA or ASTER source requires established competition eligibility and explicit human approval.

## Verification and Git

For the isolated S004 experiment run `.\experiments\windows-feasibility\build.ps1` followed by `.\out\s004\GuideMeSmoke.exe test` and `py -3.11 -m unittest discover -s experiments/windows-feasibility -p test_measure.py -v`. See the [operator guide](experiments/windows-feasibility/README.md) for consent and manual trials. Use `git status --short --branch`, `git diff --check`, and `git diff --cached --check` as applicable, and inspect untracked files directly. Exercise relevant unit, integration, accessibility, privacy, failure, and user workflow checks as features arrive. Use the [feasibility proposal](docs/understanding/FEASIBILITY_PROPOSAL.md) for native scenarios, and record actual results, denominators, supported environments, and missed cases. Its thresholds are provisional.

Run these product foundation commands from the repository root in PowerShell:

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-build.txt
.\.venv\Scripts\python.exe -m guideme --smoke
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
.\.venv\Scripts\python.exe -m PyInstaller --noconfirm packaging/GuideMe.spec
```

Omit `--smoke` to keep the app open. The build produces a local one-folder artifact in `dist/GuideMe`. A product lint command remains pending.

Use focused `type: summary` commits, such as `docs: record repository conventions`, and link tickets where available. Obtain approval before committing or pushing. PRs summarize scope, verification and limitations, with redacted visuals for visible changes.

## Session completion

Confirm the ticket objective and scope, plan when technically necessary, and implement only approved work. Select an available model and the lowest justified effort per the [workflow](docs/DEVELOPMENT_WORKFLOW.md). Record requested and observed settings separately with rationale. Keep Codex settings distinct from product runtime providers.

A ticket is ready for review when its acceptance criteria have been checked, its final changes reviewed, and failures or unverified cases reported. Record actual commands and evidence in the [Evidence Pack](EVIDENCE_PACK.md), manifest and session records. Update [current context](.agent/CONTEXT.md) with results, open decisions and the proposed next ticket. Stop for human review at the end of the assigned ticket.
