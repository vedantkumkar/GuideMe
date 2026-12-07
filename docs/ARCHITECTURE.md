# GuideMe architecture

## Teaching modes

**Verified Skill Mode** runs reviewed deterministic workflows offline without an API key. Its initial lessons are Find a practice document, Locate Text size, and Find Bluetooth settings. Targets and outcomes are checked independently.

**Adaptive AI Mode** uses Gemini and live context to propose new bounded steps for supported requests, including requests without a lesson graph. Each supported surface defines allowed actions, target roles, local predicates and exclusions. The engine checks scope, freshness, identity, visibility and whether the expected transition is independently testable before showing the step. After the learner acts, a fresh local observation determines advancement. Reject stale, unsupported, unsafe or uncertain proposals through clarification, pause or safe failure. Arbitrary commands and model assertions of success cannot reach the effect boundary.

## Stack and architecture decisions

| Area | Recommendation and trade-off | Qualification or reason to change |
|---|---|---|
| Application structure | One standard-user desktop application. Keep UI, deterministic domain logic, and Windows/provider adapters in separate modules. The Qt event loop owns presentation. One dedicated COM worker owns UIA objects and subscriptions. Workers return immutable data; network and speech work are cancellable. This avoids service deployment and keeps offline paths local. | Inject slow, failed, and hung adapters. Stop must clear guidance immediately even if a worker is stuck. If repeated UIA hangs prevent recovery or shutdown, isolate that adapter in a restartable child process before broadening support. |
| Python UI | Prefer **PySide6 Qt Widgets**. Native widgets give a practical starting point for keyboard navigation, accessible names and focus, with less custom rendering. PyQt6 offers similar engineering affordances and prior operator familiarity. Its binding is GPLv3/commercial. PySide6 offers LGPLv3/GPLv3/commercial routes. The permissive-app choice favors a carefully packaged LGPL-compatible PySide6 subset. | Verify Narrator, text scaling, Devanagari rendering, worker responsiveness and clean-machine packaging. Reconsider the binding or use a native Windows UI if accessibility, geometry, or redistribution fails. [Riverbank licensing](https://riverbankcomputing.com/software) · [Qt for Python](https://doc.qt.io/qtforpython-6.10/) |
| Windows observation | Use read-only UIA through a thin Python COM adapter. Prefer scoped property queries, cached properties within one observation, and bounded traversal. A higher-level wrapper can shorten experiments but may hide threading, coordinate, or action behavior. | Compare identity, latency and event reliability on the declared Settings and Explorer builds. Keep COM proxies on their owning worker. No input injection or global key/mouse hooks. [Microsoft UIA threading](https://learn.microsoft.com/en-us/windows/win32/winauto/uiauto-threading) |
| Overlay | First qualify a non-activating, input-transparent native overlay using physical desktop coordinates, with Qt for the control panel. A pure Qt overlay is simpler to maintain but introduces a physical-pixel/device-independent-pixel boundary. | Accept the simpler Qt rendering route only if it meets the same mixed-DPI, keyboard, click-through, focus, and stale-dismissal gates. Otherwise retain the native overlay. [Windows screen scaling](https://learn.microsoft.com/en-us/windows/win32/winauto/uiauto-screenscaling) · [Qt high DPI](https://doc.qt.io/qt-6/highdpi.html) |
| Additional screen context | Observation priority is UIA, explicitly supported DOM, local OCR, then consented vision. DOM initially applies only to the owned browser demo. Qualify Windows Graphics Capture with its picker for an optional single-window image. Evaluate Windows OCR availability and packaging constraints before adopting it. Avoid unrestricted desktop capture. | Add a fallback only for a measured coverage gap. It may clarify context; a native highlight still requires independently verified identity, geometry and state. Missing consent, protected output, or inadequate verification ends the attempt. [Windows capture](https://learn.microsoft.com/en-us/windows/apps/develop/media-authoring-processing/screen-capture) · [Windows OCR](https://learn.microsoft.com/en-us/uwp/api/windows.media.ocr.ocrengine) |
| Planning and skills | A pure-Python engine runs reviewed offline skill graphs or validates newly synthesized adaptive steps. Gemini can propose steps for supported requests without a matching lesson. | Qualify both modes and a previously non-hardcoded supported task. [Gemini structured output](https://ai.google.dev/gemini-api/docs/structured-output) |
| Voice | Qualify a downloadable, checksum-verified multilingual Whisper model through a local `whisper.cpp` worker, CPU first. Compare small multilingual model variants on the reference laptop. Use installed Windows voices for TTS where qualified; reviewed bundled speech can cover fixed instructions when a voice is missing. Cloud speech remains a separately consented contingency. | Benchmark each language for intent understanding, silence, ambiguity, latency, RAM, and intelligibility. Qualify engine, model weights, and recording redistribution separately. Fixed recordings cannot establish dynamic speech capability. [whisper.cpp](https://github.com/ggml-org/whisper.cpp) · [Whisper models and licensing](https://github.com/openai/whisper) · [Speech language availability by operation](https://learn.microsoft.com/en-us/azure/ai-services/speech-service/language-support) |
| Local data | Use atomic, versioned JSON for preferences and a bounded history of lesson summaries. Use Windows Credential Manager for BYOK. SQLite becomes worthwhile if measured history or query requirements outgrow the bounded file. | Test interrupted writes, concurrent launches, corrupt data, reset, and credential deletion. Use one writer per user profile. An unavailable credential store disables cloud setup. [Windows Credential Manager](https://learn.microsoft.com/en-us/windows/win32/api/wincred/nf-wincred-credwritew) |
| Browser and Android | Ship a static HTML/CSS/TypeScript practice app with synthetic data and no server, secrets, or live desktop access. Android, if approved later, gets Kotlin adapters and its own permission model. Share specifications and test vectors. | Browser success qualifies practice behavior only. Android needs device trials, accessibility-service policy review, consent revocation, protected-screen behavior and time remaining after Windows qualification. [Android MediaProjection](https://developer.android.com/media/grow/media-projection) |
| Packaging | Start with PyInstaller one-folder and replaceable Qt libraries. Target GuideMe-Setup.exe and GuideMe-Portable.zip. Evaluate Inno Setup. | Inventory exact binaries and licenses. Verify DLL replacement, standard-user launch and removal, and signing status. [Release strategy](RELEASE_STRATEGY.md) |

**Qt redistribution is a release gate.** Select an application license with Apache 2.0 preferred only after confirming ownership and the package inventory. Audit the exact PySide6, Shiboken, Qt modules, plugins, fonts, codecs, speech assets, and transitive components. Some Qt modules are GPL-only. For an LGPL distribution, identify the applicable notices and license texts, corresponding library source delivery or valid offer, modification notices, user replacement/relinking rights, debugging of modifications, and any applicable installation information. Test replacing a compatible shared library in the delivered package. An open repository, dynamic linking, or an EXE checksum alone does not discharge these obligations. If the package cannot satisfy them, remove the component, change packaging, or obtain a separately approved license. [Qt licensing by module](https://doc.qt.io/qt-6/licensing.html) · [Qt LGPL obligations](https://www.qt.io/development/open-source-lgpl-obligations) · [LGPLv3 text](https://doc.qt.io/qtforpython-6/overviews/qtdoc-lgpl.html)

## Proposed system and data flow

```mermaid
flowchart LR
    User[Learner] --> UI[Accessible panel and push-to-talk]
    UI --> Session[Session and consent]
    Session --> Observe[Window-scoped Windows observation]
    Observe --> Context[Versioned context and candidate IDs]
    Context --> Planner[Intent and skill planner]
    Session --> Planner
    Planner -->|Optional minimized request| Gemini[Gemini BYOK]
    Gemini -->|Untrusted proposal| Planner
    Planner --> Validate[Local policy and target validation]
    Context --> Validate
    Validate --> Present[Click-through outline and instruction]
    Present --> User
    User -->|Performs action| App[Supported Windows application]
    App --> Observe
    Context --> Verify[Independent postcondition check]
    Verify --> Engine[Guidance state machine]
    Engine --> Planner
    Engine -->|Opt-in summary| Memory[Local learning memory]
```

The following are **module boundaries within one product**, not 21 deployable services. Priority **1** establishes the native safety loop, **2** completes the competition product, and **3** extends qualified coverage.

| # | Component and responsibility | Inputs → outputs and dependencies | Trust, failure handling, and test seam | Priority |
|---|---|---|---|---|
| 1 | Accessible UI | Session view and learner input → typed intents and controls; depends on Qt | Escape/Stop available throughout. Test keyboard, Narrator, scaling, language and focus. | 1 |
| 2 | Session manager | Start/stop, worker replies → session ID, generation, cancellation | Only current generation may update UI. Exercise races, shutdown, late replies. | 1 |
| 3 | Consent manager | User grants and selected window → revocable permission scope | Separate UIA, pixels, microphone, network grants. Denial yields usable local alternatives. Test each grant and revocation. | 1 |
| 4 | Voice/text interaction | Push-to-talk audio or text → editable transcript, locale, clarification | Microphone off by default. Silence and uncertainty cause clarification. Test local audio fixtures and real speakers. | 2 |
| 5 | Screen context | Foreground/window identity and grants → scoped snapshot | Treat OS observations as transient. Reject switches, locks, inaccessible and protected contexts. Test focus changes. | 1 |
| 6 | Element discovery | Scoped UIA tree → bounded candidates with role, ancestry and geometry | Missing, duplicate or unavailable nodes yield abstention. Test native controls and synthetic duplicate fixtures. | 1 |
| 7 | OCR/vision fallback | Approved crop and locale → contextual hints | Pixels cross a distinct trust boundary. Reject protected, blank, stale or sensitive crops. Test synthetic images first. | 3 |
| 8 | Provider adapter | Capabilities, safe request, credential handle → proposal or typed error | Network output is untrusted. Cap calls, cancel and validate. Test stubs plus an explicitly authorized live call. | 2 |
| 9 | Intent understanding | Text/transcript, task catalog, context → allowed intent or question | Ambiguous intent needs learner confirmation. Test paraphrases, code-switching and out-of-scope requests. | 2 |
| 10 | Skill retrieval | Intent, platform, build, locale → compatible skill/version | Load bundled validated definitions only. Reject incompatible or ambiguous matches. Test catalog fixtures. | 1 |
| 11 | Guidance planner | Mode, intent, context and optional proposal → next step | Verified mode uses reviewed edges. Adaptive mode can synthesize steps from qualified actions, targets and predicates. Test both modes and reject invalid proposals. | 1/2 |
| 12 | Target validator | Target reference, fresh tree, policy → one allowed target or abstain | Recheck window, uniqueness, visibility and hit evidence immediately before paint. Test occlusion and duplicates. | 1 |
| 13 | Coordinate transformation | Physical bounds, monitor topology, current DPI → overlay-local geometry | Explicit units and origins. Reject unqualified spanning cases. Test negative origins and scale changes. | 1 |
| 14 | Visual overlay | Validated geometry plus expiring generation → outline or hidden state | Never takes focus or intercepts input. Test with real keyboard/mouse on another process. | 1 |
| 15 | Guidance engine | Typed events and current state → state transition and effects | Pure reducer owns step advancement. Test every permitted edge and invalid event. | 1 |
| 16 | Action verification | Before/after observations and local rule → achieved, pending, wrong, or unknown | Require a fresh independent postcondition. Test no-op, delayed state, wrong window and false advance. | 1 |
| 17 | Wrong-click recovery | Recognized wrong state and skill graph or adaptive surface rules → bounded recovery instruction | Scope observations to the active window. Unknown state pauses. Test sibling-folder and wrong-Settings-page recovery. | 1 |
| 18 | Learning memory | Opt-in outcomes and help preferences → learner-visible summary and hint preference | Never auto-reduce help irreversibly. Test hint reversal, reset, and absence of raw content. | 2 |
| 19 | Security/privacy policy | Scope, operation, context category → allow, deny, or ask | Central check before observation, disclosure, guidance and persistence. Test deny-by-default decisions. | 1 |
| 20 | Local storage | Validated settings/summaries → atomic persistence; secret operations → OS vault | Handle corruption and interrupted migrations without losing the last valid data. Test delete and missing vault. | 1/2 |
| 21 | Diagnostics | Timings, enums, counts and version IDs → bounded local measurements | Allowlisted fields; optional redacted export. Test errors and crash paths with synthetic secret markers. | 1 |

## Native targeting, geometry and verification

1. **Bind the session.** The learner selects a supported window. Record an ephemeral window token backed by HWND, process identity and creation information, expected application/build, root window, interface locale, and consent generation. Recheck the foreground root and process identity on each material transition. Handle recycled HWNDs, owned dialogs and GuideMe’s own controls explicitly. An unfamiliar foreground window suspends observation.
2. **Bind a step to meaning.** Each reviewed skill defines its locator and postcondition constraints. An adaptive proposal must select a qualified action and independently resolvable target and predicate from the current supported surface. Both modes check control type, ancestry, stable identity where available, current visibility and the expected transition. UIA runtime IDs are transient. Re-find the control from the current root after tree changes. A translated lesson does not automatically qualify a translated Windows interface.
3. **Acquire a fresh candidate set.** Search only the relevant subtree, cap candidates and traversal time, and assign opaque snapshot-local IDs. Reject zero or multiple matches, hidden/disabled targets, inconsistent identity, nonfinite or empty rectangles, and unavailable providers. Never read password values. Never turn on broader capture just because UIA failed.
4. **Establish physical ground truth.** Declare Per-Monitor V2 awareness before creating windows. Use physical virtual-desktop pixels as the canonical native rectangle, with signed origins and explicit edges. For Qt painting, map **relative to the owning monitor’s physical origin**, scale offsets using its current device-pixel ratio, then anchor in that monitor’s Qt coordinate space. Never multiply a global desktop coordinate by one scale factor. Initially abstain on a target straddling monitors unless the renderer and transform have passed that case. [Microsoft DPI guidance](https://learn.microsoft.com/en-us/windows/win32/hidpi/high-dpi-desktop-application-development-on-windows) · [Qt coordinate model](https://doc.qt.io/qt-6/highdpi.html)
5. **Validate visibility before drawing.** Intersect the rectangle with the visible content area and monitor; require the supported target area to be visible. Check foreground ownership and independent hit tests at interior points against the expected element or qualified descendants. Ignore GuideMe’s own overlay through its tested observation design. Geometry, `IsOffscreen`, and one center-point hit are individually insufficient. If occlusion cannot be resolved, hide.
6. **Expire rendered guidance.** Every highlight carries the session, generation, window, step, observation time and topology revision. Invalidate on move, resize, scroll, focus, tree, DPI, monitor or consent change. Hide first, then reacquire. Use event notifications plus a bounded freshness watchdog; proposed initial maximum age is 200 ms between validation checks during active guidance. Missed refresh hides the outline. Measure the actual end-to-end stale interval and CPU cost.
7. **Verify what happened.** While waiting, observe relevant page/folder state through scoped events and bounded resampling. For Explorer, check the destination folder and unique synthetic document. For Settings, check navigation selection plus an independent page marker/control. A click, elapsed time, repeated spoken instruction, or model assertion cannot advance the lesson. A known alternate state selects a reviewed recovery edge or triggers fresh bounded adaptive planning. Unknown or inaccessible state pauses.
8. **Publish a support table.** Start with standard-user Windows 11 x64, one declared English UI locale, exact tested Settings/Explorer builds, and accessible foreground controls. Elevated windows, secure desktop, protected fields, unknown builds, remote sessions and untested display layouts remain unqualified. Show a plain-language status and offer practice mode or a return to a known screen.

## Deterministic guidance state machine

```mermaid
stateDiagram-v2
    [*] --> Idle
    Idle --> AcquireIntent
    AcquireIntent --> AcquireContext
    AcquireContext --> PlanStep
    PlanStep --> Identify
    Identify --> Validate
    Validate --> Present
    Present --> WaitForAction
    WaitForAction --> Verify
    Verify --> WaitForAction: unchanged
    Verify --> StepComplete: postcondition proven
    Verify --> Unexpected: alternate state observed
    Unexpected --> Recover: known recovery
    Unexpected --> Paused: unknown state
    Recover --> AcquireContext
    StepComplete --> AcquireContext: more steps
    StepComplete --> TaskComplete: terminal state proven
    WaitForAction --> Repeat
    Repeat --> AcquireContext
    Paused --> AcquireContext: resume and recheck consent
    Validate --> SafeFailure: unsafe or unresolved
    TaskComplete --> Idle
    SafeFailure --> Idle
    Cancelled --> Idle
```

**Global transitions apply from every active state.** Stop/cancel invalidates the generation, hides the overlay, stops listening and speech, cancels queued work, releases capture and rejects late replies. Pause does the same for observation while preserving an in-memory step reference. Resume reacquires consent where necessary and resolves the current screen. A stale context goes directly to reacquisition with the overlay hidden.

Use a monotonic clock and injectable timers. Proposed defaults are a one-second UIA observation deadline, up to two fresh acquisitions for temporary provider failure, and at most two attempts at a known recovery before offering restart or exit. A learner may take as long as needed; inactivity can offer Repeat or Pause but cannot score a failure or advance a step. A timed-out call cannot publish later. Invalid transition events are discarded and counted by enum. Test duplicate notifications, concurrent Stop and success, out-of-order network replies, and cancellation during every effect. **Cancellation wins.**

## Provisional versioned contracts

Use JSON Schema and language-neutral golden examples for interchange. Keep runtime COM objects, keys, window handles, pixel buffers and microphone buffers out of portable contracts. Use typed Python structures internally. Android and browser implementations consume only the contracts they need.

| Contract | Required fields | Optional fields, validation and privacy |
|---|---|---|
| `ScreenContext` | Version, session/generation, snapshot ID, monotonic observation time, window token, app/build/locale, candidate list | Optional qualified page marker and topology revision. Bound size; expire on window or generation change. Minimize labels. |
| `InterfaceElement` | Snapshot-local ID, role, qualified ancestry, enabled/visible state, source | Optional automation ID, safe label, rectangle. Reject duplicate IDs. Never include sensitive field values. |
| `BoundingRect` | Left, top, right, bottom, unit, coordinate space, topology revision | Optional monitor token. Require finite ordered edges. Signed physical origins are valid. |
| `UserIntent` | Source, language, allowed intent ID or `clarify` | Optional bounded approved parameters. Transcript stays transient unless the learner explicitly chooses otherwise. |
| `GuidancePlan` | Plan ID, mode, context generation, bounded steps and terminal predicate | Verified mode requires skill/version. Adaptive mode requires surface/policy versions and independent step validation. |
| `GuidanceStep` | Step ID, precondition, action enum, target reference, instruction key, verification-rule ID | Optional recovery IDs and hint key. No command strings, executable URLs or scripts. |
| `TargetRef` | Resolver kind, scoped semantic locator, allowed role, expected window | Optional candidate ID valid in one snapshot only. Unique fresh resolution required. |
| `VerificationRule` | Rule ID, permitted before/after predicates, required independent markers | Optional stabilization interval. Predicates are allowlisted operations over typed observations. |
| `GuidanceState` | Session/generation, state enum, skill/step, context revision, retry counts | Optional last outcome/pause reason. Transient; restoring an app never restores a live grant. |
| `RecoveryInstruction` | Recognized alternate predicate, approved return step, retry bound | Optional localized text key. Unknown branches pause; reject loops without a finite bound. |
| `ProviderResponse` | Request ID, version, snapshot ID and decision enum | A step requires approved action and candidate IDs, an allowed local predicate with bounded parameters and a safe instruction template reference. Clarification and abstention are explicit. Reject unknown fields and stale IDs. |
| `SkillDefinition` | ID/version, platform/build/locale support, intent, preconditions, steps, postconditions, safety flags | Optional hint/recovery graph and localized resources. Validate provenance at build/load; bundle reviewed content. |
| `LearningRecord` | Version, skill ID/version, outcome, assistance level, coarse date | Optional repeat count. Opt-in, bounded retention, inspectable/deletable. Exclude window titles, paths, screen text and transcripts. |
| `SafetyDecision` | Operation, scope/generation, allow/deny/ask, reason enum | Optional expiry. Locally generated only. Export reason codes without raw screen data. |

Start at provisional `1.0`. Reject unknown major versions and unknown executable semantics. Permit documented additive fields only where the receiver explicitly supports them; keep AI and skill safety schemas closed. Validate size, depth, enums, references, lengths and numeric bounds before use. Invalid external records yield typed errors and safe local behavior. Preserve versioned fixtures for prior supported formats. Changing a skill version invalidates cached plans and requires requalification of affected steps.

## Gemini, voice and accessible interaction

Qualify dynamic recognition and dynamic TTS separately in English, Hindi and Marathi. Investigate separately consented cloud fallback for inadequate local coverage. Prerecorded audio may supplement fixed lessons. Keep text alternatives and require separate disclosure consent before any cloud audio request. [Voice test plan](TEST_STRATEGY.md#dynamic-voice)

**Gemini BYOK.** Expose one small adapter interface: `capabilities`, `plan(request, cancellation)`, and normalized usage/error output. Record the explicitly configured model ID. Maintain a tested capability table for text, images, structured output and limits; reconcile it against provider metadata when available. Do not infer structured-output or vision support from provider name. Use the official endpoint, OS credential storage and transient key retrieval. Keep provider setup off the learner’s home screen.

Send only a normalized intent, safe page category, allowed actions, supported predicate types and a short list of opaque candidate IDs with approved semantic labels. A raw tree, personal filename, full screen or transcript is unnecessary for initial qualification. Optional image transfer needs separate permission, a previewable minimized crop, eligible account terms and a ticket demonstrating necessity. An operating-system password flag cannot detect every secret. Disallow image transfer for unknown contexts. Provider account terms and data handling must be checked for the actual tier before live tests. [Gemini structured output](https://ai.google.dev/gemini-api/docs/structured-output) · [Gemini API terms](https://ai.google.dev/gemini-api/terms)

Use one request in flight, proposed 10-second deadline, one retry at most for an eligible transient failure within the same time and usage budget, and no automatic retries after cancellation, authentication failure, unsafe output or uncertain billing. Respect `Retry-After`; if it exceeds the remaining deadline, return local guidance. Count attempted requests, cache only safe versioned lesson data, and reserve a worst-case request budget before sending. Default spending authorization is zero. The operator sets a per-session call and currency ceiling before paid trials. Report token usage when supplied, estimated cost from a dated price sheet, and unknowns separately. Never silently switch providers or move local speech to the cloud.

**Live AI acceptance.** Qualify the three demonstrations in the [test strategy](TEST_STRATEGY.md). A provider outage leaves offline lessons available and adaptive qualification open. Future adapters require individual capability, privacy and regression qualification.

**Voice and accessibility.** Use explicit locale selection as the default for English, Hindi and Marathi. Treat automatic language detection as a suggestion the learner can correct. Push-to-talk has an obvious listening indicator, immediate stop, bounded in-memory audio and an editable text equivalent. Confirm ambiguous or consequential interpretations. Pause recognition during narration to avoid self-triggering. Expose speech rate, Repeat, written instructions, language, pause and stop in one simple surface. Keep learner language separate from Windows interface language.

Start with large labeled controls, visible keyboard focus, readable scalable text, high contrast, reduced motion, plain-language errors and stable focus order. A separate accessible instruction panel exposes what the visual outline conveys. Use text and shape as well as color. Test Narrator announcements and keyboard access with the overlay present, Devanagari clipping, 200% text enlargement, and recovery from unavailable voices or microphone denial. Qualify local recognition and dynamic speech separately for each language. If an installed voice is missing, show the full text and identify the available spoken coverage. Claim accessibility or language support only to the extent demonstrated.
