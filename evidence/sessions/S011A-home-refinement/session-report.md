# S011A · Ticket 034 Home visual refinement

**Supervisor checks passed; operator approval pending.** The supervisor independently reran both offline headless check suites, verified recorded artifact hashes and checked the changed files for local paths and known credential signatures. The operator approved the interaction and accessibility principles and requested a bounded visual refinement of Home. The requested and observed setting was Sol Medium, confirmed as `gpt-6.2-sol` and `medium` in Codex desktop chat metadata. The clean starting branch was `feature/local-development-batch` at `63933ce4d3f5a52ea3a2de9d36578ccd596ec64c`.

Open the [offline v2 prototype](../../../docs/design/ticket-034/guide-me-review-v2.html). The green header places window access, guide language and Settings together. Home centers the mic and its visible demo label above the labeled request field, then gives a full-width row to the three planned verified lessons. Find a document and Find Bluetooth show availability text as informational cards. Make text bigger links to the existing simulated permission and guidance flow. On Home, the intended tab sequence is Guide language → Settings → Use voice → text request → Find help → Open simulated preview. The [v1 prototype](../../../docs/design/ticket-034/guide-me-review.html) and [interaction spec](../../../docs/design/ticket-034/review-spec.md) remain the prior review record.

## v1 regression

Run `node evidence/sessions/S011A-home-refinement/check-home-v2.cjs` at the repository root. It runs the original checker against the original artifact and repeats its behavioral, layout, focus and contrast assertions against v2, with Home order and the sample-action label adjusted. Both passed in headless Edge. Each version passed 156 layout combinations across 13 scenes, three languages, two text sizes and two viewports, plus 110 simulated state/focus/status checks. [Checker](check-home-v2.cjs) · [Test transcript](tests.txt)

## v2 Home checks

All 12 Home language, text-size and viewport combinations passed card count, labels, controls, alignment and contrast checks. The standard desktop layout presented three cards on one row in all three languages. The lowest card edge was 786 CSS px in the 807 CSS px viewport. Checked Home text contrast was at least 6.30:1, and the microphone glyph measured 9.40:1. The 496 CSS px viewport passed without horizontal clipping at both text sizes.

## Evidence integrity

`git diff --check` and `git diff --cached --check` passed. `git status --short --branch --untracked-files=all` showed only the authorized review and evidence files, and `git rev-parse HEAD` matched the starting commit. A Python check validated the manifest schema and references, both model records, all nine recorded hashes including the original v1 assets, and local links and whitespace in the new files.

## Review decision

Approve the v2 Home hierarchy and lesson labeling for the Ticket 006 design prerequisite, or request changes. Visual inspection, physical keyboard traversal, Narrator and fluent-language review remain pending. Ticket 006 still requires operator approval and implementation authorization. Tickets 002 and 021 remain release gates.
