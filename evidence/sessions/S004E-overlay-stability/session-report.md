# S004E — Outline stability · PARTIAL

The original operator logs contain two successful preflights and 27 offers and paint-call acknowledgments across three physical attempts. The operator reported a correctly placed pink Text size outline by eye. Independent geometric labels and user-action verification are pending. The two Explorer runs logged 18 lease expirations total. Settings logged seven. Steady-state Explorer offers took 423.04–544.64 ms and Settings offers took 201.41–222.52 ms in these files. The controller set the lease to the last full observation's End and hid on its first timer check after 200 ms. Each full observation did semantic discovery and a second semantic lookup for freshness. [Attempt index](attempt-index.json)

Explorer and Settings each produced a controller occluded stop without attribution. The other Explorer attempt failed during worker revalidation with stale and hit-foreign, which classified a sampled hit as belonging to another process. The logs do not identify the window behind any of these stops. The harness now records the failing geometry check and a bounded window class when available, with a distinct code if the hit resolves to the harness's own outline. The exact outline HWND still receives the existing z-order exception. Point ownership and other-window overlap checks still apply.

The worker now checks its previously validated target between scoped semantic queries. It checks live identity, role, name, visibility, enabled state and bounds, geometry, and that the element at the clickable point is the target or a descendant. A fresh matching proof can renew a visible outline under the existing 200 ms rule. Loss of proof hides it. Controller checks still hide on focus loss, movement, resize, occlusion, stop or revoked consent. Full observations still decide state, offers and postconditions. A slow individual provider call may still outlast the lease. A same-window state change that retains the same live target is resolved by semantic discovery, so the intermediate checks do not establish end-to-end dismissal latency.

The build passed and the final automated run passed 63 harness checks, including seven new lease regressions, plus seven geometry tests. No build or test recovery cycle was required. Checks used the suite's own native fixture and no real-app desktop operation or Computer Use. The final source has no post-change real-app timing, placement or action measurements. [Harness results](harness-final.jsonl) · [Geometry tests](geometry.txt) · [Metadata](metadata.json)

~~~powershell
.\experiments\windows-feasibility\build.ps1
.\out\s004\GuideMeSmoke.exe test
py -3.11 -m unittest discover -s experiments/windows-feasibility -p test_measure.py -v
git diff --check
git diff --cached --check
~~~

Run the rebuilt binary from the repo root. Use one attempt at a time and close its panel before starting the next.

~~~powershell
.\out\s004\GuideMeSmoke.exe run P01
.\out\s004\GuideMeSmoke.exe run P07
~~~

For P01 use Explorer on This PC with local Documents visible. For P07 use the Accessibility overview with Text size visible. Focus the intended app and press F8 once. Observe continuity and whether the underlying control responds, then press F9 if the trial is still active. Do not change Settings values. Collect independent placement labels and keep failed logs, including target-check and geometry-rejected events.
