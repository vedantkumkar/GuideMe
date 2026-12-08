# S009 — Ticket 010 independent postcondition verification

**PASS for controlled acceptance. Independent supervisor review passed.** Work started from clean `feature/local-development-batch` at `7be9755130a6f29228c53a7da0b0cdd60f4eefb9`. [Authorized scope](prompt.md) · [Roadmap](../../../docs/ROADMAP.md)

## Acceptance

| Criterion | Observed result |
|---|---|
| Independent before and after evidence | An owned Win32 Settings-like fixture ran through the QProcess child, its revocable lease, UI Automation, Session and the reducer. `Accessibility → Accessibility` left the step waiting and recorded the newer revision. After the fixture changed its own controls, `Accessibility → Text size` completed the step. The test supplied controlled target readiness. |
| A marker alone is insufficient | In the same kind of Win32 fixture, the Text size heading without a slider produced an unavailable result. A duplicate heading produced ambiguity. Explorer's classification was tested with controlled semantic doubles for This PC, local Documents, an unselected or cloud Documents node, cloud breadcrumbs, and duplicate selected nodes. |
| Scope, time, and cancellation | Regressions covered the wrong window token, expired reads, a read begun before the attempt was armed, an expired attempt, replay, an already satisfied endpoint, a verdict-only claim, and cancellation. A known different state paused the reducer. A revoked kernel lease prevented a native state read. Session cases suppressed delivery on ambiguity, timeout, scope loss and Stop during result presentation. |
| Minimized read-only evidence | The state reply is a two-byte tag and allowlisted state code. The parent adds an in-memory window token, revision and timestamps. The decoder rejects discovery replies, codes for other surfaces, unknown codes and extra bytes. Native classification compares fixed roles, names, selection flags and ancestry and repeats the UIA read. The Text size classifier checks for the presence of a slider and heading under the selected Accessibility context. |

`Session.observe_state` consumes one fresh grant per read. Successful state reads keep tracking the selected window's continuity so the next explicitly granted read can be paired with the baseline. Pause, Stop and failed checks discard that selection. The owner supplies checked target readiness and a finite attempt deadline, then dispatches a fresh `PostconditionObserved` event. The reducer requires a matching generation, attempt and step. It rejects a supplied verdict for a native step. [Observation adapter](../../../guideme/windows_state.py) · [Reducer](../../../guideme/skill_state.py)

## Verification

Commands ran from the repository root under Windows build 26200 AMD64, Python 3.11.9 and PySide6 Essentials 6.10.2. Product tests used `QT_QPA_PLATFORM=offscreen` and `GUIDEME_NATIVE_FIXTURES=1`.

- `.\.venv\Scripts\python.exe -m unittest discover -s tests -p 'test_windows_native.py' -v` passed 8/8 after correction.
- `.\.venv\Scripts\python.exe -m unittest discover -s tests -v` passed 63/63 with zero skips, including eight owned Win32 fixture methods. [Test transcript](tests.txt)
- `.\.venv\Scripts\python.exe -m guideme --smoke` exited 0 offscreen. `Test-Json -Path tests/fixtures/skill-1.0.json -SchemaFile docs/skill-definition.schema.json` returned true.
- `.\.venv\Scripts\python.exe -m PyInstaller --noconfirm --distpath out/s009/dist --workpath out/s009/build packaging/GuideMe.spec` built a local one-folder package. PowerShell's `Start-Process` returned a Windows file association error. A direct subprocess launch of the same binary returned exit 0 for `--smoke` and for `--native-worker` with empty input. The local artifact hash is recorded in the metadata.
- `.\.venv\Scripts\python.exe -m unittest discover -s experiments/windows-feasibility -p test_measure.py -v` passed 7/7.
- `git diff --check` and `git diff --cached --check` passed. Evidence validation checked the manifest schema, 18 session and model records, 10 indexed artifact hashes and 99 relative links. It checked whitespace on 24 changed files and scanned the four S009 evidence files for local paths, credential signatures and synthetic privacy canaries.

## Correction and limits

One targeted correction cycle was used. The first owned-fixture run passed 7/8. Python 3.11's Windows `monotonic()` reported a 15.625 ms resolution, so the fixture could request the no-op sample in the same tick in which the attempt was armed. The session and child now share the higher-resolution `perf_counter()` clock. A parent/child probe confirmed ordering across processes, and the fixture then passed with strict post-baseline ordering.

The fixture used a five-second request timeout and direct changes to its own Win32 controls. Actual Explorer and Settings windows, compact Settings navigation, live target validation, and physical placement or user actions remain unverified. The current state rules cover the selected navigation layout in Settings and narrowly scoped Explorer address and local navigation signals. The production catalog remains empty. S004 remains PARTIAL. Tickets 002 and 021 retain the release qualification gates. The supervisor independently reran 63 product tests including eight owned Win32 fixtures, seven measurement tests, offscreen source and exact packaged smoke (exit 0), and Git whitespace checks. The supervisor verified both evidence hashes and checked changed files for path and credential signatures. This verification does not constitute separate human sign-off or physical qualification. Ticket 011 is outside this completed batch and awaits a separate assignment. [Qualification ticket](../../../docs/tickets/TICKET-002-NATIVE-QUALIFICATION.md)

Requested GPT-6.2 Sol High for native observation, window continuity and deterministic advancement. Codex desktop chat metadata reported `gpt-6.2-sol` with `high` reasoning effort. Mode was unavailable. One agent worked with zero subagents and no graphical Computer Use. [Metadata](metadata.json)
