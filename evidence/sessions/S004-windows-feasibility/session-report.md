# S004 â€” Native Windows feasibility Â· PARTIAL

The [smoke ticket](../../../docs/tickets/TICKET-001-WINDOWS-FEASIBILITY.md) remains open for human verification. The experimental harness compiled and ran. Native UI Automation found one disabled button on a dedicated synthetic WinForms window. The visible outline HWND had the intended outer bounds, the sampled foreground owner stayed the same, and Windows hit testing returned the fixture at the center and border. These observations cover a test window. All physical Explorer and Settings gates are pending.

## Baseline and scope

Clean local master at a3825f065eb62231614ebc15ee103110d7c1324f, preceded by 482c82600067cb1c5b615460fb3e5ed661b3055c. No configured remote. The S003B plan, architecture, risk and test records and assigned ticket were present. No scope contradiction was identified. S004 supports Build and Test. Both stages are in progress. No commit or push was made.

[Sanitized request](prompt.md) Â· [Execution plan](plan.md) Â· [Metadata](metadata.json) Â· [Source and ticket hashes](sources.json)

One agent, zero subagents. The requested GPT-6.2 Astra High configuration matches the current turn record's model and effort. Agent mode was requested. The explicit collaboration mode and final token count remain unknown. Only selected metadata was retained. Local paths and identifiers require review before publication.

## Host and dependencies

Windows 11 Home Single Language, 25H2 26200.10075 x64, en-US, interactive session 1, non-elevated. Core i5-13420H, 12 logical processors, 33,174,724 KiB visible and 16,846,740 KiB free at the saved sample. Intel UHD and NVIDIA RTX 2050. Explorer 10.0.26100.10068 and SystemSettings 10.0.26100.10075. One primary 1920 Ã— 1080 display at (0,0), effective DPI 120 on both axes, scale 125%. Per-monitor v2 awareness verified. The 100% configuration is missing. The observed session is interactive. Human participation and real-app consent remain outstanding.

No packages installed. The installed Microsoft .NET Framework 4.8.1 runtime and x64 compiler provide WinForms, UI Automation, drawing and JSON support using local Windows components. No third-party runtime packages, assets or redistributables were added. Windows and framework files remain supplied by the installed system under Microsoft's terms. Python 3.11.9 standard library under the PSF license supports scoring and tests. Existing jsonschema was used only for repository checks. Packaging, redistribution clearance and final stack selection remain open.

[Environment and tools](environment.json) Â· [Display](display.json) Â· [Exact framework file versions](framework.json) Â· [Verified synthetic fixture markers](fixture.json)

## Implementation

The [experiment directory](../../../experiments/windows-feasibility/README.md) contains the compiler script, exclusive local fixture preparation, CLI, controller, native interop and outline, process job, observation adapter, route checks, automated checks, frame-label template and Python scorer/tests. The approved plan allowed a native feasibility probe. Reusing installed components avoided adding a dependency on a UI framework package for the experiment. The runtime uses the [Microsoft UIA threading guidance](https://learn.microsoft.com/en-us/windows/win32/winauto/uiauto-threading) and [layered window behavior](https://learn.microsoft.com/en-us/windows/win32/winmsg/window-features).

F8 binds the foreground window by application path, class, PID, HWND and elevation. F9, Stop or close clears the outline and terminates the worker. A dedicated MTA in a job-bound process handles one read at a time. The cold request deadline is 6 s, later reads 2 s. The controller checks foreground, window bounds, DPI and overlapping windows on a nominal 25 ms timer and expires unrefreshed outlines after 200 ms. These are implementation settings. Scheduling, blocking I/O, provider latency and display composition affect actual dismissal. A worker termination check covers an idle child. Active in-flight revocation still needs physical evaluation.

Matching uses allowlisted names, typed controls, ancestor constraints, selected navigation state, address markers and unique synthetic document markers. Each offered target requires fresh identity and bounds, enabled/visible state, a provider clickable point, containment and window hit checks. Geometry stays in physical desktop pixels. Ordered routes require a prior offer, a verified wrong state on recovery paths and two consecutive terminal observations. Unknown or intermediate loading states can cause conservative stops. Other hosts, localized names, virtualized items, a different Back ID or missing selection patterns can cause abstentions. No input injection, capture, field-value collection, optical recognition or cloud services are in the harness.

## Results and limitations

| Evidence | Actual result |
|---|---|
| [Final harness checks](verified-checks.jsonl) | 18/18 native checks on test fixtures, controller lifecycle and real Windows primitives. 22/22 synthetic checks including state, timeout and recovery. 1/1 JSON protocol check. |
| [Geometry tests](measurement-tests.txt) | 7/7 synthetic tests, including crop origins, IoU and per-edge boundaries, invalid rectangles and absent labels. |
| Positive targets | 0 of 8 physically attempted. Documents, practice folder, Accessibility and Text size each have two pending resets. Installed-build semantic controls remain unconfirmed. Identity and placement accuracy are unmeasured. |
| Workflows | 0 of 4 physically attempted. Both direct paths and both known recoveries await real learner actions and independent outcomes. |
| Negatives | All 14 real-app variants await review. Automated checks exercise wrong identity, hidden and disabled fixture controls, withheld consent, cancellation, delayed response, invalid scope, ambiguous/missing candidates, wrong state and stale or rejected observations. Injected reason codes exercise rejection logic only. |
| Overlay and input | One native fixture outline was shown and cleared in the final suite. Window visibility, outer geometry, foreground sample and two WindowFromPoint queries passed. No human clicks, keyboard delivery, independent painted pixels, move/resize timings or active consent-revocation result were measured. |
| Performance | Final single cold fixture UIA lookup 2,075 ms including initialization, child process 2,358 ms including startup. The cold lookup exceeds the proposed 500 ms discovery target numerically. No real-app discovery, paint, verification, dismissal percentiles or timeouts can be estimated from this sample. |
| Safety | Wrong-target highlights, false advances, focus theft, interceptions and observation after stop in the two real apps remain unmeasured. The zero-event gates are open. |

The [trial register](trials.json) fixes intended denominators and preserves empty physical attempt lists. This session obtained no independent frame labels, capture approval, real-window F8 consent or reviewer sign-off. The harness requires the human to select the app, act and supply ground truth.

## Failure history

The first [hidden-parent check](checks-initial.jsonl) failed. A [diagnostic rerun](checks-diagnosis.jsonl) measured zero matching direct children. Showing the dedicated test form without activation exposed [one matching disabled button](checks-visible.jsonl). The hidden-root rejection test remains. Later checks exercised [worker disposal](checks-retest.jsonl), [delayed replies](checks-final.jsonl), [review changes](checks-reviewed.jsonl), [invalid scope and timing](checks.jsonl) and [native outline hit testing](checks-outline.jsonl). Slow cold UIA initialization motivated a separate startup deadline. The final suite above supersedes intermediate passing counts. Earlier runs remain separate. An early automated unopened-panel test wrote a ready/disposed pair under the local attempts directory. Subsequent self-tests use test-attempts. That pair contains no consent or physical trial.

## Commands and handoff

The working directory was the repository root. Inspection used Get-Content and rg for the supplied instructions, plans, evidence and ticket, git status --short --branch, git log -5 --oneline --decorate, git rev-parse HEAD and git remote. Host probes used Get-CimInstance for Win32_OperatingSystem, Win32_Processor and Win32_VideoController, Get-ItemProperty for CurrentVersion and the .NET v4 Full registry entry, Get-AppxPackage windows.immersivecontrolpanel, Get-UICulture, Get-Command, Get-ExecutionPolicy -List, py -0p, py -3.10 --version and py -3.11 --version. PowerShell and inline Python wrote the files, checked the fixture markers, extracted selected turn fields and verified evidence. The original attachment was copied directly.

```powershell
.\experiments\windows-feasibility\build.ps1
.\experiments\windows-feasibility\prepare.ps1
.\out\s004\GuideMeSmoke.exe inventory
.\out\s004\GuideMeSmoke.exe test
py -3.11 -m unittest discover -s experiments/windows-feasibility -p test_measure.py -v
git diff --check
git diff --cached --check
git status --short --branch --untracked-files=all
```

Preparation ran once and both local markers were verified. The [operator guide](../../../experiments/windows-feasibility/README.md) includes a guard for repeat launches, exact preflight and scoring commands, action sequences, evidence fields and stop procedure. Start with Explorer at This PC and run `.\out\s004\GuideMeSmoke.exe run check-P01`. Retain every mismatch and failed attempt. Require independent reviewer labels and separately consented paired frames before scoring alignment. Stop at S004 for human review. Consider ticket 002 only after the smoke gate passes and separate authorization is received.

Repository updates include AGENTS.md, current context, decisions, ticket status, Evidence Pack, manifest, model usage, this session directory and the isolated experiment. Local binaries and attempt logs are under ignored out/s004. The two generated fixture directories remain in local Documents for the operator.

## Evidence review

Both Git whitespace checks exited 0. HEAD still matched the starting commit. The final status review showed seven modified repository records plus the experiment and S004 evidence files, all unstaged. Inline Python validated the manifest using Draft202012Validator, reconciled the five session IDs with the usage log, checked the exact attachment digest, parsed session JSON and JSONL, resolved 97 local links across the reviewed files and checked whitespace in new text. The source index contains 14 SHA-256 digests including the updated ticket. The immutable baseline ticket is available from the starting commit. No GuideMeSmoke process was found after the checks.
