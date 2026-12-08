# GuideMe current context

## Status and baseline

- The operator confirmed S001 and S002 review and approved S003A with amendments. S003B persists the [approved plan](plans/S003-MASTER-PLAN.md). Build and Test began in S004. Later stages remain pending.
- S004 remains PARTIAL at the approved local checkpoint `51175e4148d9daa299ee2c9691216f7971b54926`. The [S004 report](../evidence/sessions/S004-windows-feasibility/session-report.md) records a compiled experimental harness, native fixture results and an unpassed physical gate.
- S005 implemented Ticket 004 from that clean baseline. Ticket 004 is complete after S005A review. The observation child abstains until a production adapter is available. [Acceptance results](../evidence/sessions/S005-product-foundation/session-report.md) · [Checkpoint review](../evidence/sessions/S005A-foundation-review/session-report.md)
- S006 implemented Ticket 005 from clean master `dbb14b41bddb2025578b1189b709401e8f75a503`. Consent, denial, revocation and redaction checks passed with synthetic inputs. The production shell starts with desktop observation off. Independent supervisor checks passed; the operator approved S006. Native qualification remains open. [S006 report](../evidence/sessions/S006-privacy-controls/session-report.md)
- S007 implemented Ticket 007 from clean master `3cba19b0f3472e47cf91088fd670767e7644e0af`. The cancellable worker resolves a consented Explorer or Settings identity and returns only a typed candidate or abstention. Owned Win32 fixture and synthetic regressions passed. Independent supervisor review passed: 41 tests, including six owned native fixtures, and both smoke checks. [S007 report](../evidence/sessions/S007-native-discovery/session-report.md)
- S008 implemented Ticket 009 from clean `feature/local-development-batch` at `1632fed92507ce0a5a4035a7a821c3288513c457`. The digest-pinned skill loader and pure reducer passed 12 focused tests, all 53 product tests, and source smoke. The fixture exercises the reducer without a live lesson or native predicate binding. Independent supervisor review passed with 53 tests, source smoke and evidence hashes. [S008 report](../evidence/sessions/S008-skill-loader/session-report.md)
- S009 implemented Ticket 010 from clean `feature/local-development-batch` at `7be9755130a6f29228c53a7da0b0cdd60f4eefb9`. Controlled Settings-like before/after pairs passed through the native worker and reducer. All 63 product tests and source smoke passed after one targeted correction. Explorer classification used controlled doubles. Independent supervisor review passed: 63 product tests, seven measurement tests and both smoke checks. [S009 report](../evidence/sessions/S009-postcondition/session-report.md)
- S010 implemented Ticket 011 from clean `feature/local-development-batch` at `6d92bfb5d96ba029a1637ef6cd7e0e4d348e455d`. A controlled Settings-like window exercised recovery through the native worker, Session and reducer. Explorer sibling classification used controlled doubles. The reducer caps recovery at two offers per step and requires a verified return and target reacquisition. [S010 report](../evidence/sessions/S010-recovery/session-report.md)
- Current baseline is Windows 11 25H2 en-US, one 1920 × 1080 display at 125%. Synthetic practice and sibling folders were created in local Documents. Keep the generated manifest in out/s004 for reuse. Real-app locator preflight, independent frame labels, input, recovery and safe dismissal await the operator.
- S011 prepared the Ticket 034 accessible Windows design review from clean `feature/local-development-batch` at `fab2cd5e2f2f3d74293a10c34c83ba98e1d6109a`. Headless checks passed for 13 simulated states, three languages, two text sizes and two viewports. Operator approval, Narrator and fluent-language review remain pending. [Prototype](../docs/design/ticket-034/guide-me-review.html) · [Spec](../docs/design/ticket-034/review-spec.md) · [S011 report](../evidence/sessions/S011-accessible-design/session-report.md)

## Product priorities

Windows first. Qualify native targeting and verification with Explorer and Settings. Preserve three offline lessons, Gemini adaptive guidance for supported requests beyond the lesson catalog, dynamic English/Hindi/Marathi voice, personalized learning and key-free practice. Android remains conditional. [Decisions](../docs/DECISIONS.md)

## Open decisions and blockers

- Before claiming eligibility or setting a firm deadline, confirm participant attendance/date, eligibility, cutoff/time zone, provider and reuse rules, and submission evidence requirements privately. [Competition audit](../docs/COMPETITION.md)
- The approved architecture requires technical qualification. Dependencies, license clearance, support matrix, public name and measured quality remain open. Obtain approval before Git commits, pushes or prior-code reuse.
- Public publication is blocked by exact local paths in historical prompt snapshots and an unconfirmed author/committer email. Keep raw session logs private. [Publication review](../evidence/sessions/S005A-foundation-review/session-report.md)

## Handoff

S010 passed independent supervisor review. Ticket 034 is ready for operator design review. Proposed next ticket is 006 after the operator approves the design and authorizes implementation. Ticket 012 depends on Tickets 006 and 008–011. Ticket 008 still depends on Ticket 002. S004 remains PARTIAL, and Tickets 002 and 021 remain release gates. [Roadmap](../docs/ROADMAP.md)

S004F records visual confirmation of both native outlines and preserves nine further attempts. Stability, independent geometry and verified workflows remain open. [S004F report](../evidence/sessions/S004F-consolidation/session-report.md)

S004E preserved passing Explorer and Settings preflights and the three later native trial logs. The operator saw the Text size outline. A bounded worker check can renew the 200 ms lease between semantic queries. Retest P01 and P07 for continuity, occlusion diagnostics and input. Independent placement and workflows remain pending. [S004E report](../evidence/sessions/S004E-overlay-stability/session-report.md)

S004D recovered S004C after the interruption. The saved native logs show one Documents candidate and one Text size candidate, both rejected because the Computer Use cursor overlay overlapped the target. The compact Settings locator was tightened and the automated suite passed. Run consented Explorer and Accessibility preflights without Computer Use. Compact Home and System navigation and the physical smoke gate remain pending. [S004D recovery](../evidence/sessions/S004D-recovery/session-report.md)

The separate [Ticket 002](../docs/tickets/TICKET-002-NATIVE-QUALIFICATION.md) effort resumes outstanding qualification using the [operator procedure](../experiments/windows-feasibility/README.md). [Evidence Pack](../EVIDENCE_PACK.md)
