# Repository Guidelines

## Project Structure

GuideMe is a Windows-first digital tutor that guides users through tasks one step at a time. The repository currently contains planning documents and session evidence. Application source, product tests, and assets are pending.

- [PROJECT_BRIEF.md](PROJECT_BRIEF.md) defines product goals, the proposed layout, and the development workflow.
- [docs/understanding/](docs/understanding/) contains requirements, MVP scope, risks, and the Windows feasibility plan. [Research](docs/RESEARCH.md) and the [competition audit](docs/COMPETITION.md) live under `docs/`.
- [EVIDENCE_PACK.md](EVIDENCE_PACK.md) indexes records under `evidence/sessions/`. Follow the existing `S001-understand/` naming pattern and retain the prompt, session report, and metadata.

## Build, Test, and Development Commands

There is currently no local launch, build, lint, or test command. Use `git status --short` to inspect changes and `git diff --check` to check whitespace in unstaged tracked edits. Review new files directly before staging. Once Pytest is configured for Windows code, document the setup and run `python -m pytest` from the repository root.

## Style and Naming

Use descriptive Markdown headings, repository-relative links, and the existing `UPPER_SNAKE_CASE.md` convention for project documents. Use four spaces, `snake_case` for Python functions and modules, and `PascalCase` for classes when adding Python code. Formatting tools are pending.

## Testing and Evidence

Use `test_*.py` filenames for planned Pytest tests, with unit, integration, and workflow coverage as relevant. No line-coverage target is defined. Follow the [feasibility matrix](docs/understanding/FEASIBILITY_PROPOSAL.md) for native Windows work, including DPI changes, ambiguous targets, and wrong-action recovery. Use synthetic data, redact screenshots and logs, and record actual commands, results, and limitations in the Evidence Pack.

## Commits and Pull Requests

Git history is empty. Follow the brief's proposed `type: summary` pattern, for example `docs: record initial repository audit`. Keep commits focused and reference the related ticket where available. In pull requests, summarize the change, report verification and known limitations, and attach redacted screenshots or clips for visible guidance changes.
