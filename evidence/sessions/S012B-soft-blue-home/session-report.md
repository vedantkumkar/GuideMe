# S012B · Soft-blue Windows Home

**Status** Partial. The native Home and local QA bundle are ready for owner visual approval. Physical keyboard, Narrator, actual Windows contrast themes and fluent English, Hindi and Marathi reviews remain pending. Tickets 002 and 021 remain release gates.

The starting branch was `feature/local-development-batch`, clean at `85af2efcd667093ecc60e2f55d80f21620d8afd2`. GPT-6.2 Sol at High was requested in Agent mode. Codex desktop reported `gpt-6.2-sol` and `high` for the implementing chat. No parallel agent or graphical Computer Use was used. [Authorized scope](prompt.md) · [Metadata and hashes](metadata.json)

## Reference comparison

Compared the maximized Windows Qt client directly with the owner’s GuideMe Learning Assistant Interface PNG and with an application-only capture of the S012A baseline. The soft-grey and green design became a blue wave canvas with a blue/cyan identity, access pill, header language selection and labeled Settings. The central orb has a gradient face, static halo and microphone glyph. The integrated request field uses a conversation icon and rounded submit arrow. Pastel outline icons and short descriptions share the three equal-width desktop cards. The privacy shield sits with its message between rules. The original local vectors and shapes are drawn at render time.

The approved scope calls for three informational cards in a single wide row, one language selector in the header and plain availability labels for voice, typed help and lessons. The reference shows more tiles, duplicated language placement and interactive chevrons. The local brand mark and wave contours are original approximations. The request field sits lower than in the reference to accommodate the larger voice area and explicit status, and the shorter lesson descriptions fit a three-card row. The Windows title bar remains native. The application-only captures show the client and exclude the OS-drawn chrome.

The working area reported 1536 × 816 logical pixels at DPR 1.25 on the 1920 × 1080 display. The actual maximized client was 1536 × 793 logical pixels. It fit all of Home at 100% text with zero scrolling, as did the 1080 × 740 window in all three guide languages. The cards use two columns at intermediate widths with the third card spanning the second row. Narrow or enlarged layouts can use one column and allow vertical scroll. The 1080 × 740 English client at 200% has 554 logical pixels of scroll range.

Two targeted correction cycles were used. The first restored the intended orb size after Qt applied generic button geometry, refined the spacing and toned down side waves. The second adjusted the orb’s cyan highlight, grouped the footer icon and message, fixed the language selector’s enlarged text rendering, and softened card shadow edges. The final maximized, normal, scaled, language and Settings clients were inspected.

## Behavior and accessibility

The presentation uses native Qt inputs, buttons, selection and focus. Observation stays off until the existing consent flow authorizes a window. Pause and Stop retain their session behavior and differ visually. Enter and the arrow re-announce the unavailable typed guidance status while keeping text local. The built-in high-contrast setting and the Windows system contrast palette path suppress decorative gradients and shadows. The system color path was exercised with injected colors in a widget regression. Actual Windows theme switching and assistive technology output await manual review. No custom animation is active.

The orb exposes the static unavailable state. A future Ready state can show a user action to start. Listening, Processing and Speaking can use distinct text cues tied to confirmed capture, work and playback. Any future animation must follow reduced-motion preferences. At the 200% setting, body and control text double and the already larger heading and wordmark grow by smaller proportions.

## Evidence and private QA

The [capture harness](capture_home.py) opened the actual source window on Windows Qt and used `QWidget.grab()`. The build is verified separately using its real entry point and frozen-module comparison. App-only PNGs at normal, maximized and 200%, English/Hindi/Marathi, Settings and focused unavailable input are under `out/s012b/`. The baseline maximized PNG is in the same directory. The raw owner attachment and generated files are private. Exact capture sizes, positions and hashes are in [metadata](metadata.json). Commands, contrast pairs and automated results are in the [verification transcript](tests.txt).

The verified rebuild is at `dist/GuideMe/GuideMe.exe`. The running S012A executable initially blocked direct replacement. Its complete inventory still matched after that attempt, and the owner closed the old window so the staged build could be copied into place. The previous one-folder build is preserved at `out/s012b/prior-dist-GuideMe/`. `out/s012b/GuideMe-S012B-Windows.zip` includes the verified executable and adjacent `_internal/` runtime tree under `GuideMe/`. `out/s012b/GuideMe-S012B-files.sha256` lists every packaged file. Smoke passed for the staged copy, the final `dist` executable and the executable extracted from the ZIP. Extract the entire archive for private Windows QA.

The production diff is limited to `guideme/home.py`, `guideme/home_art.py` and `guideme/home_copy.py`. `tests/test_home.py` exercises the changed presentation. The evidence session, manifest, model usage, Evidence Pack and current context record the work.
