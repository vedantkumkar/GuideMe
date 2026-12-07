# GuideMe development workflow

## Tickets and review

Use a fresh Codex chat for each significant ticket. Start with the repository guide, current context, ticket, and actual workspace inspection. Use `/init` where supported for initialization and review its actual output. Establish a baseline before changing it. Confirm the acceptance criteria and scope, and write a proportional plan where needed. Use one active agent by default. Parallel delegation needs explicit human approval.

Implement one bounded change at a time. Verify from the real entry point and check failure paths relevant to the ticket. Review the final diff, collect evidence as work happens, and update the handoff. Bring new scope, architecture commitments, or unresolved failures to human review. Get approval before commits or pushes. End the assigned ticket with results and wait for human direction on the next ticket.

## Model and reasoning selection

Choose from models and settings available to the operator. Use a model that fits the task and justify its selection. Use Low for simple docs, formatting and bounded mechanical edits. Use Medium for routine implementation, repository configuration and well-defined tasks. Use High for complex architecture, debugging and security-sensitive work. Reserve Extra High for exceptional complexity that warrants escalation. Document the technical reason for any escalation. Keep model choice stable unless the work calls for a change.

Record the requested model and effort, the observed configuration, source of confirmation and rationale in session metadata and the model-usage log. Use null for unavailable observed values, platform identifiers and counters. Keep Codex development settings distinct from GuideMe runtime providers.

## Lifecycle and evidence

Prioritize original prompts, genuine session records, observable configuration, model rationale, actual tools and commands, local commit references, reproducible tests and benchmarks, and human decisions. Screenshots are optional. Publish only allowlisted metadata and reviewed excerpts. Keep raw session logs and credentials private. Reforecast after native and Gemini feasibility and reserve the final 20% of available time for qualification, fixes, documentation, packaging and submission.

Use the official order recorded in the [decisions log](DECISIONS.md). Include debugging under the relevant stage with the actual reproduction, diagnosis and verification. A ticket may support a stage without completing it. Obtain human review and tie completion claims to observed artifacts.

1. Capture the authorized prompt, baseline, actual tool use, model rationale, and scope in a session directory under `evidence/sessions/`.
2. Record commands, results, failures, measured denominators, limitations and real commit references when available. Retain native and simulated exercise context so reviewers can interpret results.
3. Save session metadata and the report, add the manifest entry and model-usage record, and update the [Evidence Pack](../EVIDENCE_PACK.md). Validate structured records and linked artifacts. Structural checks cannot authenticate the underlying claims.
4. Preserve historical originals, record corrections transparently, and review material for secrets and identifiable data before publication. Keep exact local snapshots private when publication needs a redacted copy.
