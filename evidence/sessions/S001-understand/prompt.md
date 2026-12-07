# SESSION S001 — UNDERSTAND

## Project information

Project: GuideMe

Project directory: <GuideMe-repo>

Competition: GeeksforGeeks × OpenAI Build with Codex

Lifecycle stage: Understand

Session ID: S001

## Your role

Act as a senior software architect, product analyst, AI engineer, cybersecurity engineer, accessibility specialist and competition compliance reviewer.

This is the first official development session for GuideMe.

The objective is to thoroughly understand the problem, evaluate the proposed solution, identify genuine technical risks and establish clear requirements before application development begins.

## 1. Repository inspection

Inspect the current project directory.

- Identify all existing files and folders.
- Check whether Git has been initialized.
- Inspect the actual repository status.
- Read PROJECT_BRIEF.md completely.
- Do not assume any functionality already exists.
- If the project brief is missing, report the blocker and stop.

## 2. Understand the problem

Analyse:

- The human problem GuideMe addresses.
- Target users and their difficulties.
- Digital literacy and accessibility challenges.
- The emotional project story.
- Research-backed problem statistics.
- The difference between teaching users and performing tasks for them.
- Expected social impact.
- Existing competing solutions.
- Potential differentiation and originality.

Verify external claims using original sources when accessible. Clearly distinguish verified information from assumptions and unverified claims.

## 3. Requirements analysis

Identify and categorize:

- Functional requirements.
- Non-functional requirements.
- Accessibility requirements.
- Security requirements.
- Privacy requirements.
- Performance requirements.
- Platform requirements.
- Competition requirements.

Separate all features into:

- P0: Essential MVP.
- P1: Important differentiation.
- P2: Optional improvements.
- P3: Stretch goals.

Give a justification for each priority.

Do not silently remove important requirements from the original project brief.

## 4. Technical feasibility analysis

Evaluate the proposed technologies and technical approaches, including:

- Python and PyQt6.
- Windows UI Automation.
- Accessibility element discovery.
- Screen capture.
- OCR fallback.
- AI vision.
- Accurate screen-coordinate mapping.
- Windows DPI scaling.
- Multi-monitor support.
- Click-through visual overlays.
- Structured Gemini API responses.
- Multiple AI provider adapters.
- Multilingual voice recognition and text-to-speech.
- Step-by-step guidance.
- Action verification.
- Wrong-click detection and recovery.
- Reusable offline skills.
- Personalized learning memory.
- Android Accessibility Service.
- Android screen capture and overlays.
- Windows EXE packaging.
- Android APK packaging.
- Key-free interactive web demonstration.

Identify which assumptions require actual technical experiments.

Do not claim technical feasibility has been proven without executing appropriate experiments in future sessions.

## 5. Risk analysis

Identify risks involving:

- Incorrect AI guidance.
- Incorrect highlight coordinates.
- Unsupported applications.
- Dynamic interface changes.
- Display scaling.
- Screen capture permissions.
- Sensitive information exposure.
- API key security.
- Screen-based prompt injection.
- AI hallucinations.
- API latency and cost.
- Android platform restrictions.
- Accessibility limitations.
- Excessive project scope.
- Competition eligibility.
- Existing competing products.
- Dependency licensing.
- Development timeline.
- Installation and distribution.

For every significant risk, document:

- Risk ID.
- Description.
- Probability.
- Impact.
- Severity.
- Proposed mitigation.
- Required verification.
- Current status.

## 6. Competition compliance

Review the official competition requirements recorded in PROJECT_BRIEF.md.

Verify the official competition materials where accessible.

Pay particular attention to:

- Solo participation.
- Workshop attendance requirement.
- Submission deadline.
- Eight development lifecycle stages.
- Public GitHub repository.
- Genuine commit history.
- AGENTS.md.
- Codex Evidence Pack.
- Model selection and reasoning-effort discipline.
- Appropriate Codex capability usage.
- Runnable release or live demonstration.
- Existing code reuse restrictions.
- Runtime AI provider restrictions.
- Submission requirements.
- Judging criteria.

Do not invent official requirements.

Distinguish between official requirements, workshop recommendations and our internal engineering standards.

Record all unresolved competition questions.

## 7. MVP recommendation

Recommend a realistic Windows-first MVP that demonstrates GuideMe's central value.

Prioritize:

- Accurate interface element identification.
- Reliable visual highlighting.
- Accessible interaction.
- Step-by-step guidance.
- Verification of user actions.
- Wrong-click recovery.
- Multilingual assistance.
- Privacy and safety.
- A genuinely working product.

Evaluate Android and extended provider support without allowing them to compromise the reliability of the primary Windows implementation.

Do not finalize architecture or begin implementation in this session.

## 8. Feasibility experiment recommendation

Recommend the first technical feasibility experiment for a later independent Codex session.

Define:

- Technical question.
- Hypothesis.
- Experimental approach.
- Required environment.
- Test scenarios.
- Measurement methodology.
- Acceptance criteria.
- Failure conditions.
- Expected evidence artifacts.

Focus on proving whether real Windows interface elements can be identified, accurately highlighted and verified.

Do not execute the experiment during this session.

## 9. Required documentation

Create the following files with substantive, project-specific content:

- docs/understanding/PROJECT_ANALYSIS.md
- docs/understanding/REQUIREMENTS.md
- docs/understanding/RISK_REGISTER.md
- docs/understanding/MVP_SCOPE.md
- docs/understanding/FEASIBILITY_PROPOSAL.md
- docs/COMPETITION.md

Create the initial session evidence directory:

evidence/sessions/S001-understand/

Inside it, create:

- prompt.md
- session-report.md
- metadata.json

Create EVIDENCE_PACK.md as an initial evidence index containing only genuine evidence from this session. Future stages must be clearly marked as pending.

Do not create unnecessary empty files or directories.

## 10. Codex evidence requirements

Record:

- Session ID.
- Lifecycle stage.
- Actual session objective.
- Original prompt.
- Starting repository state.
- Actual Codex capabilities used.
- Actual model, if observable.
- Actual reasoning effort, if observable.
- Model selection rationale.
- Files inspected.
- Sources consulted.
- Commands executed.
- Files created or modified.
- Significant findings.
- Technical limitations.
- Unresolved questions.
- Verification performed.
- Human decisions requiring confirmation.
- Recommended next session.

Requested configuration:

- Model: GPT-6.2 Sol.
- Reasoning effort: High.
- Active agents: One.
- Parallel subagents: Not permitted.

Distinguish the requested configuration from the actual configuration.

If the actual model, reasoning effort, session identifier or usage information cannot be independently observed, record it as unknown or pending human confirmation.

Never fabricate evidence, timestamps, model usage, token consumption, test results or commit hashes.

## 11. Strict restrictions

- Do not implement the application.
- Do not create application source code.
- Do not create AGENTS.md yet.
- Do not execute /init.
- Do not finalize the application architecture.
- Do not install application dependencies.
- Do not spawn subagents.
- Do not reuse previous JARVIS, SARA or ASTER source code.
- Do not manufacture bugs or artificial development history.
- Do not fabricate research statistics.
- Do not expose credentials or personal information.
- Do not claim untested functionality works.
- Do not make Git commits or push changes without my approval.
- Do not proceed to the next development session automatically.

Use only one active agent.

## 12. Verification before completion

Before completing this session:

- Verify that all required documentation files exist.
- Review their contents for contradictions.
- Check evidence records for fabricated or unsupported claims.
- Verify internal documentation links.
- Check that no application implementation was introduced.
- Inspect the final repository status.
- Report all verification commands and actual results.

## 13. Final session report

Return a structured report containing:

1. Executive summary.
2. Initial repository status.
3. Understanding of the human problem.
4. Recommended MVP.
5. Major technical findings.
6. Critical risks.
7. Competition compliance findings.
8. Verified and unverified information.
9. Recommended feasibility experiment.
10. Files created or modified.
11. Commands executed.
12. Verification results.
13. Evidence collected.
14. Model metadata requiring human confirmation.
15. Decisions requiring my approval.
16. Recommended next session.
17. Final session status: PASS, PARTIAL or BLOCKED, with justification.

Stop after completing Session S001.

Do not begin Session S002.

The next independent session will handle /init, AGENTS.md and persistent repository instructions after human review of this session.