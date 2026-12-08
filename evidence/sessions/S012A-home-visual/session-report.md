# S012A · Ticket 006 Home visual correction

**Status** Partial. Ready for independent review and owner visual approval. Physical keyboard, Windows Narrator and fluent English, Hindi and Marathi checks follow visual approval. Tickets 002 and 021 remain release gates.

Started from clean `feature/local-development-batch` at `f3997e66cb631e1c6d02a17aa86ca3900860d372`. The owner authorized the reference-driven correction. The implementation chat requested GPT-6.2 Sol Medium and Codex desktop reported `gpt-6.2-sol` with `medium` for that chat. [Authorized scope](prompt.md) · [Configuration and hashes](metadata.json)

The Windows Home uses the supplied cool-grey and green palette, a compact identity and access strip, a mint-ringed microphone, an inset arrow in the request field, and exactly three planned lesson cards. The footer pairs the guide language selector with window-access reassurance. The cards are informational. The Home states that voice and typed help are unavailable, and Enter or the arrow re-announces the typed request limitation locally. Settings opens text size and high contrast and returns focus to the gear. The session bar appears when there is session status to present. Pause is outlined and Stop is filled when actionable. The existing worker, explicit consent and cancellation callbacks are intact. Enabled controls use immediate Qt hover, pressed and focus feedback. There is no custom motion because instantaneous feedback avoids depending on a Windows animation preference bridge.

Windows Qt selected Segoe UI Variable for English and uses installed Nirmala UI and Mangal in its Devanagari font list. The responsive checks cover English, Hindi and Marathi at 100% and 200%, including the narrowest client and scrolling the language selector into view by Tab. The normal secondary text and form boundary color measures 4.74:1 on the canvas and 5.14:1 on white. White on the green action fill measures 9.52:1. The high-contrast focus color measures 10.67:1 against white. These are selected token pairs and programmatic widget checks. Fluent review, Windows system contrast theme behavior and screen-reader output require human verification.

## Verification

| Check | Result |
| --- | --- |
| Windows Qt | Four tests passed, including 24 layout combinations. |
| Offscreen product and owned fixtures | Final isolated run passed 73, including all eight owned fixtures. The native-font test passed in the Windows Qt profile. Two earlier runs had intermittent native fixture failures. The clean baseline and S012A passed consecutive isolated runs. The cause of the earlier failures is unconfirmed. |
| Measurement regressions | Seven tests passed. |
| Source and package | Both smoke runs exited 0. The embedded Home modules match compiled final source, and smoke also passed after extracting the portable ZIP. |

Exact commands, environment, and earlier failures are in the [test transcript](tests.txt).

## Private visual evidence

The [capture harness](capture_home.py) opens the real source `GuideMeWindow` on Windows Qt and saves its client pixels using `QWidget.grab()`. It uses the same Home modules as the frozen executable and records no desktop pixels, window enumeration, personal text or reference attachment. The English idle client is 667 × 653 logical pixels at Windows DPR 1.25, producing 834 × 816 PNGs. At 100% the full Home fits. At 200% the cards stack and scroll vertically. Actual viewport sizes, scroll positions and SHA-256 hashes are recorded in the [transcript](tests.txt). The PNGs are private, ignored QA artifacts under `out/s012a/home/`.

## Private portable distribution

The one-folder build lives at `dist/GuideMe/`. Keep `GuideMe.exe` beside the entire `_internal/` directory, including bundled Qt DLLs, platform plugins and Python runtime files. `out/s012a/GuideMe-S012A-Windows.zip` contains the complete `GuideMe/` tree and `out/s012a/GuideMe-S012A-files.sha256` lists the paths and hashes of all files. Extract the whole ZIP and open `GuideMe/GuideMe.exe` for operator review. This is a local QA artifact. [Verification transcript](tests.txt)
