# S004D — Interrupted feasibility recovery · PARTIAL

Recovered the S004C changes from the unstaged worktree. The Explorer breadcrumb and Desktop ancestry locators, hosted Settings scope checks and occlusion rejection are present. S004D used the terminal only. The existing automated suite renders its own synthetic fixture and uses no real app or desktop input.

The compact Settings overview now requires an Accessibility breadcrumb and a unique visible Visual effects list item. Text size candidates must be list items directly under the same content group as Visual effects. The compact endpoint requires Accessibility and Text size breadcrumbs in the same group and a visible Text size slider. The selected-navigation path retains its existing checks. Compact Home and System navigation remain unqualified because the saved logs provide no verified compact Accessibility navigation control in those views. The prior compact overview result predates this final tightening.

The first build passed. The existing suite passed 56/56 harness checks and 7/7 Python geometry tests. Zero correction cycles and zero post-change real-app trials. No Desktop Computer Use, commits, pushes or subagents. Saved S004C original logs were copied byte-for-byte and indexed. [Recovered S004C record](../S004C-native-testing/session-report.md) · [Harness results](harness-checks.jsonl) · [Geometry results](geometry.txt)

~~~powershell
.\experiments\windows-feasibility\build.ps1
.\out\s004\GuideMeSmoke.exe test
py -3.11 -m unittest discover -s experiments/windows-feasibility -p test_measure.py -v
git diff --check
git diff --cached --check
~~~

From the repository root, launch .\out\s004\GuideMeSmoke.exe run check-P01 with Explorer on This PC and local Documents visible. Then launch .\out\s004\GuideMeSmoke.exe run check-P07 with Settings on the Accessibility overview and both content rows visible. Close the previous panel between runs. Keep the target unobstructed, focus its app and press F8 once per run. New logs are under out/s004/attempts. These preflights leave physical painting, input, focus and workflow qualification open.
