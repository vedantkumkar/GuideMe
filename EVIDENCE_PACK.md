# GuideMe Codex Evidence Pack

GuideMe is a proposed screen-aware digital tutor that lets users perform each guided action themselves. This index covers discovery, planning and the first Windows experiment. S002 rechecked the official stage order in the [organizer submission form](https://docs.google.com/forms/d/e/1FAIpQLScmhNGybHj5MBDIqfYy_u_bZWBR7xec9_VbiInaSVbRYESVjg/viewform).

## Session S001 — Understand

The first attempt stopped when the workspace was empty, Git was absent and `PROJECT_BRIEF.md` was missing. The user reported that they resolved the prerequisites. On resumption, Codex observed the initialized repository, unborn `master`, and the untracked 50,339-byte brief. The brief and official sources informed the requirements, scope, risks and experiment proposal. No technical experiment was executed.

- [Original prompt](evidence/sessions/S001-understand/prompt.md)
- [Session report with blocker history, source trail and verification](evidence/sessions/S001-understand/session-report.md)
- [Machine-readable S001 metadata](evidence/sessions/S001-understand/metadata.json)
- [Project analysis](docs/understanding/PROJECT_ANALYSIS.md), [primary research record](docs/RESEARCH.md) and [competition audit](docs/COMPETITION.md)
- [Requirements](docs/understanding/REQUIREMENTS.md), [risk register](docs/understanding/RISK_REGISTER.md), [MVP scope](docs/understanding/MVP_SCOPE.md) and [proposed experiment](docs/understanding/FEASIBILITY_PROPOSAL.md)

## Session S002 — Repository initialization

Established persistent repository guidance, decision and handoff records, a development workflow, and an evidence manifest. The initial guide from the preceding chat turn was preserved byte-for-byte. A literal `/init` invocation was not observed. Plan was still pending at S002 close.

- [Prompt](evidence/sessions/S002-init/prompt.md), [initial guide](evidence/sessions/S002-init/agents-initial.md), [session report](evidence/sessions/S002-init/session-report.md), and [metadata](evidence/sessions/S002-init/metadata.json)
- [Repository guide](AGENTS.md), [current context](.agent/CONTEXT.md), [decisions](docs/DECISIONS.md), and [development workflow](docs/DEVELOPMENT_WORKFLOW.md)
- [Manifest](evidence/manifest.json), [manifest schema](evidence/schema.json), and [model-usage log](evidence/model-usage.jsonl)

The exact prompt snapshots contain a local workspace path. Review raw evidence for publication and use a redacted public copy where needed.

## S003A and S003B — Plan

The operator subsequently confirmed S001/S002 review, approved S003A with amendments and authorized persistence. Local baseline `482c82600067cb1c5b615460fb3e5ed661b3055c` predates persistence. Public GitHub publication remains pending. The premature implementation instruction was cancelled with a clean worktree.

- S003A [prompt](evidence/sessions/S003A-plan/prompt.md), [plan response](evidence/sessions/S003A-plan/plan-response.txt), [report](evidence/sessions/S003A-plan/session-report.md), and [metadata](evidence/sessions/S003A-plan/metadata.json)
- S003B [amendment prompt](evidence/sessions/S003B-persist/prompt.md), [report](evidence/sessions/S003B-persist/session-report.md), and [metadata](evidence/sessions/S003B-persist/metadata.json)
- [Approved master plan](.agent/plans/S003-MASTER-PLAN.md) and [S004 smoke ticket](docs/tickets/TICKET-001-WINDOWS-FEASIBILITY.md)

Review the originals for local workspace details before publication. Raw session logs stay private.

## S004 — Native Windows feasibility · PARTIAL

At local baseline a3825f065eb62231614ebc15ee103110d7c1324f the isolated harness compiled and exercised a native fixture on one 125% display. Operator consent and physical evidence are outstanding for all eight positives, four workflows and real-app negatives.

- [Original prompt](evidence/sessions/S004-windows-feasibility/prompt.md), [metadata](evidence/sessions/S004-windows-feasibility/metadata.json) and [report](evidence/sessions/S004-windows-feasibility/session-report.md)
- [Native and synthetic checks](evidence/sessions/S004-windows-feasibility/verified-checks.jsonl), [measurement tests](evidence/sessions/S004-windows-feasibility/measurement-tests.txt) and [pending trials](evidence/sessions/S004-windows-feasibility/trials.json)
- [Build and human verification guide](experiments/windows-feasibility/README.md)

## S004A — Explorer preflight debugging · PARTIAL

Three original Explorer attempts reached the observer and paused without painting. S004A adds bounded diagnostics and verifies them on an isolated fixture. The real-window cause awaits a consented diagnostic rerun. [Report](evidence/sessions/S004A-observation-debug/session-report.md) · [Attempt timings](evidence/sessions/S004A-observation-debug/attempts.json) · [Regression results](evidence/sessions/S004A-observation-debug/harness-checks.jsonl)

## S004B — Explorer survey parent role · PARTIAL

An instrumented Explorer Home preflight failed before semantic discovery while reading optional UIA parent-role metadata. The bounded correction passed its regressions. A consented real-app retest remains pending. [Session report](evidence/sessions/S004B-explorer-parent-role/session-report.md) · [Attempt metadata](evidence/sessions/S004B-explorer-parent-role/attempt.json)

## S004C and S004D — Native testing and recovery · PARTIAL

S004C was interrupted after the operator reported excessive usage. Explorer found a unique Documents candidate after switching to breadcrumb and Desktop ancestry checks. Settings identified Text size in the compact Accessibility overview. The Computer Use cursor overlay triggered occlusion rejection in both apps. S004D recovered those changes, tightened compact Settings state verification, and passed 56 harness checks and seven geometry tests. Use the consented preflight logs before capturing more desktop observations. [S004C evidence](evidence/sessions/S004C-native-testing/session-report.md) · [S004D recovery](evidence/sessions/S004D-recovery/session-report.md)

## S004E — Outline stability · PARTIAL

Both native preflights matched. Three operator trials logged paint acknowledgments and lease expirations. The operator saw a correct pink outline on Text size. Occlusion attribution remains open. Intermediate target checks now renew the short lease during semantic discovery. Native stability and independent placement await retest. [Report](evidence/sessions/S004E-overlay-stability/session-report.md) · [Original attempt index](evidence/sessions/S004E-overlay-stability/attempt-index.json)

## S004F — Feasibility consolidation · PARTIAL

The operator visually confirmed local Documents and Text size outlines and clarified the earlier Explorer report. The logs still show lease expirations and no verified endpoint. [Report](evidence/sessions/S004F-consolidation/session-report.md) · [Preserved attempts](evidence/sessions/S004F-consolidation/attempt-index.json)

## S004G — Approved foundation gate · PARTIAL

The operator approved Ticket 004 to begin from the demonstrated core feasibility. Ticket 002 remains mandatory before release. This checkpoint retains sanitized summaries and keeps original private logs local. [Checkpoint record](evidence/sessions/S004G-checkpoint/session-report.md)

## S005 — Product foundation · PASS

Ticket 004 was implemented in S005. The shell opened and exited under a non-elevated Windows token, and the automated Qt test stopped an injected hung child. S004 native qualification remains PARTIAL. [Ticket status](docs/tickets/TICKET-004-PRODUCT-FOUNDATION.md)

- [Prompt summary](evidence/sessions/S005-product-foundation/prompt.md), [acceptance and command results](evidence/sessions/S005-product-foundation/session-report.md), [test transcript](evidence/sessions/S005-product-foundation/tests.txt), and [metadata](evidence/sessions/S005-product-foundation/metadata.json)

## S005A — Foundation checkpoint and publication review · PARTIAL

Ticket 004 passed review and is complete. The local checkpoint is approved. Publication is blocked by machine-local paths in historical prompt snapshots and an unconfirmed commit email. [Checkpoint report](evidence/sessions/S005A-foundation-review/session-report.md) · [Metadata](evidence/sessions/S005A-foundation-review/metadata.json)

## S006 — Consent and privacy controls

Ticket 005 added window-scoped observation consent, cancellation on pause and scope loss, and bounded reason-code diagnostics. The synthetic denial and revocation matrix, diagnostic canary review, and product regression suite passed. The supervisor independently confirmed the regression and source smoke results and verified the packaged smoke. The operator approved S006 after the independent supervisor review. This does not qualify live native observation.

- [Authorized scope](evidence/sessions/S006-privacy-controls/prompt.md), [acceptance report](evidence/sessions/S006-privacy-controls/session-report.md), [test transcript](evidence/sessions/S006-privacy-controls/tests.txt), and [metadata](evidence/sessions/S006-privacy-controls/metadata.json)

## S007 — Windows window and semantic discovery

Ticket 007 added read-only, consent-bound discovery for a qualifying foreground Explorer or Settings window. Windows UI Automation exercised the production read path with owned Win32 fixtures. Synthetic cases covered host disambiguation, foreground reentry, reused identities and worker reply rejection. Independent supervisor review passed: 41 tests, including six owned Win32 fixture tests, source and packaged smoke, and evidence hashes. Physical release qualification remains in Tickets 002 and 021.

- [Authorized scope](evidence/sessions/S007-native-discovery/prompt.md), [acceptance report](evidence/sessions/S007-native-discovery/session-report.md), [test transcript](evidence/sessions/S007-native-discovery/tests.txt), and [metadata](evidence/sessions/S007-native-discovery/metadata.json)

## S008 — Declarative skill loader and deterministic state machine

Ticket 009 added a versioned, integrity-checked loader for reviewed skill definitions and a reducer that advances only on a matching fresh verification result. The synthetic golden transition, malformed data, invalid graph, stale reply, and cancellation checks passed. All 53 product tests and source smoke passed. The production catalog is empty pending reviewed lesson packaging. Independent supervisor review passed: all 53 tests, source smoke, evidence hashes, whitespace and a bounded privacy scan of changed files.

- [Authorized scope](evidence/sessions/S008-skill-loader/prompt.md), [acceptance report](evidence/sessions/S008-skill-loader/session-report.md), [test transcript](evidence/sessions/S008-skill-loader/tests.txt), and [metadata](evidence/sessions/S008-skill-loader/metadata.json)

## S009 — Independent native postconditions

Ticket 010 pairs fresh state reads from a continuously selected window. An owned Win32 Settings-like fixture stayed on the same step after a no-op and completed after an independently observed page transition. A heading without its slider and a duplicate heading both withheld evidence. All 63 product tests and offscreen source smoke passed. Actual Explorer and Settings qualification, including compact Settings, remains open. Independent supervisor review passed: 63 product tests, seven measurement tests, both smoke checks and matching evidence hashes. This is not a separate human sign-off.

- [Authorized scope](evidence/sessions/S009-postcondition/prompt.md), [acceptance report](evidence/sessions/S009-postcondition/session-report.md), [test transcript](evidence/sessions/S009-postcondition/tests.txt), and [metadata](evidence/sessions/S009-postcondition/metadata.json)

## S010 — Known wrong-branch recovery

Ticket 011 offers a single navigation instruction for either a recognized controlled Explorer sibling or the Settings System page during the Text size step. A fresh read must verify the return and the original target must be reacquired. The Settings flow passed with an owned Win32 fixture and real UI Automation. Explorer classification passed with controlled doubles. Independent supervisor review passed: 70 product tests, seven measurement tests, source smoke, Git whitespace and evidence hashes. Physical qualification remains open.

- [Authorized scope](evidence/sessions/S010-recovery/prompt.md), [acceptance report](evidence/sessions/S010-recovery/session-report.md), [test transcript](evidence/sessions/S010-recovery/tests.txt), and [metadata](evidence/sessions/S010-recovery/metadata.json)

## S011 — Accessible Windows design review · PENDING OPERATOR APPROVAL

Ticket 034 prepared an offline annotated prototype and spec for the Ticket 006 prerequisite. Headless Edge checked 156 state, language, size and viewport combinations. The standard palette measured minimum contrast of 6.37:1 for text and 4.14:1 for control boundaries and focus pairs. Operator review, real keyboard and Narrator checks, and fluent copy review remain pending.

- [Offline prototype](docs/design/ticket-034/guide-me-review.html), [review spec and decision](docs/design/ticket-034/review-spec.md), [authorized scope](evidence/sessions/S011-accessible-design/prompt.md), [session report](evidence/sessions/S011-accessible-design/session-report.md), and [metadata](evidence/sessions/S011-accessible-design/metadata.json)

## S011A — Home visual refinement · PENDING OPERATOR APPROVAL

The operator approved the interaction and accessibility direction and requested a more polished desktop Home. The v2 prototype centers voice and text input and presents three clearly labeled planned lessons. Headless Edge passed both prototypes' regressions, and the v2 cards fit in one row within the standard desktop viewport in all three languages. Visual, physical keyboard, Narrator and fluent-language review remain pending.

- [Offline v2 prototype](docs/design/ticket-034/guide-me-review-v2.html), [review decision and report](evidence/sessions/S011A-home-refinement/session-report.md), [checker](evidence/sessions/S011A-home-refinement/check-home-v2.cjs), [test transcript](evidence/sessions/S011A-home-refinement/tests.txt), [authorized scope](evidence/sessions/S011A-home-refinement/prompt.md), and [metadata](evidence/sessions/S011A-home-refinement/metadata.json)

## S012 — Native Qt Home · PARTIAL

The operator approved the V2 design for Ticket 006 implementation. The native Home presents three guide languages, reading settings, typed entry with unavailable feedback, planned lessons and the trusted Session controls. Four Windows Qt tests passed, including 18 layout combinations. The offscreen product suite passed 73 checks, with its single native-font-only case covered by the Windows Qt suite. All eight owned native fixtures and seven measurement tests passed. The supervisor independently reran the four Windows Qt tests, offscreen product regressions (73 passed, one native-font case covered by the separate Windows Qt profile), seven measurement tests, source and packaged smoke, and verified artifact hashes. Physical keyboard, Narrator and fluent-language review remain pending. Tickets 002 and 021 remain release gates.

- [V2 approval](evidence/sessions/S012-desktop-ui/v2-approval.md), [session report](evidence/sessions/S012-desktop-ui/session-report.md), [operator checklist](evidence/sessions/S012-desktop-ui/operator-checklist.md), [test transcript](evidence/sessions/S012-desktop-ui/tests.txt), [authorized scope](evidence/sessions/S012-desktop-ui/prompt.md), and [metadata](evidence/sessions/S012-desktop-ui/metadata.json)

## S012A — Native Home visual correction · PARTIAL

The owner reference governs this correction to Ticket 006. The English Home fits the reference-sized 667 × 653 logical client at 100% text and reflows to one column at 200%. Windows Qt checked 24 layout combinations and keyboard focus. The separate product profile exercised the owned Win32 fixtures. Source and rebuilt package smoke passed. Private screenshots, hashes and QA distribution are indexed in the session report. Independent review and owner visual approval are pending, followed by physical keyboard, Narrator and fluent English, Hindi and Marathi checks. Tickets 002 and 021 remain release gates.

- [Authorized scope](evidence/sessions/S012A-home-visual/prompt.md), [session report](evidence/sessions/S012A-home-visual/session-report.md), [capture harness](evidence/sessions/S012A-home-visual/capture_home.py), [test transcript](evidence/sessions/S012A-home-visual/tests.txt), and [metadata](evidence/sessions/S012A-home-visual/metadata.json)

## S012B — Soft-blue Windows Home · PARTIAL

The owner’s supplied reference governs the updated native Home. It has a painted blue background and microphone orb, a combined request field, and three responsive informational cards. The maximized English capture fits at 100% text on the 125% display. Native captures, regression results, and portable QA files are indexed in the session report. The owner approved the [frozen desktop design system](docs/design/GUIDEME-DESIGN-SYSTEM.md). [Independent verification](evidence/sessions/S012B-soft-blue-home/dot-review.md) passed. [Operator-performed accessibility verification](evidence/sessions/S012B-soft-blue-home/operator-verification.md) passed. Tickets 002 and 021 remain release gates.

- [Authorized scope](evidence/sessions/S012B-soft-blue-home/prompt.md), [session report](evidence/sessions/S012B-soft-blue-home/session-report.md), [capture harness](evidence/sessions/S012B-soft-blue-home/capture_home.py), [test transcript](evidence/sessions/S012B-soft-blue-home/tests.txt), and [metadata](evidence/sessions/S012B-soft-blue-home/metadata.json)

## S013 — Local Gemini configuration and Windows credentials

Ticket 013 passed its local acceptance checks. Two isolated Windows Credential Manager trials verified replacement and deletion, including cleanup after an injected failure. The final offscreen suite passed after two earlier failures in an existing native fixture. Dot's independent review is pending. [Delegation](evidence/sessions/S013-provider-settings/prompt.md) · [Report](evidence/sessions/S013-provider-settings/session-report.md) · [Verification record](evidence/sessions/S013-provider-settings/tests.txt) · [Metadata and hashes](evidence/sessions/S013-provider-settings/metadata.json)

[S013 independent acceptance](evidence/sessions/S013-provider-settings/dot-review.md) confirms the isolated synthetic vault and spending limits. No Gemini request or spend.

## S014 — Opt-in local learning data

Ticket 018 passed the isolated Windows storage, native Qt, offscreen regression and source smoke checks. Settings offers opt-in, inspectable and deletable history, and reset. History starts empty while the reviewed production catalog is empty. Dot review and operator verification of the new Settings copy and interactions remain pending. [Delegation](evidence/sessions/S014-local-learning/prompt.md) · [Report](evidence/sessions/S014-local-learning/session-report.md) · [Verification record](evidence/sessions/S014-local-learning/tests.txt) · [Metadata and hashes](evidence/sessions/S014-local-learning/metadata.json)

## Lifecycle evidence

| Stage | Status | Evidence |
|---|---|---|
| Understand | Complete and subsequently reviewed | [Session report](evidence/sessions/S001-understand/session-report.md) |
| Plan | Complete in S003A/S003B | Approved architecture, amended roadmap and S004 smoke ticket. |
| Build | In progress | S004 experimental Windows harness, S005 product foundation, S006 privacy controls, S007 Windows observation adapter, S008 reviewed skill loader and reducer, S009 independent native postconditions, S010 recovery, and S012 native Home. |
| Test | In progress | S004 through S010 fixture and regression checks and S012 Qt checks are recorded above. The physical smoke and human accessibility gates remain open. |
| Review | In progress | Ticket-level independent checks are recorded, including S012B. The full independent release review remains pending. |
| Document | Pending | Discovery documents support Understand. The dedicated product documentation stage remains pending. |
| Ship | Pending | No published release or hosted product demo. |
| Automate | Pending | No project CI or release workflows executed. |

## Judging evidence available now

| Rubric area | Evidence to date |
|---|---|
| Lifecycle coverage | Understand artifacts and verification above. |
| Codex capability fit | Workspace inspection, primary-source lookup, documentation editing and repeatable checks for evidence integrity. |
| Model and effort discipline | S001/S002 requested Sol with High/Medium respectively. S003A requested Astra High and S003B requested Sol Medium. Runtime models are documented for S003A/B and per-request effort remains unconfirmed. |
| Working result and engineering craft | Native fixture and measurement checks are recorded in S004. Real-app qualification is pending. |
| Problem and originality | Primary survey context and source corrections, and public competitor/prior-art research. User and comparative outcome measurements are pending. |

Commit references and release information will be added when they exist and can be verified. [Competition audit and source links](docs/COMPETITION.md)
