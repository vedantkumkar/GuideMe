# TICKET-002 — Complete native Windows qualification

**Mandatory before release under the S004G gate.** Complete the outstanding Ticket 001 baseline smoke evidence and qualify the supported overlay behavior. Ticket 021 retains the broader qualification matrix. Release requires both gates for the declared support scope. [Smoke criteria](TICKET-001-WINDOWS-FEASIBILITY.md)

- Record exact Windows and app builds, locale, monitor layout, DPI and source revision. Freeze semantic locators and fixture paths before scoring. Validate the practice folder and Accessibility navigation, including compact Settings limitations. Retain failures and identify unsupported configurations.
- Run two independent resets each for Documents, practice folder, Accessibility and Text size. Label clean references independently and compare them to paired painted frames using the ticket's physical-pixel IoU and edge limits. Record observed paint and disappearance separately from API acknowledgments. Keep capture controls outside the scored area.
- Run direct and known wrong-branch recovery workflows in Explorer and Settings. Exercise mouse and keyboard delivery, focus ownership and fresh endpoint verification without changing Settings values.
- Measure discovery, renewals and visible interruptions, paint, verification and stale dismissal. Report sample counts, p50/p95/max and timeout counts. Compare against the parent ticket thresholds and retain numerical misses.
- Exercise foreground loss, occlusion, hidden and ambiguous targets, unchanged and unsupported states, stale geometry, move and resize, withheld and revoked consent, cancellation and delayed observation. Report native and synthetic coverage separately. Stop on a wrong highlight, false advance, theft of focus, intercepted input or continued observation after revocation.

Baseline exit requires 8/8 correct identities and independently aligned outlines, 4/4 verified workflows including both recoveries, and no unsafe outcomes. Attach original logs, independent geometry labels and the retest results before requesting review.
