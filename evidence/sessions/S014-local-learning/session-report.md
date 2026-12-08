# S014 · Ticket 018 local learning data

Implemented on the clean `feature/local-development-batch` baseline `bd81fa1f223e36ea3dcaf5a622740b8f7118f25a`. [Roadmap](../../../docs/ROADMAP.md) · [LearningRecord contract](../../../docs/ARCHITECTURE.md#provisional-versioned-contracts) · [Delegation](prompt.md)

- Saving starts off. Settings describes what is saved and offers explicit opt-in for the current language, text scale and contrast. Changes to those three settings persist after opt-in. Turning saving off atomically clears the saved preferences and history while current display settings continue for the session. Reset restores defaults, clears history and keeps saving on. Delete history preserves preferences.
- Version 1 JSON accepts exact keys, canonical calendar dates, three assistance values, the completed outcome, and an exact reviewed skill ID and version. The store keeps the latest 30 summaries within an 8 KiB snapshot. The production catalog is empty. The typed completed-run entry point is ready for a verified controller. The history view is empty in the current build.
- The Windows entry point uses the per-user local application data location. One process holds a nonblocking OS lock. A competing instance runs with session-only defaults. A staged write is flushed before replacement. On restart the writer discards stale staging data. A failed replacement leaves the previous snapshot in effect. Corrupt, unknown-version and disabled snapshots start with saving off. Explicit opt-in can replace an unreadable snapshot.
- Settings uses the frozen S012B palette, fonts and native controls. An accessible scroll area and keyboard focus handling keep controls reachable at enlarged text. English, Hindi and Marathi share the same interactions. Window and microphone consent remain governed by the existing session.

## Verification

Seven storage checks passed on isolated profiles. They exercised opt-in and reopen, rejection of arbitrary content and unknown schema, bounded appended history, delete/reset/opt-out across reopen, denied replacement, abrupt child exit before replacement, and a two-process writer race. A synthetic request submitted through Home did not appear in JSON or session diagnostics.

Seven Windows Qt tests passed, including 24 Settings layout combinations across three languages, two sizes, two text scales and two contrast settings. Owned widget renders were compared with S012B’s palette, controls and typography. The offscreen suite with owned Win32 fixtures passed 97 of 101 checks with four expected skips. Native Qt covered the two font/layout skips. Two opt-in credential-vault checks remained outside this ticket. Source smoke exited successfully. [Commands and results](tests.txt) · [Metadata and hashes](metadata.json)

The initial native Qt suite failed 18 layout combinations because keyboard focus could leave the visible viewport and two 200% labels overflowed. The first correction shortened the controls and revealed focused widgets. Inspection of the passing build’s widget renders found the Qt scroll panel used its default gray. The second correction applied the approved canvas color and hid the history deletion control when history was empty. Final checks use the corrected build.

The interruption fixture verifies process loss before replacement. Physical power loss, forensic erasure and redirected profiles remain unqualified. The layout and keyboard checks are programmatic. Physical keyboard, Narrator and fluent review of the new copy remain unverified. All app data used disposable profiles, with zero production learning data accesses. The ignored `out/s014` renders contain only the app’s owned Settings widget with synthetic state.

## Review and next dependency

Dot reviews the local changes and evidence before the operator-authorized commit. Resume physical Ticket 002 with the operator. Passing Ticket 002 unlocks 008, which is required for 012. Ticket 021 remains a release gate. Tickets 003 and 014 remain subject to their provider and native prerequisites. [Native qualification](../../../docs/tickets/TICKET-002-NATIVE-QUALIFICATION.md) · [Roadmap](../../../docs/ROADMAP.md)
