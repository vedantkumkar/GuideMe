# S011 · Ticket 034 accessible Windows design

**Review preparation complete. Operator approval pending.** The supervisor independently reran the local headless prototype checks, confirmed both viewports and all 156 layouts, verified five artifact hashes and ran a bounded privacy scan. This does not establish operator acceptance, physical keyboard traversal, Narrator behavior or fluent translation quality. The clean starting branch was `feature/local-development-batch` at `fab2cd5e2f2f3d74293a10c34c83ba98e1d6109a`. S011 used one agent and no graphical Computer Use. The delegation requested Sol Medium for a bounded design and verification task. S011 Codex desktop chat metadata confirmed `gpt-6.2-sol` with `medium` reasoning effort.

The [offline prototype](../../../docs/design/ticket-034/guide-me-review.html) covers 13 annotated states with English, Hindi and Marathi learner text. The [spec](../../../docs/design/ticket-034/review-spec.md) records the visual system, focus flows, consent defaults and approval decision. The sample uses the Text size route in an en-US Windows window and a written equivalent to the proposed native overlay. The review pathways are simulated, including the transcript, Windows postcondition and recovery states.

## Prototype verification

Run `node evidence/sessions/S011-accessible-design/check-prototype.cjs` from the repo root with Node and installed Microsoft Edge. The check used Node v24.12.0 and headless Edge 158.0.4370.61 with a local fixture in the ignored output directory. The resulting viewports were 1414 × 807 and 496 × 807 CSS px. [Checker](check-prototype.cjs) · [Transcript](tests.txt)

| Criterion | Result |
| --- | --- |
| Local artifact and state coverage | Pass. Restrictive content policy and zero resource links. All 13 states render in all three languages in both viewports. |
| Scalable layout and targets | Pass. 156 state, language, size and viewport combinations had no horizontal overflow. 408 control measurements cleared 48 × 48 CSS px. |
| Contrast | Pass. Eight text and eight boundary or focus pairs per theme. Standard minima 6.37:1 and 4.14:1. High contrast minima 21.00:1 and 10.67:1. |
| State, consent and focus | Pass for simulated transitions and programmatic focus. Each viewport checked 55 state/focus/status outcomes and three DOM control orders. Checks also exercised request validation, Repeat, text scaling and high-contrast selection. |
| Motion | The artifact has no transitions or animations and declares a reduced-motion rule. |
| Human review | Pending. Visual inspection, physical keyboard traversal, Windows contrast themes, Narrator announcements, fluent review of Hindi and Marathi copy and pronunciation, and usability with older learners remain unverified. |

Two targeted corrections followed verification. Edge’s requested window size differed from its viewport, so the checker records and validates the measured viewport. The narrow view then exposed toolbar overflow at 200% text, which the responsive toolbar width constraint resolved. Final rerun passed. Native accessibility, voice, observation, overlay and qualification remain in their assigned tickets.

## Evidence verification

`git status --short --branch --untracked-files=all` showed only the review artifacts and evidence record changes. `git diff --check` and `git diff --cached --check` passed. A Python check validated the manifest against the repository schema, session references, the matching S011 model record, five artifact hashes, local links and whitespace in all seven new files. `git rev-parse HEAD` still matched the authorized baseline.

Ask the operator to approve the written-instruction-first design, distinct window permission, and visible Pause and Stop, or request changes. Ticket 006 can proceed after approval and implementation authorization. Tickets 002 and 021 remain release gates.
