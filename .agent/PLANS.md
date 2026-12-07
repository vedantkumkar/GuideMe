# Execution plan conventions

Use a written plan when a ticket has dependent steps, uncertain platform behavior, or cross-cutting risk. Keep plans proportional to the change and link each to the ticket and relevant decisions.

1. **Objective and starting conditions.** Record the user outcome, current baseline, prerequisites, dependencies, environment, and evidence that already exists.
2. **Scope.** State allowed components, excluded work, assumptions, and changes that need a scope decision.
3. **Architecture and implementation.** Compare viable candidates when relevant. Describe interfaces, platform boundaries, sequencing, failure behavior, and privacy/accessibility implications. Mark untested assumptions.
4. **Acceptance and verification.** List observable criteria with pass/fail thresholds where applicable. Provide reproducible commands and manual scenarios. Label any command or dependency that still needs qualification.
5. **Risks and evidence.** Describe high-impact failures, safeguards, and criteria to stop or narrow scope. Identify actual artifacts to capture, privacy handling, and limitations to report.
6. **Completion and handoff.** Review changes and results against acceptance criteria. Update context and the Evidence Pack, record unresolved items and the suggested next ticket, then stop for human review.

Use the [ticket template](../docs/tickets/TEMPLATE.md) to make the plan executable. S003 owns the project execution plan.
