# GuideMe Windows design review

**Ticket 034 · S011 · Operator decision pending**

Open the [offline review prototype](guide-me-review.html) in a local browser. Start at Home, choose a guide language, and try the practice task or voice route. Use the review toolbar to inspect a wrong turn, an unconfirmed page, or a verified result. The toolbar belongs to the review package. The sample represents a Windows Settings window in en-US.

**Decision requested.** Approve a persistent written instruction, separate window permission, and plainly labeled Pause and Stop controls as the design direction for Ticket 006, or request changes. Review whether a learner can distinguish Pause from Stop and understand what they are allowing without help. Record the operator’s decision before final UI work.

## Visual system

Use Segoe UI for English and Nirmala UI with Mangal fallback for Devanagari. Use 18 px body text at the default browser setting, comfortable line spacing and a single column that wraps at larger sizes. Paper, white and deep green establish hierarchy. Amber accompanies written warnings. Black on white is available as a high-contrast preference, and Windows contrast themes should retain their system focus highlight. Controls have a minimum 48 × 48 CSS px hit area in the prototype and an outlined focus state. Carry the size intent to Windows logical pixels. Keep exit actions in normal document flow and close to the instruction. At 200% text, stack actions, wrap labels and allow vertical scrolling.

The written instruction remains visible during speech. Repeat uses the same sentence and the learner’s selected pace. Keep the native outline stationary, click-through and supplemental. Show it only for a current, verified, actionable target. Hide it when the target becomes stale, permission ends or the window changes. The text route names where to go and the exact Windows control label. Localized guidance may contain English control labels on an en-US Windows fixture, with those spans language-tagged for assistive technology. Review all three copy sets with fluent speakers and qualify Windows interface locales independently.

## State and focus

| State | Learner action and focus |
| --- | --- |
| Home and text | Practice task → Use voice → labeled text field → Find help → Guide language → Settings. Enter submits the text field. A request the mock cannot match keeps the text and returns focus to that field with a linked hint. |
| Voice | Move focus to the permission heading. Tab to the one-request grant or Type instead. Denial and Escape return to typing. The simulated voice action opens an editable transcript and turns simulated microphone access off. Speech permission and screen permission are independent. |
| Window permission | Focus the heading, then the scoped grant and Keep access off. Denial or Escape returns focus to typing. The production grant applies to the chosen window and current lesson. Window observation, microphone, screenshots and cloud audio start off. Optional capture and cloud transfer require separate explicit consent when implemented. |
| Guidance and pause | Focus the instruction heading on entry in the preview. Tab to Repeat instruction → Pause → Stop lesson. In Windows, preserve learner focus when observed states update. Announce significant passive updates politely and keep names, roles and state exposed through the platform accessibility tree. Escape pauses in the GuideMe surface. Pause ends window access. Resume asks again and requires reacquisition before guidance. |
| Wrong turn or error | A known wrong page offers one verified return instruction, with at most two recovery offers per step. Require fresh confirmation of the return and reacquire the original target. Unknown state or exhausted recovery pauses and clears the outline. Put Retry and Stop next to the reason. Retry requires permission and a fresh check. |
| Stop and completion | Stop ends the lesson and clears its access immediately. Focus the confirmation heading after an explicit stop and offer Back to home. Completion requires an independent, fresh postcondition. The toolbar can sample both outcomes without access to Windows. |
| Settings and family | Text size → Contrast → Speaking pace → Back to home → Family setup. Back restores focus to its launcher. Family setup is a separate, opt-in destination for optional online configuration with someone the learner trusts. Opening it grants nothing. |

Preview buttons use visible labels as accessible names. Form controls use associated visible labels. New preview states focus their heading or the relevant input. Repeat writes the equivalent instruction to a polite live region. Status and errors have visible words. Motion stays off throughout.

## Review walkthrough

1. Use the keyboard to deny microphone and window access, get back to typing, then start the sample lesson. Check that the named scope and on/off status make sense.
2. Repeat the instruction, pause, resume through permission, and stop. Use the toolbar to sample known and unknown wrong turns. Confirm the learner can tell which step is theirs to do.
3. Set text to 200% and try high contrast. Return Home with Tab and Enter. Change to Hindi and Marathi and inspect the long permission and recovery strings alongside the matching window labels.
4. Before final approval, review rendered wrapping and focus visibility with keyboard and Narrator, test announcements, and have fluent reviewers check meaning and pronunciation. Ticket 006 still needs native accessibility verification. Tickets 002 and 021 remain release gates.
