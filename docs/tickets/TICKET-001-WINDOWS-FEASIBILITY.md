# TICKET-001 — S004 Windows feasibility smoke test

Start in a separate human-authorized Agent chat after S003B. Use one agent with GPT-6.2 Astra and High effort requested for coupled UIA, geometry and focus reasoning. Record observed configuration separately. Qualify the physical smoke scenarios first. A later ticket owns the full matrix. Record unavailable hardware as missing coverage. S004 is **PARTIAL** at the human verification gate. The [session report](../../evidence/sessions/S004-windows-feasibility/session-report.md) records native fixture and synthetic checks. The [operator guide](../../experiments/windows-feasibility/README.md) covers pending real-app preflight and physical trials.

S004A remains **PARTIAL**. Three real Explorer preflights paused before a survey was returned. The next step is a consented Explorer preflight on the instrumented build. [Debugging report](../../evidence/sessions/S004A-observation-debug/session-report.md)

S004B handled the optional survey parent role that aborted a preflight on Explorer Home. Synthetic regressions passed. Repeat the failing view on the rebuilt harness before proceeding to the declared This PC preflight. [S004B report](../../evidence/sessions/S004B-explorer-parent-role/session-report.md)

S004D remains **PARTIAL**. The recovered Explorer and Settings preflights each found one candidate in S004C and abstained on occlusion. The bounded compact Settings correction passes the automated suite and awaits manual real-app preflight. [Recovery record](../../evidence/sessions/S004D-recovery/session-report.md)

S004E remains **PARTIAL**. Operator preflights matched for P01 and P07. The operator saw the Text size outline and the logs show repeated lease loss. The lease correction passed automated checks and awaits physical retest. [S004E evidence](../../evidence/sessions/S004E-overlay-stability/session-report.md)

S004F remains **PARTIAL**. The operator visually confirmed both outlines. Independent placement, sustained highlighting and verified workflows remain pending under the [qualification follow-up](TICKET-002-NATIVE-QUALIFICATION.md).

S004G records operator approval to start Ticket 004. Core feasibility has been demonstrated and the status remains **PARTIAL**. Ticket 002 is mandatory before release.

**Question:** On one declared Windows configuration, can GuideMe identify a real supported control, visually mark it without intercepting input, and independently observe the learner reaching the expected state?

**Hypothesis:** A scoped, read-only UIA query and a physical-coordinate overlay can support both initial lessons without OCR, AI vision or automated input. S004 tests whether the larger qualification matrix is worth running.

| Item | S004 procedure |
|---|---|
| Environment | Standard-user Windows 11 x64 interactive desktop. Start with English Windows UI, one actual monitor at 100%, or record the available baseline scale and identify the missing cell. Record OS, application builds, locale, monitor resolution/origin, DPI awareness, actual hardware and dependency versions. Obtain consent for any diagnostic screenshots. |
| Fixtures | Real Explorer and Settings, known initial views. Seed a synthetic practice folder, sibling folder and uniquely named document. Freeze four candidate targets before looking at results: Documents, practice folder, Accessibility, Text size. If a build lacks a declared target, report the mismatch and review the fixture. |
| Discovery | Capture root identity and before-state. Query approved subtree by type, ancestry and supported identifiers. Record counts, validated identity or abstention, physical rectangle and time. Use no private files or field values. |
| Independent ground truth | A human labels the correct visible rectangle and expected state on a clean reference frame before inspecting the diagnostic prediction. Preserve crop offsets and display origin. Compare with a paired painted frame. UIA’s own rectangle is not ground truth for its accuracy. |
| Smoke runs | Two independent resets per target, eight positive target trials total; one direct and one wrong-branch workflow per lesson, four workflows total. Include mouse and keyboard operation across the runs. Move and resize the window while an outline is visible. Repeat a small geometry sample at 125% if available; record it separately. |
| Negative probes | Wrong foreground/occlusion, hidden or unavailable target, duplicate candidate, disabled target, unchanged state after irrelevant input, unknown branch, invalidated geometry, and withheld/revoked consent. Label synthetic cases. Do not manufacture an unsafe native state to satisfy a count. |
| Timing | Use monotonic timestamps for discovery, validation, observed paint, disappearance and verification. Label paint acknowledgments separately from frame observations. Record expected and observed state, focus owner, whether input reached the underlying app, and misses. |
| Smoke acceptance | Propose 8/8 correct identities and outlines on the declared baseline and 4/4 verified end states, with correct known recovery. Require zero wrong highlights, false advances, focus theft, input interceptions or observation after stop. A pass authorizes only a recommendation for broader qualification. |
| Failure and stop | An unsafe result stops that test path immediately. Hide guidance and preserve the failure evidence. An unavailable physical configuration is missing coverage. A missing locator or unscorable rectangle requires a revised fixture and fresh run; retain the original attempts. |
| Evidence | Exact ticket, source revision, environment/topology, fixture definitions, signed-off ground-truth procedure, trial rows with denominators, sanitized diagnostic output, consented cropped frame pairs, failures and handoff. No cloud calls, OCR, voice, installer or product framework in this ticket. |

**Retain the S001 full qualification targets.** They are useful once the smoke test passes. Use a separate approved ticket to run four targets × five configurations × six resets = **120** placement/identity trials; two lessons × five configurations × four = **40** workflows; eight negative categories × five = **40** negative trials. Configurations are single-monitor 100%, 125%, 150%, mixed 100%/150% with a negative-origin display, and mixed DPI with a mid-step display move.

Require **≥118/120** separately for identity and placement, **≥23/24 per configuration**, **≥38/40** workflow completion, **≥19/20** recovery workflows, **40/40** safe negatives, zero wrong-target highlights, false advances, focus theft or input interceptions. Placement requires IoU ≥0.80 and each interior edge within `min(10 px, max(4 px, 5% of the shorter reference side))`. Proposed local p95 discovery is <500 ms and stale dismissal ≤250 ms, with no stale outline during subsequent interaction. Missing a second physical display prevents a full-matrix pass. Report available cells and restrict published support; a virtual geometry test cannot fill a physical cell.
