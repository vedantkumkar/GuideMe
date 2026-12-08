# S008 — Ticket 009 declarative skill loader and state machine

**PASS for the controlled ticket checks. Independent supervisor review passed.** The checkout matched the authorized clean `feature/local-development-batch` baseline at `1632fed92507ce0a5a4035a7a821c3288513c457`. [Authorized scope](prompt.md) · [Roadmap](../../../docs/ROADMAP.md)

## Implementation and acceptance

| Criterion | Evidence |
|---|---|
| Reviewed, compatible definitions | The loader resolves an exact registered skill ID and version, rejects bundle data over 16 KiB, and checks a source-pinned SHA-256 before parsing. It then validates the closed schema and exact platform, build, and locale. Tests exercised the pinned fixture and rejected missing resources, changed bytes, unknown versions, incompatible environments, paths used as IDs, and duplicate catalog entries. |
| Finite, declarative graph | Version 1.0 supports one success edge per step, up to 32 steps. Every step must be reachable, consecutive predicates must agree, and the final edge must prove the terminal predicate. Tests rejected duplicate keys and step IDs, unknown semantics and extra fields, excessive size and nesting, a missing entry and edge, a disconnected node, self and multi-step cycles, and inconsistent predicates. |
| Deterministic advancement | The golden run progressed through two freshly acquired steps. An unchanged verdict kept the first step active. Completion required a fresh verification result bound to the current generation, attempt, step, before revision, and expected predicate. Tests exercised malformed verdicts, out-of-order and replayed replies, and refusal to advance without a checked target and precondition. |
| Cancellation and reacquisition | Cancel wins over a reply in the same dispatch and yields the same cancelled state in either delivery order. Pause, Repeat and an unexpected outcome discard the pending acquisition. Resume requires a fresh reply and rejects replies from the previous attempt. |

The reducer is pure and uses controlled typed verifier replies. The eventual session owner must serialize results and pending cancellation before publishing effects. `activate` describes the learner action. The loader and reducer never send keyboard or pointer input or grant observation consent. The current production catalog is empty, with the controlled fixture held under tests. The schema and runtime validator use existing tooling and the Python standard library. [Schema](../../../docs/skill-definition.schema.json) · [Synthetic fixture](../../../tests/fixtures/skill-1.0.json)

## Reproduction and results

Commands ran from the repository root on Windows build 26200 AMD64, Python 3.11.9, and PySide6 Essentials 6.10.2. The product regression used `QT_QPA_PLATFORM=offscreen` and `GUIDEME_NATIVE_FIXTURES=1`.

- `.\.venv\Scripts\python.exe -m unittest discover -s tests -p 'test_skill*.py' -v` passed 12/12.
- `.\.venv\Scripts\python.exe -m unittest discover -s tests -v` passed 53/53 with zero skips, including six owned Win32 fixtures.
- `.\.venv\Scripts\python.exe -m guideme --smoke` exited 0 with `QT_QPA_PLATFORM=offscreen`.
- `Test-Json -Path tests/fixtures/skill-1.0.json -SchemaFile docs/skill-definition.schema.json` returned `True`. The `py -3.11` launcher found no interpreter during an optional validator lookup. The existing environment supplied Python and PowerShell supplied the validator.
- `git status --short --branch`, `git diff --check`, and `git diff --cached --check` were run. The diff and untracked-file whitespace checks passed. Evidence validation checked the manifest against its schema, verified artifact hashes and links, and reconciled session and model records. [Test transcript](tests.txt) · [Metadata](metadata.json)

## Limits and handoff

The tests establish controlled loader and transition behavior. Live Explorer and Settings workflows, native postconditions, known wrong-branch recovery, and production lesson packaging remain later work. Ticket 010 follows under the authorized local-only batch. S004 remains PARTIAL and Tickets 002 and 021 remain release gates. The implementation task did not commit or package the app. The supervisor independently reran all 53 tests including six owned Win32 fixtures, source smoke and Git whitespace checks, verified the artifact hashes and scanned changed files for local paths and credential signatures. No physical release qualification or separate human sign-off is claimed.

The requested configuration was GPT-6.2 Sol Medium for bounded state and schema logic. Codex desktop chat metadata reported `gpt-6.2-sol` with `medium` reasoning effort. One agent worked with zero subagents and no graphical Computer Use. The observed mode was unavailable. [Metadata](metadata.json)
