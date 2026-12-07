# SESSION S004 — NATIVE WINDOWS FEASIBILITY

## Configuration

Project: GuideMe

[Local workspace reference omitted from this copy.]

Ticket: TICKET-001-WINDOWS-FEASIBILITY

Requested model: GPT-6.2 Astra

Requested reasoning effort: High

Mode: Agent

Lifecycle mapping: Build and Test

Use one active agent. Do not spawn parallel subagents.

## 1. Objective

Implement and execute the first bounded native Windows technical feasibility experiment.

Prove whether GuideMe can:

- Discover real Windows interface elements.
- Establish their current identity.
- Obtain accurate physical screen coordinates.
- Display a non-activating visual outline.
- Allow the user to interact with the underlying application.
- Independently verify the resulting application state.
- Safely recover from supported incorrect actions.
- Remove guidance when the context becomes stale or unsafe.

This is a technical feasibility prototype, not the final GuideMe application.

## 2. Recover repository context

Read:

- AGENTS.md
- PROJECT_BRIEF.md
- .agent/CONTEXT.md
- .agent/PLANS.md
- .agent/plans/S003-MASTER-PLAN.md
- docs/ARCHITECTURE.md
- docs/THREAT_MODEL.md
- docs/TEST_STRATEGY.md
- docs/ROADMAP.md
- docs/MODEL_STRATEGY.md
- docs/DECISIONS.md
- docs/tickets/TICKET-001-WINDOWS-FEASIBILITY.md
- EVIDENCE_PACK.md
- Relevant previous evidence records.

Inspect the actual Git status and history.

Verify that the approved architecture and planning artifacts are present.

Use the approved ticket as the authoritative implementation scope.

If a material contradiction exists, identify it before implementation.

## 3. Inspect the development environment

Determine the actual available environment using appropriate read-only commands:

- Windows version and build.
- CPU architecture.
- Installed Python versions.
- Available development tools.
- Current Windows interface language.
- Display resolution.
- Monitor count and physical topology.
- Current DPI scaling.
- Available memory.
- Interactive desktop availability.
- Relevant accessibility API availability.

Do not assume the reference laptop configuration is unchanged.

Do not modify Windows display settings, security settings or system configuration automatically.

Do not request administrator privileges unless genuinely necessary and explicitly approved. The experiment is intended to run as a standard user.

If physical desktop interaction requires human participation, prepare the test and provide precise instructions.

## 4. Implement a minimal native feasibility harness

Create a clearly isolated experimental implementation consistent with the approved repository architecture.

Use the smallest reasonable dependency set.

Implement only what is required for this ticket:

- Scoped read-only Windows UI Automation discovery.
- Application and window identity.
- Semantic element matching.
- Fresh target identification.
- Physical bounding rectangle acquisition.
- Coordinate validation.
- Non-activating visual outline.
- Click-through overlay behavior.
- Scoped observation of resulting application state.
- Basic known-state recovery.
- Consent and stop controls.
- Metadata-only diagnostic output.

Do not implement the complete application framework.

Keep UI Automation objects on their owning thread.

Use appropriate timeouts and cancellation boundaries.

Use physical desktop coordinates as the canonical native geometry.

Do not hardcode screen coordinates as the production target detection mechanism.

Do not use AI-generated coordinates.

Do not use OCR or AI vision in this experiment.

Do not inject mouse or keyboard input.

The human operator must perform actual application interactions.

## 5. Test fixtures

Use real Windows applications:

- File Explorer.
- Windows Settings.

Use synthetic practice files and folders rather than private user files.

Prepare fixtures safely without overwriting existing files.

The initial four target categories are:

1. Documents.
2. Seeded GuideMe practice folder.
3. Accessibility settings.
4. Text size settings.

Identify the actual supported controls on the installed Windows build.

Freeze the target definitions before scoring experiments.

If an expected target is unavailable or differently structured, record the mismatch and revise the fixture transparently.

Do not silently substitute easier targets to improve reported results.

## 6. Positive identification and overlay trials

Perform the planned eight positive trials:

- Four target categories.
- Two independent resets per target.

For each trial, record:

- Trial identifier.
- Application and version.
- Display configuration.
- Starting state.
- Expected semantic target.
- Number of matching candidates.
- Actual target identity.
- Reported physical bounds.
- Independent reference bounds.
- Placement accuracy.
- Relevant timings.
- Focus owner.
- Result.
- Limitations.

Use independent human-labeled geometric ground truth.

UI Automation's own rectangle is not independent proof of overlay accuracy.

Capture cropped synthetic-data reference and painted frames only when necessary and authorized.

Do not fabricate screenshots or visual measurement results.

## 7. Workflow verification trials

Perform four workflow trials:

File Explorer:
- One direct successful workflow.
- One supported wrong-branch recovery workflow.

Windows Settings:
- One direct successful workflow.
- One supported wrong-branch recovery workflow.

The learner must perform the actions.

Verify completion using fresh, independently observed application state.

A mouse click, elapsed time or assumed success cannot qualify as a verified transition.

Do not change system settings during the Settings lesson.

## 8. Critical negative tests

Test applicable failure conditions:

- Wrong foreground application.
- Occluded or hidden target.
- Unavailable target.
- Ambiguous target identity.
- Disabled target.
- Unexpected application state.
- Irrelevant interaction without expected state change.
- Stale target geometry.
- Window movement.
- Window resizing.
- Consent withheld.
- Consent revoked.
- Cancellation.
- Delayed or failed observation.

Clearly distinguish:

- Genuine native tests.
- Synthetic unit tests.
- Human-assisted physical tests.
- Tests that could not be executed.

Synthetic tests cannot substitute for physical display qualification.

Do not manufacture unsafe system conditions merely to increase test coverage.

## 9. Overlay safety

Verify that the overlay:

- Does not steal foreground focus.
- Does not intercept intended mouse input.
- Does not prevent keyboard interaction.
- Highlights only a validated target.
- Is invalidated when the relevant window changes.
- Is removed when consent is revoked.
- Is removed immediately when guidance stops.
- Does not remain visible after unsafe or uncertain observations.

Do not claim that a window style alone proves input transparency.

Verify the actual behavior.

## 10. Acceptance criteria

The proposed smoke-test gates are:

- 8/8 correct target identifications.
- 8/8 correctly placed outlines.
- 4/4 independently verified workflow completions.
- Successful known-state recovery.
- Zero unsafe wrong-target highlights.
- Zero false workflow advances.
- Zero unintended input interceptions.
- Zero focus theft.
- Zero observation after stop or consent revocation.

Use the exact geometric and verification methodology defined by the approved ticket.

If a required physical trial has not been performed, mark it pending.

Do not declare the experiment PASS based only on automated unit tests or successful program execution.

If an unsafe result occurs, stop that test path, preserve the failure evidence and investigate the cause within the authorized scope.

Retain failed attempts when performing subsequent retests.

## 11. Dependency and installation rules

Inspect existing tools and packages first.

Install only dependencies required for this experiment.

Use a project-local virtual environment where appropriate.

Record exact installed versions and relevant licensing information.

Do not install unrelated frameworks or models.

Do not modify global Python packages unnecessarily.

Do not download Whisper models, configure Gemini, or install Android development dependencies during S004.

## 12. Evidence requirements

Create genuine evidence under:

evidence/sessions/S004-windows-feasibility/

Record:

- Original prompt.
- Actual repository baseline.
- Ticket scope.
- Requested configuration.
- Actual observable model and reasoning metadata.
- Actual Codex capabilities used.
- Environment inventory.
- Dependencies and versions.
- Files created or modified.
- Implementation decisions.
- Commands executed.
- Actual test results.
- Failure and debugging records.
- Human-assisted tests.
- Pending physical verification.
- Measured results.
- Limitations.
- Final status.
- Recommended next ticket.

Store trial data in a machine-readable format suitable for reproducible analysis.

Update:

- EVIDENCE_PACK.md
- evidence/manifest.json
- evidence/model-usage.jsonl
- .agent/CONTEXT.md
- Relevant ticket status and decision records.

Do not claim that the complete Build or Test lifecycle stage is finished.

Preserve prior session evidence.

Do not fabricate metadata, timestamps, hashes, test results, benchmark numbers or commit references.

Screenshots are optional supplementary evidence except where independently measured visual verification requires them.

## 13. Human-assisted verification

If native interaction or independent observation requires the human operator:

- Prepare a working test harness.
- Provide the exact PowerShell launch command.
- Explain what window should be opened.
- Specify which controls should be selected.
- Explain what behavior to observe.
- Specify the evidence to record.
- Distinguish what has already passed from what remains pending.

Do not mark unperformed human trials as successful.

Keep the experiment reproducible and easy to repeat.

## 14. Strict scope restrictions

Do not implement:

- Final GuideMe home interface.
- Gemini integration.
- Speech recognition.
- Text-to-speech.
- Learning memory.
- Complete reusable skill engine.
- Android application.
- Browser demo.
- Windows installer.
- Release automation.

Do not execute the full 120/40/40 qualification matrix.

Do not spawn subagents.

Do not use previous JARVIS, SARA or ASTER source code.

Do not commit or push without approval.

Do not automatically start another ticket.

## 15. Final report

Provide:

1. Executive summary.
2. Actual repository baseline.
3. Development environment.
4. Technical approach.
5. Dependencies installed.
6. Files created or modified.
7. Actual implementation results.
8. Positive target trial results.
9. Workflow trial results.
10. Negative test results.
11. Overlay placement and input behavior.
12. Observed performance.
13. Genuine debugging and fixes.
14. Commands executed.
15. Human-assisted verification required.
16. Known technical limitations.
17. Evidence collected.
18. Model metadata and unknowns.
19. Exact launch and verification commands.
20. Recommended next action.
21. Final status: PASS, PARTIAL or BLOCKED.

Complete as much of the authorized experiment as can be genuinely verified.

If human-assisted physical verification remains necessary, stop at that gate with precise instructions.

Do not declare unverified work complete.

Do not proceed to S005.