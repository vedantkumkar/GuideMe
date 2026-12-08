# S005 — Product foundation

Ticket 004 passed its foundation checks and awaits human review. The clean starting point was `master` at `51175e4148d9daa299ee2c9691216f7971b54926`. The [approved roadmap entry](../../../docs/ROADMAP.md) supplied the acceptance criteria. The baseline had no standalone Ticket 004 document. [Ticket status](../../../docs/tickets/TICKET-004-PRODUCT-FOUNDATION.md)

## Acceptance results

| Criterion | Result and evidence |
| --- | --- |
| Minimal standard-user launch and exit | PASS. The source and frozen Qt shell opened and exited with code 0 via the timed smoke entry point. `IsUserAnAdmin()` returned 0 for the launch environment. The app started with observation off. |
| Typed contracts and reducer seams | PASS. Immutable session, grant and reply types separate Verified Skill and Adaptive AI request paths. Tests covered missing and revoked scope, repeat replies, an expired reply, and stale replies after restart. |
| Cancellable worker and UI Stop | PASS. A child entered a blocking read and signalled readiness using a synthetic marker. Clicking Stop cleared active status synchronously, invalidated the generation, killed the child, and discarded its reply. A restarted child stopped via Escape. Tests also covered closing during startup, watchdog expiry, launch failure and nonzero exit. |
| Packaging skeleton | PASS. A Windows one-folder build completed. The executable passed the smoke and worker entry checks. The Qt Widgets DLL is present as a separate file. |

## Commands and results

- `git status --short --branch` and `git rev-parse HEAD` confirmed the approved baseline and clean tree.
- `py -3.11 -m venv .venv` created the local environment. Installing `PySide6-Essentials==6.10.2 PyInstaller==6.22.2` with that interpreter succeeded. `python -m pip install -r requirements-build.txt` confirmed both pins and `python -m pip check` reported no broken requirements. Product commands below use `.venv/Scripts/python.exe`.
- `python -m guideme --smoke` returned 0. The environment reported Windows 11 Home Single Language x64 build 26200, Python 3.11.9 and `ctypes.windll.shell32.IsUserAnAdmin()` equal to 0.
- `python -m unittest discover -s tests -v` passed 13 of 13 on both runs. The recorded run took 3.093 seconds. Tests drove the application's Qt widgets in-process using QtTest with offscreen rendering. [Test transcript](tests.txt)
- `python -m PyInstaller --noconfirm packaging/GuideMe.spec` returned 0. PowerShell launched `dist/GuideMe/GuideMe.exe` with `Start-Process -PassThru` and a 15-second wait per run. Both `--smoke` and `--native-worker` returned 0. `Get-FileHash -Algorithm SHA256` recorded the local executable hash. [Metadata](metadata.json)
- Evidence verification used an inline `py -3.11 -` script for the manifest and linked artifacts. The Git review used `git diff --check`, `git diff --cached --check`, and `git diff --no-index --check -- /dev/null <file>` for each untracked file.

## Implementation and limits

- `guideme/` contains the entry point, Qt shell, typed contracts, session and process adapter. The child boundary carries the S004 process-isolation design into the Qt event loop. It passes no window token or screen data to the child. The placeholder always abstains. Real UIA, overlay rendering, lesson progression and provider integration remain subsequent ticket work.
- `tests/` exercises the lifecycle with synthetic children and scopes. `packaging/GuideMe.spec`, `requirements.txt` and `requirements-build.txt` support the local one-folder build. Qt is used for the approved shell and asynchronous process ownership.
- Installed dependency metadata reported PySide6 Essentials and Shiboken 6.10.2 as LGPL-3.0-only/GPL-2.0-only/GPL-3.0-only alternatives, and PyInstaller 6.22.2 as GPLv2-or-later with its distribution exception. Build dependencies resolved to altgraph 0.17.5 (MIT), packaging 26.4 (Apache-2.0 or BSD-2-Clause), pefile 2024.8.26 (MIT), pyinstaller-hooks-contrib 2026.10 (Apache/GPLv2 classifiers), pywin32-ctypes 0.2.3 (BSD-3-Clause), and setuptools 65.5.0 (MIT classifier). The local build leaves clean-machine packaging, the exact redistribution inventory and DLL replacement testing open. [Qt wheel metadata](https://pypi.org/project/PySide6-Essentials/6.10.2/) · [PyInstaller metadata](https://pypi.org/project/pyinstaller/6.22.2/)
- The evidence update covers `AGENTS.md`, `.agent/CONTEXT.md`, `docs/ROADMAP.md`, the Ticket 004 status, `EVIDENCE_PACK.md`, the manifest, the model-usage log and this session folder. S004 remains PARTIAL, with zero new real-app trials. Tickets 002 and 021 remain release gates.

The chat metadata confirmed `gpt-6.2-sol` with medium reasoning. Agent mode was requested and the metadata did not expose the mode. One agent performed the work with no Computer Use. Ticket 005 is the proposed next implementation after review.
