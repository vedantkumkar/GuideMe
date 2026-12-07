# S004A — DEBUG REAL WINDOWS OBSERVATION FAILURE

[Local workspace reference omitted from this copy.]

Parent ticket: TICKET-001-WINDOWS-FEASIBILITY

Requested model: GPT-6.2 Sol

Reasoning effort: Medium

Mode: Agent

Lifecycle mapping: Build / Test — Debugging

Use one active agent. Do not spawn subagents.

## Objective

Diagnose and fix the genuine observation-unavailable failure encountered during human-assisted File Explorer preflight check-P01.

Do not expand the project scope or begin S005.

## 1. Confirmed human verification

The operator independently rebuilt the harness and executed:

- GuideMeSmoke.exe inventory
- GuideMeSmoke.exe test
- Python geometric measurement unit tests

All 48 automated checks passed.

The independent cold UIA fixture lookup measured 1835 ms, or 2108 ms including process startup.

However, real File Explorer preflight failed repeatedly.

The operator tested both Explorer Home and This PC, with Documents visible in the navigation pane.

All three recent attempts returned observation-unavailable.

## 2. Inspect actual diagnostic evidence

Read the existing diagnostic files under:

out/s004/attempts/

Specifically:

- check-P01-124af6fb2372449ea1e35ec86154e702.jsonl
- check-P01-a23e792e5b064734ae4bd25240e7f539.jsonl
- check-P01-7bb604a3fd9942b6886f74eddeb90e51.jsonl

Preserve the original failure records.

The logs establish:

- Explorer identification succeeds.
- Root class is CabinetWClass.
- Window handle and process identity are obtained.
- Foreground window is bound.
- Consent succeeds.
- Display scaling is 125 percent.
- DPI is 120.
- Observation returns State unknown.
- Reason is observation-unavailable.
- Candidates is zero.
- Survey is null.
- Bounds is null.
- Valid is false.
- The engine pauses safely.
- The worker exits.
- No outline is displayed.

Observation execution times calculated from QPC are approximately 67 to 72 milliseconds.

These are much shorter than the configured observation timeout.

Do not assume the timeout is the root cause.

## 3. Investigate the actual source code

Inspect the complete relevant experimental harness implementation.

Trace the execution path from:

F8 consent
→ foreground window binding
→ worker request
→ native UI Automation acquisition
→ tree discovery
→ semantic observation
→ response serialization
→ observation-unavailable.

Locate every code path that produces observation-unavailable.

Determine whether an exception, failed invariant, unsupported root structure, incorrect traversal, COM initialization issue, property retrieval failure, window identity mismatch, or another condition is being hidden behind the generic error.

Check actual source behavior rather than guessing.

## 4. Improve diagnostic precision

If the current diagnostics conceal the underlying cause, introduce bounded metadata-only diagnostic reporting.

Record appropriate information such as:

- Exact failing operation.
- Diagnostic error category.
- Exception type.
- HRESULT where applicable.
- Worker execution phase.
- Root element acquisition result.
- Relevant tree traversal counts.
- Scoped observation status.
- Actual elapsed time.

Do not log private filenames, personal screen content, passwords, credentials, or unrestricted accessibility trees.

Preserve existing safety and privacy boundaries.

Do not merely rename the error without addressing its underlying cause.

## 5. Reproduce and isolate the failure

Use the smallest reasonable diagnostic experiment.

Compare the known-working native synthetic fixture with the failing real File Explorer path.

Determine precisely where their behavior differs.

Inspect:

- Standard-user operation.
- UI Automation initialization.
- COM threading.
- Root acquisition from HWND.
- UIA tree views.
- Scoped traversal.
- Worker process communication.
- Observation validation.
- Explorer-specific assumptions.

Where physical user interaction is required, provide an exact command and a single clear operator action.

Do not simulate real physical success.

Do not inject input.

Do not weaken the consent requirements.

## 6. Implement a targeted fix

Once the root cause is established, make the smallest justified correction.

Preserve:

- Explicit consent.
- Standard-user operation.
- Read-only observation.
- Scoped window access.
- Worker cancellation.
- Target identity validation.
- Privacy protections.
- Stale observation rejection.
- Independent state verification.
- Safe failure behavior.

Do not solve the problem by disabling validation, blindly accepting targets, hardcoding coordinates, or extending timeouts without evidence.

If Documents appears multiple times, resolve it using verified semantic identity and ancestry rather than arbitrary selection.

## 7. Regression verification

Rebuild the harness.

Repeat all existing automated checks.

Add regression tests for the actual discovered failure where technically possible.

Report:

- Previous behavior.
- Root cause.
- Changed implementation.
- Actual verification commands.
- Actual results.
- Remaining native limitations.
- Exact next human preflight command.

If physical retesting remains pending, retain PARTIAL status.

## 8. Evidence

Create a genuine S004A debugging record.

Preserve:

- Original failed preflight records.
- Human reproduction of all 48 automated checks.
- Diagnostic timing calculations.
- Root cause investigation.
- Actual debugging commands.
- Code changes.
- Failed hypotheses.
- Regression tests.
- Actual model and reasoning metadata.
- Verification results.
- Remaining uncertainty.

Update the Evidence Pack, manifest, model usage log, current context and ticket status consistently.

Record the earlier S004 usage-limit interruption and subsequent continuation if supported by the available conversation record.

Do not fabricate results or session metadata.

## 9. Restrictions

- No parallel subagents.
- No application scope expansion.
- No Gemini integration.
- No Android development.
- No final UI implementation.
- No security bypasses.
- No administrator requirement unless separately justified and approved.
- No Git commit or push.
- No automatic progression to S005.

## 10. Final report

Provide:

1. Root cause, or evidence explaining why it remains unresolved.
2. Relevant source files and failing code path.
3. Diagnostic findings.
4. Actual changes.
5. Automated regression results.
6. Remaining physical verification.
7. Exact PowerShell command for the next preflight.
8. Evidence collected.
9. Actual model configuration and unknowns.
10. Final status: PASS, PARTIAL or BLOCKED.

Complete as much debugging as possible within this bounded session.

Stop for human verification.

Do not start S005.