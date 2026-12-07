# S004C — AUTONOMOUS NATIVE WINDOWS TESTING AND DEBUGGING

[Local workspace reference omitted from this copy.]

Model: GPT-6.2 Astra
Reasoning effort: High
Mode: Agent

Use one active agent only. Do not spawn subagents.

## Objective

Resolve the remaining native Windows feasibility problems and independently execute as much of the S004 physical test procedure as possible using supported Computer Use and local terminal capabilities.

The operator explicitly authorizes interaction with the local desktop for GuideMe testing, limited to GuideMe, File Explorer, Windows Settings, synthetic practice fixtures and the development terminal.

The objective is to minimize repeated manual operator involvement.

## Current findings

S004B corrected the parent-role NullReferenceException.

The operator subsequently executed two real Explorer preflights.

Inspect these original logs:

out/s004/attempts/check-P01-b102629a9021413d9b0487862dc4d2d6.jsonl

out/s004/attempts/check-P01-0a942bc203fc4f70bef3d1eb0e3f2b29.jsonl

Confirmed findings:

- UI Automation root acquisition succeeds.
- Explorer identity validation succeeds.
- The Home survey completed all five entries.
- The second survey completed all three entries.
- No NullReferenceException occurred.
- Two visible and enabled Documents TreeItem elements were discovered.
- Current state recognition returns unknown-state.
- LastQueryMatches is zero.
- The engine pauses safely and displays no outline.
- All existing safety protections remain active.
- S004B reported 59 automated checks passing.

Determine the exact cause of the unknown-state result.

Do not assume the operator performed the test incorrectly.

## 1. Recover existing context

Read AGENTS.md, current context, the approved S004 ticket, experimental README, implementation files, prior debugging reports and actual diagnostic logs.

Inspect Git status.

Do not overwrite existing work or repeat the complete original implementation.

## 2. Determine desktop testing capabilities

Inspect whether supported Computer Use is available in this Codex environment.

If available, use it to:

- Observe the visible desktop.
- Open File Explorer.
- Navigate to the required starting screen.
- Launch the experimental harness.
- Focus the correct application.
- Activate test consent.
- Observe actual highlights.
- Perform supported test interactions.
- Inspect resulting screen states.
- Verify stop and cancellation behavior.
- Collect authorized diagnostic evidence.

Use local terminal execution for compilation, test execution and diagnostic inspection.

Do not install remote-control software or expose the computer to external access.

If Computer Use is unavailable or cannot perform a required interaction, report the exact limitation and request only the minimum human action.

Do not claim desktop capabilities that are unavailable.

## 3. Diagnose unknown-state

Trace the state detection path and identify the exact condition that prevents recognition.

Investigate:

- Explorer Home versus This PC identification.
- Navigation pane structure.
- Address bar and breadcrumb semantics.
- Qualified application state markers.
- Duplicate Documents entries.
- Local versus cloud-backed Documents ancestry.
- UI Automation property availability.
- Incorrect assumptions concerning control types.
- Scope and foreground identity.
- Observation freshness and window stability.

Use bounded, privacy-safe diagnostics.

Do not collect unrelated personal filenames or unrestricted accessibility trees.

Determine why the existing query produces zero matches despite a successful survey.

## 4. Correct the implementation

Implement the smallest justified correction.

Preserve:

- Explicit consent.
- Read-only observation.
- Scoped window access.
- Unique semantic target validation.
- Independent target geometry validation.
- Visibility checks.
- Cancellation.
- State verification.
- Safe handling of ambiguity.

Do not select the first Documents match arbitrarily.

Do not hardcode screen coordinates.

Do not weaken security or target validation to obtain a passing result.

## 5. Autonomous testing

Where supported, use Computer Use as an external test operator.

Important distinction:

The GuideMe application itself must remain read-only and must not inject mouse or keyboard input.

Codex may interact with the authorized synthetic test environment as the external tester.

Rebuild and execute all automated regression tests.

Then execute the approved native preflights and smoke trials where possible.

Test:

- Documents discovery.
- Practice folder discovery.
- Accessibility settings discovery.
- Text size discovery.
- Actual overlay alignment.
- Mouse and keyboard interaction.
- Focus preservation.
- Wrong-branch recovery.
- Independent postcondition verification.
- Window movement and resizing.
- Stale context.
- Consent denial and revocation.
- Cancellation.

Do not change actual system settings or access private files.

Do not repeatedly execute an unsafe or unexplained failing test.

Use the approved physical test methodology and stopping conditions.

## 6. Evidence integrity

Distinguish these evidence categories:

- Automated unit tests.
- Synthetic fixture tests.
- Real Windows application tests.
- Codex Computer Use-assisted trials.
- Human-operated physical trials.
- Independent human geometric measurements.

Never label Codex-operated trials as human-operated trials.

Never use UI Automation's own bounding rectangle as independent geometric ground truth.

Retain failed attempts and original diagnostic records.

If independent human measurement remains mandatory, prepare the relevant reference and painted frames and request only that specific verification.

Do not fabricate passing results.

## 7. Efficient execution

Use a bounded debugging process:

Inspect
→ Diagnose
→ Targeted correction
→ Rebuild
→ Regression tests
→ Native retest
→ Evidence.

Avoid repetitive repository-wide analysis and unnecessary documentation.

Do not spawn subagents.

Do not expand into S005 or unrelated implementation.

Escalate reasoning effort only if genuinely necessary.

## 8. Competition evidence

Update the Evidence Pack with:

- Genuine root cause investigation.
- Actual model and reasoning metadata.
- Computer Use capability, if actually used.
- Actual desktop actions performed.
- Original and corrected behavior.
- Regression results.
- Real native trial results.
- Independent verification limitations.
- Remaining operator actions.

Create a genuine S004C session record.

Update the evidence manifest, model usage log, current context and ticket status.

Also record the official competition compliance amendment at this checkpoint if it has not already been incorporated:

- All eight official lifecycle stages.
- Public repository with source, history, AGENTS.md and tests.
- Codex Evidence Pack.
- Runnable release or live URL.
- No confidential code, personal customer data or credentials.
- Optional @codex PR reviews, Codex Skills, scheduled tasks and GitHub Actions.

Do not claim these optional capabilities have been executed unless genuine evidence exists.

## 9. Restrictions

- No parallel subagents.
- No unrelated personal application access.
- No credentials or private document access.
- No administrator elevation.
- No Windows security bypasses.
- No remote-access software installation.
- No destructive operations.
- No unrelated system changes.
- No Git commit or push.
- No progression to S005.

## 10. Final report

Provide:

1. Available Computer Use capabilities.
2. Actual cause of unknown-state.
3. Exact code corrections.
4. Automated regression results.
5. Native preflight results.
6. Actual physical trials executed by Codex.
7. Actual overlay and workflow observations.
8. Remaining human verification.
9. Evidence collected.
10. Actual model configuration.
11. Final S004 status: PASS, PARTIAL or BLOCKED.

Complete as much of the authorized testing as possible independently.

Do not stop merely to ask the operator to repeat an interaction that supported Computer Use can perform.

Stop only at a genuine capability, safety or independent human verification boundary.

Do not begin S005.