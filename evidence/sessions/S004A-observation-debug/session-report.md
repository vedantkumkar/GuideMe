# S004A — Explorer observation debugging · PARTIAL

## Root cause remains open

The operator reported 48/48 previous automated checks and a cold synthetic fixture lookup of 1,835 ms (2,108 ms with startup). They reproduced the real-app failure three times across Explorer Home and This PC with Documents visible. The records contain no page label before failure, so the two starting views cannot be mapped to individual files.

All three saved attempts bound a consented CabinetWClass foreground window with identified process and 120 DPI at 125%. The worker returned an invalid sample with captured window bounds, unknown state, zero candidates, null survey and no target bounds. The controller paused and confirmed worker exit with no outline shown. At 10,000,000 QPC ticks per second, sample End minus Begin gives 716.3641, 673.3238 and 709.1650 ms. These replace the prompt's estimated 67–72 ms and are below the first-read deadline. [Sanitized request](prompt.md) · [Timings and original record links](attempts.json)

## Code path and diagnosis

F8 enters Controller.Begin, which pins the allowlisted app and foreground window, creates the job-bound worker and sends a read. Program.Worker handles the request on its MTA thread, serializes Observation.Read and returns the sample. Controller.Tick deserializes it and pauses. Those steps were reached in the saved records.

The old first catch in Observation.Read collapsed failures from scope/app checks, native metadata, UIA FromHandle, root HWND/PID comparisons, Survey, semantic discovery, validation and window checks into observation-unavailable. Its second catch covered post-match freshness checks. The captured window bounds and null survey put these three failures after native window metadata and before survey assignment. Possible sites are root acquisition, root property reads or mismatch, or a failure within survey traversal or property access. A Documents duplicate would produce ambiguity after a successful survey, and a semantic locator miss would produce a missing or unknown state. A general worker startup, pipe or timeout failure conflicts with the returned sample. The original records omit the failing operation and exception and cannot distinguish the remaining causes.

[Observation.cs](../../../experiments/windows-feasibility/Observation.cs) now records phase, operation, root acquisition and identity values, bounded survey counts and exception type and HRESULT if present. It preserves the last operation on failure and records End on every return. The separate categories identify an explicit root mismatch, a null root, rejected native app identity or lost scope. The survey continues to query exact allowlisted names within the consented root and emits only bounded metadata. Exception messages, stack traces, unfiltered names and tree dumps are excluded. Consent, role and ancestry matching, geometry checks, deadlines, read-only behavior and process cancellation retain their safeguards. The Explorer locator has no speculative change.

## Verification and failed hypotheses

The existing synthetic native provider check queried one immediate child and skipped the production root cross-check and multi-name descendant survey. [Checks.cs](../../../experiments/windows-feasibility/Checks.cs) now exercises both shared paths, a root PID mismatch, the original descendant enumeration and the diagnostics roundtrip from an invalid worker scope. Both enumeration paths found the expected synthetic button. This rules out universal failure of the API or enumerator on this fixture. It does not establish Explorer's root or provider behavior. The final fixture probe took 3,660 ms including added comparisons and queries (3,980 ms including process startup). It is a different workload from the operator's earlier lookup.

The first instrumented compile failed with CS1525 at the new test's null-conditional operator. The installed compiler requires an explicit null check. After correction, the build and 46 harness checks passed (22 native, 22 synthetic, 2 protocol). The seven Python geometry tests also passed. No packages were installed.

~~~powershell
.\experiments\windows-feasibility\build.ps1
.\out\s004\GuideMeSmoke.exe test
py -3.11 -m unittest discover -s experiments/windows-feasibility -p test_measure.py -v
git diff --check
git diff --cached --check
git status --short --branch --untracked-files=all
~~~

PowerShell Get-Content and ConvertFrom-Json supplied original event timing. Python computed hashes and checked the evidence records. The three failure logs remain byte-identical to the local originals. No post-change real-app attempt was recorded. [Harness output](harness-checks.jsonl) · [Geometry output](measurement-tests.txt)

## Human retest and handoff

Run the following from the repository root on the interactive desktop.

~~~powershell
.\experiments\windows-feasibility\build.ps1
.\out\s004\GuideMeSmoke.exe run check-P01
~~~

With File Explorer on **This PC** and **Documents** visible, focus Explorer and press **F8** once. The preflight observes that window and stops. Read the new sample in out/s004/attempts and preserve its Diagnostic object. Preflight paints no outline. An unavailable result needs diagnosis at the reported operation before any locator change or scored trial. Physical placement, actual input, recovery and revocation gates remain pending. See the [operator guide](../../../experiments/windows-feasibility/README.md).

The baseline was master at a3825f065eb62231614ebc15ee103110d7c1324f with existing unstaged S004 changes. No commit or push occurred. Requested GPT-6.2 Sol, Medium, Agent. The runtime identifies gpt-6.2-sol. Effective effort, explicit mode, session ID and token total were unconfirmed. One agent worked with zero subagents. The visible conversation records an S004 “continue” and subsequent work. It provides no explicit evidence that a usage limit caused the pause. Build and Test remain in progress. S004A stops at human review. [Metadata](metadata.json)

## Follow-up verification

The attempts directory still held the three original Explorer failures and two earlier ready/stopped records. No instrumented real-app sample had been recorded. A fresh build and rerun passed 46/46 harness checks and 7/7 geometry tests. The next consented preflight remains the dependency for establishing the Explorer-specific cause. [Harness recheck](harness-recheck.jsonl)
