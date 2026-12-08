# S010 — Ticket 011 known wrong-branch recovery

**PASS for controlled acceptance. Independent supervisor review passed.** The supervisor independently reran 70 product tests including eight owned Win32 fixture tests, seven measurement tests, source smoke and Git whitespace checks, verified both evidence hashes, and scanned the changed files for local paths and credential signatures. This is not a separate human sign-off or physical qualification. Work started from clean `feature/local-development-batch` at `6d92bfb5d96ba029a1637ef6cd7e0e4d348e455d`. [Authorized scope](prompt.md) · [Roadmap](../../../docs/ROADMAP.md)

## Acceptance

| Criterion | Observed result |
|---|---|
| Explorer sibling recovery | Controlled UI Automation doubles supplied the fixed synthetic sibling address, a uniquely selected local Documents node, a marker in ItemsView and a visible, enabled This PC item in the same tree branch. Both address representations passed. Missing, cloud, disabled and duplicate evidence prevented recovery. The reducer emitted one instruction to select This PC and required a fresh This PC read and target acquisition before accepting a later Documents result. |
| Known Settings page recovery | An owned Win32 Settings-like window supplied real UI Automation evidence through the QProcess worker, its lease and Session. With System selected, a Display control and a visible, enabled Accessibility item in the same navigation list established the wrong branch. The reducer offered to select Accessibility. After the fixture returned to Accessibility, one read verified the return and a separate read supported target reacquisition. A later read with the Text size heading and slider completed the step. The test supplied target readiness. |
| Scope, freshness and abstention | Each native state read used a new one-read grant. The recovery reducer matched the generation, attempt, step, window token, revision and observation time. Regressions passed for unknown states, expired and replayed evidence, a changed window, and checks with no sample. The existing native and Session regressions exercised duplicate controls, password controls, revocation, timeout, and scope loss. |
| Finite learner-directed recovery | The first offer and one explicit retry consume the two-attempt budget for the step. Passive observations consume no attempts. After the second offer, a learner-requested retry on the same branch pauses. Pause/resume and a verified return do not restore the budget. Cancel takes precedence over offers, retries and verification. An endpoint seen during recovery also pauses. |

The local run owner supplies a fresh sample as `PostconditionObserved` or, for a learner-requested repeat of recovery, as `RecoveryRetry`. If a current read ends without a sample, the owner supplies `ObservationUnavailable`. The reducer exposes fixed instruction text while the evidence and attempt are current. It publishes no recovery coordinates or automatic actions. The worker transports only a state code for these reads. [Reducer](../../../guideme/skill_state.py) · [Native classifier](../../../guideme/windows_state.py)

## Verification

Commands ran from the repository root on Windows build 26200 AMD64, Python 3.11.9 and PySide6 Essentials 6.10.2. The transcript records the exact commands with `QT_QPA_PLATFORM=offscreen` and `GUIDEME_NATIVE_FIXTURES=1`. [Test transcript](tests.txt)

- Focused recovery passed 7/7. The owned Win32 suite passed 8/8. The full product suite passed 70/70 with zero skips.
- The feasibility measurement suite passed 7/7. Source smoke exited 0.
- PowerShell `Test-Json` validated the evidence manifest and checked-in skill fixture against their schemas. The evidence check reconciled 19 sessions and model records, verified 12 artifact hashes and resolved 217 relative links. It checked whitespace on 15 changed files and scanned all four S010 evidence files for local paths, credential patterns and privacy canaries.
- `git status --short --branch` verified the local review state. `git diff --check` and `git diff --cached --check` passed.

## Corrections and limits

Two targeted correction cycles were used. The first native run passed 7/8. Enlarging the fixture navigation list made Accessibility visible with System selected. The first full suite passed 69/70. The recovery guard now distinguishes typed wrong-branch evidence from a malformed state reply, preserving the existing behavior for malformed replies during ordinary verification. Failed reacquisition after a verified return now pauses.

The native fixture changed its own controls directly and used a five-second observation timeout. The real Windows Settings and Explorer applications, physical learner actions and compact Settings were outside the controlled run. Explorer used fixed fixture labels rather than the S004 seeded directory convention. The reducer and worker are available to a local run owner. Production lesson packaging and presentation remain follow-on work. Ticket 012 is a proposed dependency once its prerequisites are met and the supervisor assigns it. S004 remains PARTIAL and Tickets 002 and 021 remain open release gates. [Qualification ticket](../../../docs/tickets/TICKET-002-NATIVE-QUALIFICATION.md)

GPT-6.2 Sol Medium was requested for the bounded state rules and retry budget. Codex desktop chat metadata reported `gpt-6.2-sol` and `medium`. Observed mode was unavailable. One agent worked with zero subagents and no graphical Computer Use. [Metadata](metadata.json)
