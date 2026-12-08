# S006 — Ticket 005 consent and privacy controls

**PASS for the implemented foundation. Independent supervisor review passed and the operator approved S006.** Work started from clean master `dbb14b41bddb2025578b1189b709401e8f75a503`. The approved criteria appear in the [roadmap](../../../docs/ROADMAP.md) and the design boundaries in the [architecture](../../../docs/ARCHITECTURE.md) and [threat model](../../../docs/THREAT_MODEL.md).

## Implementation

- The trusted UI consent entry point issues one in-memory, single-check grant for the current supported window. Both guidance modes require that exact grant for the current session generation. Policy rejects unknown, sensitive and switched windows. It denies pixel capture, microphone use, network disclosure, guidance effects and learning persistence at this boundary. Those effects have no implementation in this ticket.
- The session rechecks authorization before launch, on watchdog ticks and before accepting a reply. Pause, Stop, close, timeout, context loss, completion and recognized failures clear the grant and invalidate the generation. Pause retains the mode. Stop clears it. The existing nonblocking worker can be cancelled and blocks restart while it drains.
- The Qt shell shows observation state with Pause and Stop controls. The unbound production shell starts with observation off. Classifier and worker failures produce safe status and bounded in-memory diagnostic reason codes. The application emits no persistent diagnostic log or telemetry.

## Denial and revocation matrix

| Scenario | Observed result |
|---|---|
| Missing consent, unbound selector, unknown/protected classification or different window at grant | Denied before worker launch |
| Fabricated, copied, superseded, cross-session or stale grant | Denied before worker launch |
| Five other typed operations and an unknown operation | Denied with an observation grant present |
| Switch before launch and during presentation | Grant revoked and zero launches |
| Switch, missing context or sensitive context before reply | Paused, cancelled and ignored the reply |
| Watchdog sees a switch while a real test child is blocked | Paused, child drained, zero replies |
| Pause with a pending grant or hung child | Grant invalidated, UI paused and child drained when active |
| Stop button, Escape, Stop while already stopped with a pending grant, or close during process start | Grant invalidated and active child drained where present |
| Deadline, duplicate reply, stale reply and draining worker | Deadline and current generation won. New work was denied while draining. |
| Classifier and worker exceptions, child spawn failure and nonzero exit | Safe failure or denial using allowlisted codes and static status text |

## Canary log review

Injected synthetic data through request fields, classifier and worker exceptions, and child stdout and stderr. The unit test checked exact reason-code snapshots, excluded opaque identifiers, and verified that the buffer retains at most 64 entries. The Qt test checked visible status on a nonzero child exit. A literal scan of the saved regression transcript found zero matches for both synthetic markers. The child fixture used its stdout and stderr as test inputs.

## Regression and source smoke

- `.\.venv\Scripts\python.exe -m unittest discover -s tests -v` passed 13/13 on the baseline. First implementation run passed 25/26. The real child failed to signal readiness before the one-second watchdog fired. One targeted correction gave the test an injected monotonic clock and advanced it after the child signaled readiness. The final run passed 26/26 with zero failures or skips. [Final transcript](tests.txt)
- With `QT_QPA_PLATFORM=offscreen`, both `.\.venv\Scripts\python.exe -m guideme --smoke` and `.\.venv\Scripts\python.exe -m guideme --native-worker` exited 0. Qt tests used the real shell and QProcess with injected synthetic contexts. Windows build 26200, Python 3.11.9, PySide6 Essentials 6.10.2.
- `.\.venv\Scripts\python.exe -m PyInstaller --noconfirm --distpath out/s006/dist --workpath out/s006/build packaging/GuideMe.spec` exited 0 and produced the local one-folder bundle. The runtime smoke used the source entry point. The executable hash is in [metadata](metadata.json).

## Git and evidence checks

- `git diff --check`, `git diff --cached --check` and `git diff --no-index --check -- /dev/null <file>` for new files reported no whitespace errors.
- Inline standard-library checks verified the manifest schema constraints, linked files for 15 sessions, lifecycle references, S006 model record, artifact hashes, test transcript, canaries and local report links.

## Supervisor verification

The supervisor independently reported 26 passing tests, successful source smoke and `git diff --check`, and verification of both evidence artifact hashes. The supervisor ran `out/s006/dist/GuideMe/GuideMe.exe --smoke` with `QT_QPA_PLATFORM=offscreen`. It exited 0.

The second and final targeted correction updated the configuration record and added these supervisor results to the evidence.

## Limits and handoff

- Native window selection and classification, reading a real protected surface, and native focus changes were outside this run. A production adapter must report loss of scope continuity even if a window regains focus between watchdog ticks, and enforce scope at native acquisition. The placeholder child consumes no window data. Zero live target windows, capture sessions, microphone sessions or provider calls were exercised.
- The owner approved GPT-6.2 Sol with Medium reasoning when selecting “Start Ticket 005.” The supervisor supplied those settings at chat creation, and Codex desktop chat metadata showed the same configuration. The roadmap recommends GPT-6.2 Astra with High reasoning for Ticket 005. One agent worked locally with no subagents or graphical Computer Use.
- S004 stays partial. Ticket 005 passed independent supervisor review and was approved by the operator. Ticket 006 is proposed after its Ticket 034 prerequisite, and Ticket 007 owns the production window adapter.
