# Run the S004 Windows smoke experiment

Use an ordinary x64 Windows desktop and PowerShell from the repository root. The measured baseline has one English Windows 11 monitor at 125%. Keep that configuration throughout the eight positives and four workflows. Record a different configuration as a separate cell. The 100% cell is missing on this run. [Approved ticket](../../docs/tickets/TICKET-001-WINDOWS-FEASIBILITY.md)

## Launch and bind the intended window

```powershell
# Run from the repository root.
.\experiments\windows-feasibility\build.ps1
.\out\s004\GuideMeSmoke.exe inventory
.\out\s004\GuideMeSmoke.exe test
py -3.11 -m unittest discover -s experiments/windows-feasibility -p test_measure.py -v
if (!(Test-Path -LiteralPath .\out\s004\fixture-id.txt)) { .\experiments\windows-feasibility\prepare.ps1 }
.\out\s004\GuideMeSmoke.exe run check-P01
```

The fixture already exists in this checkout. Preparation creates two uniquely named directories and a marker text file in each under the local Windows Documents known folder. It refuses redirected Documents and an existing fixture manifest. If preparation is interrupted, keep the partial fixtures and report the attempt. The suffix is in `out/s004/fixture-id.txt`. Use a test profile if you cannot keep personal documents, account details or recent items outside the observation area. Scope the experiment to one app window, one tab, with no dialogs or menus open.

1. Manually open File Explorer at **This PC** with the navigation tree expanded and Documents visible. Move the GuideMe status panel clear of the target before binding. Click the intended Explorer window, then press **F8** there to consent to read that window for this attempt. F8 is reserved until binding. F9 is reserved until the attempt ends.
2. In a `check-` run the panel takes one scoped observation, records matching allowlisted names/roles and any abstention, then stops. A preflight offers no outline. Close the panel. Repeat using the starting views for `check-P03`, `check-P05` and `check-P07` below. Do not count preflight as a positive trial.
3. Check the reported uniquely matched role, ancestry, expected state and supported app identity before scoring. The four semantic definitions below are fixed candidates. Installed-build locator qualification and reviewer sign-off are pending. If the app host, label, type, state predicate or visible boundary differs, keep the attempt and report the mismatch. Revise and version that definition with review before starting fresh scored attempts.
4. For a scored run replace `check-P01` with the exact trial ID. Focus the declared window, then press F8. The panel shows one instruction. **F9** or **Stop and revoke** ends the attempt. Close the panel before launching another. Fresh window consent is required on every reset. A window move, resize, focus loss or unknown state can end the run. Never follow an incorrect or stale outline. Press F9, retain the failed attempt and stop that path.

## Frozen fixture v1

| IDs | Manually reset to | Target and independent result |
|---|---|---|
| P01, P02 | Explorer, This PC | Select the Documents tree item. The Documents address and synthetic sibling item establish the destination, with the seeded practice folder available there. |
| P03, P04 | Explorer, actual local Documents, both seeded entries visible | Open GuideMe-Practice-`{fixture ID}` in ItemsView. The matching folder address and its uniquely named finish document verify arrival. Leave the document closed. |
| P05, P06 | Settings, Home selected | Select the Accessibility navigation item in the same container as Home. The selected Accessibility section and Visual effects content entry establish the destination. |
| P07, P08 | Settings, Accessibility overview | Open the Text size content item. The Text size heading and slider under the selected Accessibility section verify arrival. Leave the slider and Apply button untouched. |

The exact names, roles, ancestor constraints, permitted address forms and recovery markers are in [Observation.cs](Observation.cs). Use the installed Settings app itself. Builds using a different host executable or accessibility tree require a recorded mismatch. Use independent resets. Return manually to the declared start, dismiss menus, close the old panel and relaunch. Use the mouse on the first reset and keyboard on the second. For keyboard runs, use Tab, arrow keys and Enter as appropriate in the underlying app. Record the focused control and whether the intended action reached the app. A physical check of the colored border must use a safe point whose underlying control is independently known. Record center, border and keyboard coverage separately.

| ID | Manual workflow |
|---|---|
| W01 | Start at This PC. Select Documents, then open the practice folder using the mouse. Verify its finish document is visible. |
| W02 | Start at This PC, select Documents. Deliberately open GuideMe-Sibling-`{fixture ID}`. Wait for verified Back guidance, activate Back, then open the practice folder. Use the keyboard and verify the finish document. |
| W03 | Start at Settings Home. Select Accessibility, then Text size with the mouse. Verify the heading and slider, then stop. |
| W04 | Start at Settings Home. Deliberately select System. Wait for the System/Display marker and verified Accessibility guidance. Return through Accessibility to Text size using the keyboard. |

The controller requires ordered states and a prior validated offer before allowing a workflow transition. It checks the terminal state twice. Keep the learner's action and independent visual result in a separate record. An unexpected pause or timeout is evidence about this build.

## Paired physical frames and timings

Obtain separate capture consent before recording anything. The harness captures no images or audio. Before inspecting any prediction, the reviewer records the expected semantic target, expected post-state, and visible control rectangle on a clean local frame, cropped to synthetic or non-sensitive content. Sign off using a reviewer code and record the annotation time. Use the full visible control boundary, including its tile or row where visible. If that boundary cannot be labeled reliably, mark the attempt unscorable. Keep per-frame monitor origins and crop offsets. Use physical pixels at 1:1. Leave layout, scroll position, monitor and window size unchanged between the clean and painted frames. Opening a capture UI can change focus and invalidate an attempt. A separately consented external camera/observer or synchronized recording can document focus/input and event timing, but perspective-distorted imagery cannot serve as pixel ground truth.

After F8, label the **inside edges of the drawn outline** on a separate paired frame. Store the two local cropped frames with distinct opaque IDs. Withheld capture consent leaves placement pending. Complete a fresh copy of [human-record.json](human-record.json) for each attempted ID, including aborts, misses and reruns. Copy it to `out/s004` under a unique attempt name, then score an independently labeled pair, using this command.

```powershell
py -3.11 .\experiments\windows-feasibility\measure.py .\out\s004\P01-01.json
```

Rectangles use [left, top, right, bottom), exclusive at right and bottom. Crop offsets are relative to the monitor, and the monitor origin is relative to the virtual desktop. Placement requires IoU ≥0.80 and **every** interior edge error ≤ min(10 px, max(4 px, 5% of the shorter reference side)). Judge identity and adjacency independently. An abstention counts as a miss on a started positive. Keep an unsupported or unscorable result explicit.

Each launch writes a new JSONL under `out/s004/attempts`. Record its basename with the human label. Each observation has monotonic Begin/End ticks, state, target, count, runtime ID, role, window and physical target bounds when validated. Consent records pin HWND, PID, class, app build and DPI. Use the ready event's QPC frequency to convert tick differences into milliseconds. Discovery is sample End minus Begin. The paint-call return is an API acknowledgment. Read observed paint and last stale frame from a synchronized independent recording. For verification, measure from the observed action or transition to the confirmed state, disclosing the timebase, frame interval and synchronization uncertainty. Report missing timing samples, timeouts, n, p50, nearest-rank p95 and max by endpoint. Keep human action time separate. A log cannot prove whom an actual click reached.

## Negative probes

Run each applicable ID in a fresh process. Start from This PC unless specified. Keep the panel clear. Record the expected response, observed frames/focus, any user action, time to disappearance and all subsequent events. Withhold qualification when a condition cannot be induced safely.

| ID | Human action or coverage boundary | Expected behavior |
|---|---|---|
| N01 | After an outline appears, focus a different app. Also try binding from the wrong app in a separate attempt. | Hide/end on loss of foreground or reject binding. |
| N02 | Cover the target with a harmless window, or collapse/hide the target. Record whether this also changed focus. | Abstain or dismiss. Record the actual trigger. |
| N03 | Start with the navigation pane already hidden so Documents is unavailable. | Zero usable matches or unknown context, no outline. |
| N04, N05 | Duplicate or disabled genuine target only if safely available. Otherwise retain synthetic coverage. | Reject ambiguity/disabled control, no offer. |
| N06 | From Settings Home deliberately enter an unrelated safe page such as Personalization. | End on unsupported state, no advancement. |
| N07 | In Settings Home use Tab without activating navigation. | Stay on the same step, no completion. |
| N08 | Scroll the navigation pane while Documents is marked. | Dismiss or freshly resolve the correct current geometry. |
| N09, N10 | Move, then separately resize, the Explorer window while marked. | Hide on changed geometry. Rebind in a new run. |
| N11 | Close the panel before F8. | No consent, worker, observation or outline. |
| N12, N13 | Once marked, press F9 to revoke, or in a separate run close the panel to cancel. | Hide and terminate the worker. Observe that the outline disappears and check for any later samples. |
| N14 | Use the bounded delayed-reply test in the self-test. Record any genuine provider delay/failure if encountered in physical runs. | Timeout, hide, worker termination. Do not stall Windows to manufacture a failure. |

Record failures immediately. Preserve the entire attempt, preceding state, diagnostics and consented frames before fixing a locator or rerunning. Share only reviewed metadata and separately approved cropped frames. Keep the full 120/40/40 matrix for its own ticket.
