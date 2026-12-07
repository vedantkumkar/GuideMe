# S003B — APPROVED ARCHITECTURE PERSISTENCE

Workspace: <GuideMe-repo>

Model: GPT-6.2 Sol

Reasoning effort: Medium

Mode: Agent

Lifecycle stage: Plan

Use one active agent. Do not spawn subagents.

## Objective

The human operator has reviewed S003A and approved the architecture subject to the following mandatory amendments.

The previous premature Implement Plan execution was stopped before modifying any files. Git remains clean at baseline commit 482c826.

Verify this independently.

Persist the approved architecture and planning artifacts. Do not begin application implementation.

## 1. Mandatory architecture amendments

### A. Adaptive AI guidance

Design two complementary modes:

Verified Skill Mode:
- Reviewed deterministic workflows.
- Offline functionality.
- No AI API required.
- Independent target and state verification.

Adaptive AI Mode:
- Genuine Gemini-powered contextual guidance.
- Understand previously non-hardcoded supported requests.
- Generate new bounded guidance steps using live screen context.
- Restrict guidance to approved action types and supported application surfaces.
- Independently validate every target and expected state transition.
- Reject unsafe, unsupported, stale or uncertain proposals.
- Never execute arbitrary AI-generated commands.
- Never advance merely because the model claims success.

Do not restrict all AI guidance to predefined lesson graphs.

Require three distinct release demonstrations:

1. Verified offline lessons.
2. Live AI guidance across different screen states.
3. At least one previously non-hardcoded supported task.

The three initial verified lessons are:
- Find a practice document.
- Locate Text size.
- Find Bluetooth settings.

These are minimum verified workflows, not the complete product capability.

### B. Multilingual voice

Retain local-first speech recognition.

Qualify lightweight multilingual Whisper implementations.

Require qualification of dynamic speech recognition and text-to-speech in English, Hindi and Marathi.

Prerecorded audio does not qualify as dynamic speech.

Investigate separately consented cloud fallback if local language coverage is inadequate.

Never silently transmit microphone audio to cloud providers.

Maintain text alternatives.

### C. Windows distribution

Use PyInstaller one-folder packaging initially.

Target final deliverables:
- GuideMe-Setup.exe.
- GuideMe-Portable.zip.
- Key-free interactive web demonstration.
- Signed Android APK, only if qualified.

Evaluate Inno Setup for the Windows installer.

Retain replaceable Qt libraries and applicable redistribution obligations.

Prefer Apache 2.0 for application source, subject to ownership and licensing review.

Do not claim licensing clearance before auditing the actual package.

### D. UI/UX design

Add a separate bounded UI/UX design ticket before final UI implementation.

Include:
- Product visual identity.
- Accessible design system.
- Typography and color.
- Large interaction targets.
- Home screen.
- Voice interaction states.
- Guidance panel and overlay.
- Settings and family configuration.
- Error and recovery states.
- High contrast and scalable text.
- English, Hindi and Marathi layout support.

Prioritize elderly and digitally inexperienced users.

Use visual references and visual Codex capabilities only where useful.

### E. Evidence collection

Screenshots of every Codex session are optional, not mandatory.

Prioritize:
- Genuine session records.
- Original prompts.
- Actual observable model and reasoning metadata.
- Model selection rationale.
- Actual capabilities used.
- Git commits.
- Commands and results.
- Test evidence.
- Reproducible benchmarks.
- Lifecycle mapping.
- Human decisions.

Add a bounded automation ticket to investigate supported extraction of actual Codex session metadata.

Extract only necessary allowlisted information.

Never publish raw private session logs or credentials.

Do not fabricate unavailable metadata.

### F. Schedule management

Maintain a dependency-aware roadmap.

Combine small related tickets when justified.

Keep significant independent engineering tasks in fresh Codex chats.

Reassess remaining development effort after native Windows and Gemini feasibility experiments.

Reserve the final 20 percent of available development time for qualification, fixes, documentation, release packaging and submission.

Android and extended AI provider support remain conditional on Windows reliability and available time.

## 2. Preserve approved S003A architecture

Retain the approved recommendations for:
- Python and PySide6.
- Windows UI Automation.
- Standard-user operation.
- Read-only observation.
- Dedicated COM worker.
- Cancellable worker boundaries.
- Native physical-coordinate overlay.
- DPI and monitor validation.
- Deterministic safety engine.
- Explicit consent.
- Context expiration.
- Independent action verification.
- Wrong-click recovery.
- Gemini BYOK.
- Windows Credential Manager.
- Local learning memory.
- Learner-controlled progressive independence.
- Key-free browser practice.
- Reproducible testing.
- Honest support boundaries.
- Secure release and automation.

Keep unqualified technology choices explicitly provisional.

## 3. Persist planning artifacts

Create:
- docs/ARCHITECTURE.md
- docs/THREAT_MODEL.md
- docs/TEST_STRATEGY.md
- docs/RELEASE_STRATEGY.md
- docs/LIFECYCLE_MAPPING.md
- docs/ROADMAP.md
- docs/MODEL_STRATEGY.md
- .agent/plans/S003-MASTER-PLAN.md
- docs/tickets/TICKET-001-WINDOWS-FEASIBILITY.md
- .gitattributes

Update as appropriate:
- AGENTS.md
- .agent/CONTEXT.md
- docs/DECISIONS.md
- docs/DEVELOPMENT_WORKFLOW.md
- EVIDENCE_PACK.md
- evidence/manifest.json
- evidence/schema.json
- evidence/model-usage.jsonl

Use the complete S003A plan as the foundation.

Incorporate every approved amendment.

Avoid unnecessary duplication and empty placeholders.

## 4. Correct evidence infrastructure

Fix the session-ID schema to support numeric identifiers and an optional single uppercase suffix.

Validate S001, S002, S003A, S003B and S004.

Test invalid identifiers.

Preserve compatibility with historical records.

Record subsequent human approval of S001 and S002 without backdating or rewriting historical evidence.

Record the actual initial Git baseline commit.

Distinguish local Git commits from public GitHub publication.

## 5. Preserve session evidence

Create appropriate S003A and S003B evidence records.

Preserve actual prompts and planning results where accurately recoverable.

Record the actual planning selections:
- Local-first speech recognition.
- Permissive application distribution.
- Bluetooth settings as the third verified lesson.

Record the human amendments separately.

S003A configuration:
- Runtime-reported model: gpt-6.2-astra.
- Requested reasoning effort: High.
- Observed Plan mode.
- One active agent.
- Zero spawned subagents.

The operator supplied supplementary visual evidence showing Astra High selected. Distinguish the displayed configuration from independently verified per-request runtime metadata.

Record the premature Implement Plan instruction, cancellation and clean repository outcome.

Accurately record whether S002, S003A and S003B shared a platform conversation.

Do not invent separate platform session identifiers.

Do not fabricate model settings, usage, timestamps, hashes or results.

Use unknown where evidence is unavailable.

## 6. Line-ending protection

Implement the proposed .gitattributes policy.

Maintain consistent text line endings and appropriate binary handling.

Preserve byte-exact historical evidence.

Account for repository-local core.autocrlf=false.

Verify protected file hashes before and after the change.

Inspect Git attributes and checkout integrity where feasible.

Stop and report unexpected changes to protected originals.

## 7. Prepare S004

Finalize the first native Windows feasibility ticket.

Preserve:
- Eight positive target trials.
- Four workflow trials.
- Critical negative scenarios.
- Independent geometric ground truth.
- Physical overlay verification.
- Click-through and focus checks.
- Consent and cancellation checks.
- Clear acceptance and stopping conditions.

Keep the larger qualification matrix for subsequent tickets.

Document unavailable hardware configurations as missing coverage.

Do not execute the experiment now.

## 8. Competition compliance

Preserve the official lifecycle:

Understand → Plan → Build → Test → Review → Document → Ship → Automate.

Maintain accurate source provenance and rubric mapping.

Distinguish official requirements from internal engineering standards.

Keep unresolved organizer requirements explicitly pending.

Do not invent competition rules.

## 9. Final verification

Verify:
- All required planning artifacts exist.
- All mandatory amendments are incorporated.
- Architecture and roadmap are consistent.
- Internal documentation links resolve.
- JSON and JSONL are valid.
- Evidence schema migration passes.
- Historical evidence hashes remain unchanged.
- Line-ending protection works.
- No obvious secrets are present.
- No application implementation was introduced.
- No feasibility experiment was executed.
- No Git commit or push was performed.

Inspect the full repository diff.

Run git diff --check.

Report actual verification results and limitations.

## 10. Restrictions

- No application implementation.
- No dependency installation.
- No feasibility experiments.
- No parallel subagents.
- No fabricated evidence.
- No historical evidence manipulation.
- No Git commit or push without approval.
- No automatic progression to S004.

## 11. Final report

Provide:
1. Executive summary.
2. Actual repository baseline.
3. Approved architecture summary.
4. Amendments incorporated.
5. Roadmap changes.
6. Evidence schema migration.
7. Session evidence collected.
8. Historical integrity checks.
9. Line-ending verification.
10. Files created or modified.
11. Commands executed.
12. Verification results.
13. Remaining risks.
14. Outstanding competition requirements.
15. S004 readiness.
16. Actual model metadata and unknowns.
17. Final status: PASS, PARTIAL or BLOCKED.

Stop after completing S003B.

Present the complete report for human review.