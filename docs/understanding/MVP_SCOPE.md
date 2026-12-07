# Recommended Windows-first MVP

GuideMe teaches two real, low-risk Windows tasks from start to finish. The user selects a task, gets one written and narrated instruction, sees the verified target, performs the action, and gets immediate feedback or safe recovery. The Windows release and a labeled key-free browser lesson are the target deliverables. This is a scope recommendation for review. Stack and architecture decisions follow evidence.

## Candidate native lessons

| Lesson | Candidate steps and observable outcomes | Recoverable mistake | Boundary |
|---|---|---|---|
| Find a practice document | With File Explorer already open at a declared starting view, guide the user to Documents and then a seeded practice folder. Verify each location and the appearance of a uniquely named synthetic document in the second location. | User opens the seeded sibling folder. Verify the actual path, then guide Back or a verified navigation control and resolve the intended folder again. | Uses only synthetic files and known local paths. Opening a file is a later extension if the default app is stable and separately covered. |
| Find where to make text larger | With Settings open at its declared starting view, guide Accessibility → Text size. Verify selected navigation state and the page title plus the relevant control. | User selects System instead. Verify the alternative page marker and guide a verified return to Accessibility. | This lesson ends at the Text size control. It does not apply a system change. |

Use declared app and OS builds with preconditions and a supported starting view. Windows 11 is the qualification baseline. Text, spoken instructions and accessible controls are available in English, Hindi and Marathi for these lessons. UI Automation locator qualification is separate from lesson-language support. Start with a declared Windows interface locale and explicitly state it. Support additional interface languages after testing their actual controls and labels. The [experiment proposal](FEASIBILITY_PROPOSAL.md) can narrow or change these candidate workflows before any public compatibility claim.

## P0 experience and boundaries

- Use task shortcuts and simple typed task selection. Include spoken core instructions, adjustable playback, repeat, show again and restart. Validate speech for all three lesson languages with fluent reviewers. Use vetted local speech or reviewed bundled narration for the fixed lessons if installed voices fall short. Maintain a complete keyboard and text path in either case. Natural voice input is a P1 lane with a push-to-talk and unclear-speech fallback test.
- Give the current target a visible outline plus a plain-language label. Put stop, pause, repeat and language controls in an accessible surface, and keep the target highlight click-through. Refresh or hide the outline promptly when app focus, position or state changes.
- Guide one user action at a time. Check a known state transition before advancing. When the state is unexpected, re-resolve it and offer a verified way back or ask the user to return to a known screen. An unrelated click with no evidence of change leaves the current step pending. Keep user control during uncertainty and recovery.
- Request explicit access to the supported app and provide a visible observation status. Keep deterministic tasks local and key-free. End observation promptly when paused or stopped. Capture, remote providers and voice recording require their respective consent where later introduced. Handle protected or credential surfaces by pausing guidance.
- Include adjustable reading and speech options, visible keyboard focus, high contrast, large controls, screen-reader labels, Devanagari text rendering, and reduced motion. Most appearance choices can wait until baseline geometry and comprehension pass.
- Ship a clean-machine-tested Windows EXE with a checksum, known compatibility, install/uninstall instructions, local-mode behavior, and tested signing status if applicable. Provide a browser-based synthetic practice lesson with task selection, state-based progress, deliberate wrong-action recovery, repeat, reset and keyboard access. Judge workflows require no API account or developer tools.

## P1–P3 choices

| Priority | Retained work | Entry gate |
|---|---|---|
| P1 | Natural voice input, broader wrong-action paths, persistence and learning progress, hint-based and independent practice, Windows 10 compatibility checks, family setup and a first Gemini BYOK adapter. Candidate scoped OCR/DOM for coverage and a small consenting user pilot. | P0 Windows support and safety evidence. Confirm runtime-provider eligibility before including Gemini in competition-dependent features. Test Marathi/Hindi recognition and secure storage separately. |
| P2 | Additional providers, more language coverage, richer assistive support, OCR/vision extensions, more supported app versions and optional Android proof of feasibility. | Demonstrated user need or gaps in the first workflows, time within the submission window, and appropriate distribution/privacy review. |
| P3 | Android release, broader platform automation, Help Me, Ollama and custom endpoints. | Independent feasibility, threat/permission review, measurable product benefit and sufficient time to ship each addition reliably. |

The broader product plan still includes video calls, photo sharing, Wi-Fi and Bluetooth, browser navigation and other supported settings. Teach these only after low-risk workflows pass, and use synthetic or explicitly controlled accounts where another person or service could be affected. Keep financial, identity, credential, purchase and destructive tasks out of the first release.

## Acceptance and fallback

1. Demonstrate both native lessons on the declared Windows build with expected steps, a known wrong branch, an unrecognized state, repeat and stop. Show user execution and independently verify postconditions. Require zero observed wrong-target highlights or false advances in the critical qualification suite.
2. Verify single-monitor DPI scales and a declared mixed-DPI setup, including movement mid-step. Limit supported configurations to proven cases and preserve adequate real-app coverage. One credible, measured native lesson can rescue a timebox, with the reduced scope and unqualified areas declared to the user. A browser simulation remains independently labeled and cannot stand in as native release evidence.
3. Complete the two offline lessons on a clean environment without keys. Check text, speech, Narrator, keyboard focus and recovery. Verify denied permission, paused or stopped observation, absent network and unavailable optional services.
4. Release test artifacts with documented scenarios, results and denominators. Use the browser demo to show the same instructional behavior on synthetic screens. Record user outcomes only after actual pilot participation and consent.

## Development roadmap for review

| Milestone | Evidence to collect | Official lifecycle contribution |
|---|---|---|
| S001 problem and risk assessment | Research, requirements, real repository state, unresolved rules and feasibility plan. | Understand |
| Next independent session, opted in by the user | Establish substantive repository instructions, evidence routine and small delivery tickets. Record actual commands available at the time. | Plan |
| Later independent feasibility session | Run the Windows proof in [the proposed experiment](FEASIBILITY_PROPOSAL.md). Use the result to decide minimum support and boundaries before expanding scope. | Plan, Build, Test when performed |
| Native core, qualification and web practice | Small implementation tickets, review diffs, deterministic and native tests, local accessibility review, clean-machine setup test and genuine failure logs. | Build, Test, Review, Document |
| Release and automation | Tested Windows artifact, synthetic judge demo, tagged release once authorized, setup and limitations, evidence manifest, CI and release proof. | Document, Ship, Automate |

Windows accuracy, offline completion and release readiness are the schedule gates. If time tightens, cut optional provider expansion, Android and extra workflows first. See [requirements](REQUIREMENTS.md) and [risks](RISK_REGISTER.md).
