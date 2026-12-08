# S012 · Ticket 006 native desktop Home

**Status** Partial. Native implementation and automated checks are ready for supervisor review. The operator checks are pending.

Started from clean `feature/local-development-batch` at `d5568baab4c15bbcb71e6395aa6c278fb844fe68`. The [V2 approval](v2-approval.md) authorizes implementation. The session used one agent with no subagents or graphical Computer Use. Codex desktop chat metadata reported `gpt-6.2-sol` at `medium`, matching the requested Sol Medium configuration. The bounded native widget and verification work used the existing dependencies.

## Implementation

- Native Home presents a centered microphone control with visible unavailable and microphone-off copy, a labeled text field, guide language, and three informational lesson cards with local vectors. The text field keeps the learner's input in the editor. Find help or Enter returns focus to that field and requests a Qt accessibility announcement of the current availability message.
- English, Hindi and Marathi cover Home and existing session status. Settings controls 100% or 200% text and an in-app high-contrast palette for the current app run. Wider windows show the lesson cards together. Narrow and enlarged layouts stack and scroll.
- Pause and Stop remain visible and use the existing trusted Session callbacks. Escape uses the existing Stop shortcut. When a session control loses availability while focused, focus moves to the next usable session control or the text field.
- Window status follows the existing Session. Home has no live request or lesson provider, so it presents no lesson instruction and Repeat is disabled. Tested Home actions do not select or grant access to a window, start a worker, capture audio or forward learner text. The approved preview artifacts are preserved.

## Verification

| Check | Result |
| --- | --- |
| Windows Qt UI | 4/4 automated tests passed. Qt accessible names, roles and disabled states covered three languages. Key events exercised traversal, Enter and Space, and reading settings. |
| Layout and font scaling | 18/18 combinations passed under the Windows Qt platform plugin at DPR 1.25. Three guide languages × 100% and 200% × 980 × 740, 496 × 620 and 340 × 350 logical pixels. At 980 × 740 and 100%, the full Home fit without scrolling in all three languages. |
| Product regressions | 73 passed and one native-font-only test was skipped in the offscreen suite. All eight owned Win32 fixtures passed. The skipped case passed in the Windows Qt checks above. The hung child test checked keyboard Pause and Stop, cancellation and focus transfer. |
| Measurement regressions | 7/7 passed. The native qualification harness was outside the implementation scope. |
| Source and package | Source smoke, local one-folder build and packaged smoke exited 0. |
| Physical keyboard, Narrator and fluent-language review | Pending. The [operator checklist](operator-checklist.md) records what remains. |

Font and layout probes corrected reflow and propagation at 200%. The modal focus check samples Qt focus after dispatch. Combining the native Qt platform plugin and the existing in-process opt-in UIA fixture profile caused a COM apartment conflict. The final commands exercise those profiles independently. Exact commands, results and the failed profile are in the [test transcript](tests.txt).

Ticket 006 stays open for human verification. Tickets 002 and 021 remain release gates.
