# SESSION S003A — ARCHITECTURE AND EXECUTION PLANNING

## 1. Session configuration

Project: GuideMe

Workspace: <GuideMe-repo>

Competition: GeeksforGeeks × OpenAI Build with Codex

Session: S003A

Official lifecycle stage: Plan

Requested model: GPT-6.2 Astra

Requested reasoning effort: High

Mode: Plan

Active agents: One

Parallel subagents: Prohibited

Previous milestones:

- S001 — Understand: Completed and reviewed.
- S002 — Repository initialization: Completed and reviewed.
- Initial Git baseline commit: Completed by the human operator.

## 2. Your role and objective

Act as a senior software architect, AI engineer, Windows application engineer, cybersecurity architect, accessibility specialist, QA engineer and competition development strategist.

Create a technically rigorous, realistic, dependency-aware architecture and execution plan for GuideMe.

The objective is to determine exactly how the product should be built, tested, secured, documented, released and automated.

Remain in Plan mode throughout this session.

Do not implement the application or modify repository files.

The approved plan will be written into the repository during S003B after human review.

## 3. Recover project context

Read and understand:

- AGENTS.md
- PROJECT_BRIEF.md
- .agent/CONTEXT.md
- .agent/PLANS.md
- docs/DECISIONS.md
- docs/DEVELOPMENT_WORKFLOW.md
- docs/COMPETITION.md
- docs/RESEARCH.md
- All documents inside docs/understanding/
- EVIDENCE_PACK.md
- evidence/manifest.json
- evidence/schema.json
- evidence/model-usage.jsonl
- S001 and S002 session reports and metadata.

Inspect:

- Actual repository structure.
- Git status.
- Git commit history.
- Current branch.
- Existing evidence integrity.
- Completed and pending development stages.

Verify that the initial Git baseline commit exists.

Identify any contradictions, missing requirements, incomplete decisions or unresolved blockers.

Do not assume previous session claims have been independently proven.

## 4. Product vision and approved boundaries

GuideMe is an AI-powered, screen-aware digital tutor designed to help people with limited digital literacy become digitally independent.

Its primary purpose is teaching users how to perform tasks themselves, rather than automatically performing everything for them.

Preserve the following approved priorities:

- Windows-first development.
- Real contextual screen understanding.
- Accurate visual screen highlighting.
- Step-by-step instructions.
- Natural voice interaction.
- Independent action verification.
- Wrong-click detection and recovery.
- Gemini as the first runtime AI provider.
- English, Hindi and Marathi support.
- Accessible user interface.
- Reusable verified offline skills.
- Privacy and security controls.
- Key-free interactive judge demonstration.
- Runnable Windows release.

Personalized learning memory and progressive independence remain important differentiating features.

Android and extended AI provider support remain conditional on Windows reliability and available development time.

The two controlled Windows tasks proposed in S001 are initial feasibility experiments, not the complete final product.

The final product must demonstrate genuine AI-powered contextual guidance, not merely hardcoded tutorials or prerecorded responses.

Do not silently remove approved requirements.

## 5. Technology and architecture evaluation

Evaluate suitable approaches for:

- Python desktop application architecture.
- PyQt6 versus PySide6.
- Windows UI Automation.
- Accessibility element discovery.
- Screen capture.
- Local OCR.
- AI vision.
- Transparent click-through overlays.
- Physical and logical coordinate transformations.
- Windows DPI scaling.
- Multi-monitor support.
- Structured AI planning.
- AI provider abstraction.
- Speech recognition.
- Text-to-speech.
- Guidance state machine.
- Workflow verification.
- Wrong-click recovery.
- Reusable skills.
- Local learning memory.
- Secure credential storage.
- Android integration.
- Browser-based practice demonstration.
- Windows application packaging.
- Release automation.

For significant architecture decisions, include:

- Available alternatives.
- Advantages and disadvantages.
- Technical feasibility.
- Development complexity.
- Performance considerations.
- Security and privacy implications.
- Licensing implications.
- Testing requirements.
- Recommended option.
- Reason for selection.
- Conditions that would invalidate the decision.

Verify current technical documentation when accessible.

Pay particular attention to PyQt6 and PySide6 licensing and redistribution obligations.

Do not introduce unnecessary microservices, dependencies, databases or architectural abstractions.

Prefer the simplest architecture that meets the actual product requirements.

## 6. System architecture

Design appropriate component boundaries for:

1. Accessible user interface.
2. Application session manager.
3. Consent and permission manager.
4. Voice and text interaction.
5. Screen context acquisition.
6. Accessibility element discovery.
7. OCR and vision fallback.
8. AI provider adapters.
9. Intent understanding.
10. Skill retrieval.
11. Guidance planning.
12. Target validation.
13. Coordinate transformation.
14. Visual overlay.
15. Guidance state machine.
16. User action verification.
17. Wrong-click recovery.
18. Learning memory.
19. Security and privacy policy.
20. Local storage.
21. Diagnostics.

For each component, specify:

- Responsibility.
- Inputs.
- Outputs.
- Dependencies.
- Trust boundaries.
- Failure handling.
- Testability.
- Implementation priority.

Produce proposed architecture, data-flow and guidance-state diagrams using Mermaid where appropriate.

Clearly distinguish proposed components from implemented components.

No application functionality currently exists unless repository inspection proves otherwise.

## 7. Accurate screen understanding and visual guidance

This is the most technically important part of GuideMe.

Design a hybrid guidance architecture following this principle:

- AI determines WHAT the user should do.
- Accessibility APIs determine WHERE the relevant interface element is.
- Verified skills determine HOW supported tasks are performed.
- The verification engine determines WHETHER the expected action succeeded.

Proposed screen understanding priority:

1. Windows UI Automation or platform accessibility APIs.
2. Supported browser DOM information.
3. Local OCR.
4. AI vision when necessary.

Explain how GuideMe will:

- Identify the currently active application.
- Identify the correct window.
- Discover relevant interface elements.
- Establish stable element identity.
- Obtain valid bounding rectangles.
- Convert physical and logical coordinates.
- Handle display scaling.
- Handle multiple monitors.
- Detect window movement and resizing.
- Detect stale screen context.
- Validate target visibility.
- Prevent outdated overlays.
- Avoid highlighting incorrect controls.
- Detect expected user actions.
- Verify resulting application state.
- Detect unexpected user actions.
- Recover from known mistakes.
- Stop safely when uncertainty is excessive.

AI-generated coordinates must not be trusted without independent validation.

Never allow unrestricted execution of arbitrary AI-generated commands.

Define realistic compatibility boundaries and graceful failure behavior.

## 8. Guidance state machine

Design a deterministic guidance state machine supporting:

- Idle.
- User intent acquisition.
- Screen context acquisition.
- Task planning.
- Target identification.
- Target validation.
- Instruction presentation.
- Waiting for user action.
- Action verification.
- Successful step completion.
- Unexpected action detection.
- Recovery.
- Repeat instruction.
- Pause.
- Resume.
- Cancellation.
- Task completion.
- Safe failure.

Explain:

- State transitions.
- Transition conditions.
- Timeout behavior.
- Invalid transitions.
- Recovery limits.
- Cancellation behavior.
- Stale-context handling.
- Safety checks.
- Testability.

The application must never automatically advance a guidance step merely because the AI claims the task succeeded.

## 9. Structured contracts

Propose versioned data contracts for:

- Screen context.
- Interface elements.
- User intent.
- Guidance plans.
- Guidance steps.
- Target references.
- Bounding rectangles.
- Verification rules.
- Guidance state.
- Recovery instructions.
- AI provider responses.
- Skill definitions.
- Learning records.
- Safety decisions.

Define:

- Required fields.
- Optional fields.
- Validation rules.
- Error handling.
- Version compatibility.
- Privacy considerations.
- Trust boundaries.

Explain how Windows Python implementations, future Android Kotlin implementations and the browser demonstration may share compatible specifications without unnecessary cross-platform complexity.

Keep all contracts provisional until technical feasibility is established.

## 10. AI provider architecture

Design a modular Bring Your Own Key provider architecture.

Gemini is the first planned runtime provider.

Future providers may include:

- OpenAI.
- Anthropic.
- OpenRouter.
- Ollama.
- Compatible custom endpoints.

Define:

- Provider capabilities.
- Text support.
- Vision support.
- Structured output support.
- Authentication.
- Secure API key storage.
- Timeouts.
- Rate-limit handling.
- Retry boundaries.
- Error handling.
- Usage tracking.
- API cost controls.
- Capability detection.
- Response validation.
- Privacy-conscious screen processing.
- Offline behavior.
- Unsupported capability handling.

Do not assume every AI provider supports the same features.

Do not require paid API access for deterministic lessons or judge demonstrations.

Distinguish Codex development models from GuideMe's runtime AI providers.

Do not promise compatibility with providers that have not been tested.

## 11. Voice and accessibility architecture

Design natural multilingual interaction for:

- English.
- Hindi.
- Marathi.

Evaluate suitable approaches for:

- Speech recognition.
- Text-to-speech.
- Language detection.
- Adjustable speaking speed.
- Repeatable instructions.
- Text alternatives.
- Handling unclear speech.
- Offline availability.

The interface must prioritize elderly and digitally inexperienced users.

Include:

- Large interaction targets.
- Readable typography.
- High contrast.
- Keyboard navigation.
- Screen-reader compatibility.
- Simple navigation.
- Reduced animation.
- Clear error messages.
- Easy pause and stop controls.
- Minimal technical terminology.

Do not claim accessibility compliance before actual testing.

## 12. Security and privacy architecture

Develop a practical threat model covering:

- Sensitive screen content.
- Unauthorized screen capture.
- Passwords and OTP exposure.
- Financial information exposure.
- Screen-based prompt injection.
- AI hallucinations.
- Malformed AI outputs.
- Malicious skill definitions.
- API credential exposure.
- Unauthorized automation.
- Local data exposure.
- Incorrect visual guidance.
- Stale screen information.
- Dependency supply-chain risks.

Define appropriate protections:

- Explicit user consent.
- Visible capture indicators.
- Data minimization.
- Sensitive-content handling.
- Secure credential storage.
- Safe logging.
- Local processing where appropriate.
- Input and output validation.
- Restricted automation.
- Immediate cancellation.
- Safe failure conditions.

Never propose bypassing operating system security restrictions.

## 13. Development roadmap and individual tickets

Create a dependency-aware development roadmap.

Divide significant work into independently scoped Codex tickets.

Every ticket must define:

- Ticket ID.
- Title.
- Objective.
- Official lifecycle mapping.
- Starting conditions.
- Dependencies.
- Scope.
- Out-of-scope boundaries.
- Implementation requirements.
- Acceptance criteria.
- Verification procedures.
- Evidence requirements.
- Risks.
- Completion gate.
- Recommended Codex model.
- Recommended reasoning effort.
- Recommended mode.
- Model selection rationale.

Include tickets for:

- Native Windows technical feasibility.
- Visual overlay feasibility.
- Gemini integration feasibility.
- Application foundation.
- Accessible home interface.
- Screen understanding.
- Accurate visual guidance.
- Deterministic guidance engine.
- Action verification.
- Wrong-click recovery.
- AI integration.
- Multilingual voice interaction.
- Reusable offline skills.
- Privacy controls.
- Secure configuration.
- Learning memory.
- Progressive independence.
- Key-free browser demonstration.
- Android feasibility and implementation if approved.
- Integration testing.
- Regression testing.
- Security testing.
- Accessibility testing.
- Independent code review.
- Documentation.
- Release packaging.
- CI/CD.
- Evidence validation.
- Final competition audit.

Identify:

- Critical development path.
- Dependencies between tickets.
- Mandatory release milestones.
- Optional feature gates.
- Scope reduction strategy.
- Conditions for proceeding to Android development.

Do not generate excessively large implementation tickets.

Each significant ticket should be suitable for an independent Codex session.

## 14. Official lifecycle mapping

Use the organizer-reported official lifecycle:

1. Understand.
2. Plan.
3. Build.
4. Test.
5. Review.
6. Document.
7. Ship.
8. Automate.

Maintain source provenance and verification status.

Debugging must be demonstrated within relevant lifecycle stages rather than falsely represented as a separate official stage.

Map meaningful development activities and evidence artifacts to each stage.

Ensure complete coverage of the competition rubric:

- Lifecycle coverage and depth: 30 marks.
- Codex capability use and fit: 25 marks.
- Model and reasoning-effort discipline: 20 marks.
- Working result and engineering craft: 15 marks.
- Problem worth solving and originality: 10 marks.

Do not invent unofficial judging requirements.

Do not use unnecessary Codex capabilities merely to increase the apparent quantity of evidence.

## 15. Codex model and reasoning strategy

The human operator has confirmed access to all available Codex models.

Use suitable models based on actual task requirements.

Candidate models include:

- GPT-6.2 Astra for complex architecture, difficult engineering and security-sensitive reasoning.
- GPT-6.2 Sol for general development, implementation, integration and testing.
- GPT-6.1 Terra for suitable visual or computer-interaction tasks.
- GPT-6 Luna for bounded mechanical edits and routine documentation.

Verify current official model recommendations when accessible.

Do not invent model capabilities or unsupported reasoning configurations.

Use reasoning effort appropriately:

- Low for bounded, straightforward work.
- Medium for routine implementation and testing.
- High for complex architecture, difficult implementation and security-sensitive work.
- Extra High or Max only when supported and technically justified.

For every proposed ticket, explain why the selected model and reasoning effort are appropriate.

Do not automatically assign the strongest model to every task.

Do not switch models merely to demonstrate variety.

Record requested and actual configurations separately.

Preserve one active agent by default.

## 16. First technical feasibility experiment

Refine the S001 feasibility proposal into a practical S004 ticket.

Start with a small native Windows smoke test before attempting the complete qualification matrix.

Define:

- Technical question.
- Hypothesis.
- Required environment.
- Windows version and interface language.
- Test applications.
- Target controls.
- Element discovery procedure.
- Coordinate ground truth.
- DPI scaling tests.
- Visibility checks.
- Overlay positioning.
- Click-through behavior.
- Window movement and resizing.
- State verification.
- Critical negative scenarios.
- Measurement procedures.
- Evidence artifacts.
- Acceptance criteria.
- Failure conditions.
- Stop conditions.

Review the previously proposed qualification targets:

- 120 target identification and placement attempts.
- 40 complete workflow attempts.
- 40 critical negative trials.
- At least 118 out of 120 correct identifications and placements.
- At least 38 out of 40 successful workflows.
- Zero unsafe wrong-target highlights.
- Zero false advances in critical negative trials.
- Zero unintended input interceptions in tested scenarios.

These are proposed targets, not achieved results.

Revise them only when justified by a stronger experimental methodology.

Do not assume all physical monitor configurations are available.

Do not execute the experiment during S003A.

## 17. Testing and benchmarking strategy

Plan:

- Unit tests.
- Integration tests.
- End-to-end tests.
- Regression tests.
- AI response validation tests.
- Coordinate accuracy tests.
- Failure-handling tests.
- Security tests.
- Accessibility tests.
- Performance benchmarks.
- Consenting user validation.

Distinguish:

- Automated tests.
- Native Windows integration tests.
- Physical display tests.
- Human usability tests.
- Mock-based tests.
- Genuine live AI tests.

Define reproducible measurement procedures for:

- Element identification accuracy.
- Highlight placement accuracy.
- Task completion.
- Wrong-click recovery.
- Response latency.
- CPU usage.
- RAM usage.
- API requests per task.
- API cost.
- Incorrect guidance.
- Independent task repetition.

Do not equate mocked test success with verified native functionality.

Never fabricate benchmark results.

## 18. Release and automation strategy

Plan the eventual delivery of:

- Public GitHub repository.
- Windows installer or runnable EXE release.
- Key-free browser demonstration.
- Android APK if successfully qualified.
- Installation instructions.
- User guide.
- Release notes.
- SHA-256 checksums.
- Versioned releases.
- Human-readable Evidence Pack.
- Machine-readable evidence.
- Automated evidence validation.
- GitHub Actions CI/CD.
- Demonstration video.
- Final competition submission checklist.

Evaluate dependency licensing, signing, packaging and distribution requirements.

Define a repository-level .gitattributes policy that maintains consistent text line endings without invalidating byte-exact historical evidence snapshots.

Account for the local Git core.autocrlf configuration.

Do not create workflows, installers or repository files during this Plan mode session.

## 19. Planning artifacts for S003B

Prepare proposed content and structure for:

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

Identify necessary updates to:

- AGENTS.md
- .agent/CONTEXT.md
- docs/DECISIONS.md
- EVIDENCE_PACK.md
- evidence/manifest.json
- evidence/model-usage.jsonl

These artifacts will be saved only after human approval in S003B.

Do not create unnecessary empty files or directories.

## 20. Codex Evidence Pack requirements

Prepare an evidence summary covering:

- Original session prompt.
- Requested model.
- Requested reasoning effort.
- Actual observable model and reasoning effort.
- Plan mode usage.
- Repository inspection.
- Initial Git commit reference.
- Architecture alternatives.
- Technical trade-offs.
- Proposed decisions.
- Proposed ticket roadmap.
- Human review requirements.
- Unresolved assumptions.
- Sources consulted.
- Verification limitations.

Preserve historical S001 and S002 evidence.

Do not fabricate actual model information, reasoning settings, token usage, session identifiers, commands, results, timestamps or commit hashes.

If metadata is unavailable, mark it unknown or pending human confirmation.

Structural evidence validation does not establish that every claim is true.

## 21. Strict restrictions

- Remain in Plan mode.
- Do not modify repository files.
- Do not implement application features.
- Do not install dependencies.
- Do not execute technical feasibility experiments.
- Do not spawn subagents.
- Do not commit or push changes.
- Do not overwrite historical evidence.
- Do not fabricate evidence.
- Do not reuse previous JARVIS, SARA or ASTER source code.
- Do not claim proposed components already work.
- Do not silently remove approved requirements.
- Do not proceed to S004.
- Do not automatically start implementation after presenting the plan.

## 22. Required final report

Return a comprehensive but actionable planning report containing:

1. Executive architecture recommendation.
2. Repository and Git baseline verification.
3. Recommended technology stack.
4. Architecture alternatives and trade-offs.
5. System architecture and component boundaries.
6. Screen understanding and visual guidance algorithm.
7. Guidance state machine.
8. Proposed structured contracts.
9. AI provider architecture.
10. Voice and accessibility architecture.
11. Security and privacy threat model.
12. Dependency-aware development roadmap.
13. Individual development tickets.
14. Critical development path.
15. Official lifecycle mapping.
16. Model and reasoning-effort strategy.
17. Testing and benchmarking strategy.
18. Release and automation strategy.
19. Detailed S004 feasibility ticket.
20. Proposed documentation changes.
21. Evidence collection summary.
22. Major risks and unresolved decisions.
23. Human approvals required.
24. Recommended next action.

Stop after presenting the complete plan.

Do not write the planning artifacts or begin implementation until the human operator explicitly approves the architecture.

S003B will save and verify the approved planning artifacts in Agent mode.

S004 will begin the first technical feasibility experiment in a separate Codex session.