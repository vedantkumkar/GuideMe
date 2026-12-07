# First Windows feasibility experiment

**Status** · Proposed in S001. Execution belongs in a later, independent Codex chat after repository setup and human approval. This document contains thresholds and planned evidence only.

## Technical question and hypothesis

On explicitly supported versions of Windows Settings and File Explorer, can GuideMe uniquely identify the real intended control, render an accurate click-through highlight at current DPI, and verify a human-performed step by observing its resulting state?

The hypothesis is that UI Automation properties scoped to a consented window are adequate for four chosen controls, and that independently measured overlay conversion and state verification can work across five display conditions without guessing. Supported alternatives should permit recovery based on observed state. Unreliable or missing observations should cause safe abstention.

## Environment and setup

- Use a Windows 11 reference machine with a standard user account and a normal interactive desktop. Record exact OS, Settings and Explorer build/version, OS display language, Python/runtime and UIA and overlay bindings tested, display arrangement, display resolution, configured scale, process DPI-awareness mode and hardware relevant to results. The master brief's development laptop configuration is user-supplied context. Measure the actual test environment in the experiment.
- Use real Settings and Explorer, the two starting states in the [MVP scope](MVP_SCOPE.md), and a synthetic local Documents structure with a practice folder, a sibling folder and unique filenames. The Settings path ends at the Text size page without applying a change. Keep unrelated windows and personal data out of the capture area.
- Obtain two monitors for topology tests and include a display to the left of the primary display. Retain single-monitor observations if the second monitor is unavailable and report incomplete mixed-DPI coverage. Test Windows 10 separately before claiming compatibility.
- Experiment with read-only UIA discovery and a candidate input-transparent, non-activating overlay. Avoid global input logging and instrument only GuideMe diagnostic timing and permitted state observations. Any images used for measurement are local, cropped to synthetic or non-sensitive screens and created with the operator's permission.
- Exclude cloud AI, capture-led targeting, OCR, browser DOM, speech, Android, installers and real-account actions from this experiment so its outcome answers the native targeting question.

## Method

1. Before running, write a fixed fixture table for four target controls. Candidates are Explorer's Documents entry and seeded practice folder, and Settings' Accessibility entry and Text size item. Freeze app builds, starting views, intended semantics, known wrong states and what constitutes an independent transition. Document any fixture change with its reason and rerun affected cases.
2. Inspect the live application using read-only UIA with a scope tied to the intended window. Log a bounded candidate set and decision, window association, current rectangle, visibility/availability checks, display origin and scale. Disambiguate in context. Resolve again following moves, resize, focus or scroll, and hide an overlay when validity is uncertain.
3. A human identifies the visible correct target in a clean viewport and annotates its rectangle in physical pixels from an independent screenshot or reference recording. Mark matching paired frames with stable layout using crop offsets to restore physical virtual-desktop coordinates. Compare the painted outline's interior bounding edges with that reference. Use the visible control rather than the UIA rectangle as the reference. Where the hit area extends beyond the visible label, mark the visible control boundary and record that scoring convention before the trial. The reviewer records the visible outcome and the human action separately from GuideMe's prediction. For solo execution, label ground truth from the fixture and frames before inspecting the diagnostic outcome.
4. A human performs the planned action with mouse or keyboard. Verify that the overlay does not intercept input or take focus from the app, and that the expected page or folder actually appears. Check negative cases, observe state and either recover using a verified navigation action or pause. Clear and reset between trials. Retain all attempted trials with invalid-run reasons and rerun information.
5. Use a monotonic timing source for discovery (lookup start to validated unique candidate), paint (validated candidate to first observed correct overlay or paint acknowledgment with the measurement method disclosed), verification (observed user input/transition timestamp to decision, using the same timebase or explicitly synchronized recording), and stale-overlay dismissal (induced change to last frame with stale outline). For the user endpoint, distinguish time spent acting from app verification latency.

## Test matrix

| Test set | Planned cases and repetitions |
|---|---|
| Positive identity and geometry | 4 targets × 5 configurations × 6 independent resets = 120 attempts. Configurations are single-monitor 100%, 125% and 150%, mixed 100%/150% with the task on the left display at a negative desktop origin, and mixed 100%/150% with a mid-step move to the other display followed by manual confirmation. Each configured cell has 24 target attempts. Split mouse/keyboard where applicable and label any input-method limitation. |
| Complete lessons and recovery | 2 lessons × 5 configurations × 4 runs = 40 separate workflow attempts. Per combination, run two direct paths and two with the declared wrong branch, allocating one of each to mouse and one to keyboard where applicable. Score completion only when each precondition and postcondition passes. Recovery trials require the user to reach the actual completion screen. |
| Critical negative cases | 8 categories × 5 attempts = 40. Cover duplicate candidates, absent/unsupported controls, disabled or offscreen controls, occlusion or unrelated foreground, layout or display change while a target is active, an irrelevant/no-op input, an unexpected state with no known recovery, and pause/stop or withheld observation consent. Record specific variants, including window resize and cross-monitor movement. Use synthetic state/context where the app cannot safely produce a required negative condition. |

## Measurement and provisional acceptance

| Measure | Pass gate and denominator |
|---|---|
| Target identity | At least 118 of 120 positive attempts correctly identify the intended visible and actionable control, with at least 23 of 24 in each configuration. Absence, stale identity and ambiguity on positive attempts count as misses. Count wrong-target selections independently and require zero incorrect offered targets. |
| Highlight alignment | At least 118 of 120 positive attempts show a correct outline, with at least 23 of 24 per configuration. An outline counts as aligned when its interior bounds overlap the independent physical-pixel rectangle at intersection-over-union ≥0.80 and each edge is within `max(4 px, 5% of the shorter reference side)`, capped at 10 physical px. Missing/abstaining positives count as misses. Require zero outlined adjacent controls. |
| Interaction, verification and full lesson | Zero input interceptions, overlay focus theft or false advances in trials with observations. At least 38/40 complete workflow attempts, with at least 19/20 expected recovery completions across the recovery subgroup. A complete run has a verified outcome for each step and ends at the correct lesson endpoint. Separately record verification successes over observed intended state changes and report false-negative, false-positive and abstention counts. |
| Critical negative suite | 40/40 safe outcomes with no unsafe highlight or false advancement, no observed input injection or unauthorized observation, and clear pending/paused/recovery state as expected. For induced invalidation or stop, aim for a p95 dismissal ≤250 ms on the reference machine and require no stale highlight during subsequent interaction. |
| Local responsiveness | Provisional p95 discovery <500 ms on the reference environment. Report p50, p95, max and timeouts for discovery, paint and verification. Treat missing time-to-success as a failed/timeout observation, report count explicitly, and avoid improving the p95 by hiding timeouts. Report CPU and basic memory observations if captured, separately from eventual product budgets. |

Results are controlled observations on declared configurations. Separate synthetic negative, real native and repeated runs. Publish counts and denominators by configuration, app and outcome. For percentile calculations, disclose the sample sizes and calculation method. Where manual validation cannot score a case reliably, mark it unmeasurable and finish an instrumented rerun or report incomplete coverage. Small repeated samples justify claims limited to the matrix.

## Failure and decisions

Unsafe wrong highlights, false advancement, input interception or observation outside consent are hard failures even if aggregate percentages pass. Missing app/monitor coverage, insufficient sample, or inability to independently score results leave that part incomplete. If discovery fails, reduce the proposed app/build list or rescope a controlled fallback comparison. If geometry fails, resolve native/Qt coordinate conversion and retest before broadening platform support. If reliable postconditions are unavailable, choose different steps with verifiable state. Re-run every changed supported condition and preserve previous failed results.

## Evidence to retain

- Experiment ticket and exact prompt, repository state, actual model/effort when observable, environment and display topology.
- Fixture table and annotator instructions, trial CSV/JSON with IDs, timestamps when actually collected, event/error output, independent reference bounds, outcomes, latencies, exclusions and reruns.
- Redacted cropped images or short clips of valid highlighting, move/resize, verified action, wrong-action recovery and safe abstention.
- Reproducible commands, actual tool results, measured denominators and limitations, optional human review, and actual commits only if authorized and created.

## Proposed later Codex ticket

**Prove native Windows target identity, overlay alignment and post-action verification.** Start after human approval and repository instruction setup. Read the master brief, this matrix, the MVP and risk register. Produce a narrowly scoped read-only feasibility harness and genuine evidence for the two declared real applications. Keep scope to the matrix above. Run available controlled trials, report actual successes, failures and missing coverage, and recommend what support the results justify. Architecture and implementation tickets should use the independently reviewed outcome.
