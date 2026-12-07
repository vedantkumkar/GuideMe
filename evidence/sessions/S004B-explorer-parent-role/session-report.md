# S004B — Explorer survey parent role · PARTIAL

The operator's consented preflight ran on **Explorer Home**, as identified in their screenshot report. The worker acquired the consented window and process. The survey found five allowlisted matches, completed four rows and failed on the fifth at survey-parent-role with NullReferenceException and HRESULT 80004003. The sample took 637.0083 ms at 10 MHz QPC. The controller paused, confirmed worker exit and displayed no outline. The exact JSONL is preserved with its digest and derived fields. [Attempt record](attempt.json)

## Cause and correction

The failing expression was parent==null?null:parent.Current.ControlType.ProgrammaticName. The parent already had a null check and Current is a value type. The unguarded reference at the call site was the returned ControlType object. The log identifies the expression, and the null-control-type regression models that failure. The underlying reason the Explorer provider failed to supply the role is unknown. [UI Automation element properties](https://learn.microsoft.com/en-us/dotnet/framework/ui-automation/get-ui-automation-element-properties)

[Observation.cs](../../../experiments/windows-feasibility/Observation.cs) now requests the parent control type without a UIA default and checks the type before accessing ProgrammaticName. An absent parent, a null or unsupported control type, or ElementNotAvailableException during the optional parent walk or property read leaves parent_role null. The survey can continue. Other exceptions still reach the existing failure handler. Survey ancestry is diagnostic only. Semantic matching still requires the verified Explorer tree, typed Documents target, a unique candidate and visibility and geometry validation. [AutomationElement.NotSupported](https://learn.microsoft.com/en-us/dotnet/api/system.windows.automation.automationelement.notsupported?view=windowsdesktop-10.0)

## Verification

[Checks.cs](../../../experiments/windows-feasibility/Checks.cs) adds six injected parent-role checks covering a valid type, a null type, the unsupported sentinel, absent parent, loss during the walk and loss during the property read. The existing real UIA survey on a dedicated synthetic window and existing safety regressions passed.

The build succeeded. All 52 harness checks and seven geometry tests passed. The harness count includes 22 native fixture or Windows API checks, 22 synthetic checks, two protocol checks and six new injected cases. No post-change real Explorer preflight or physical trial was performed. [Harness output](harness-checks.jsonl) · [Geometry output](measurement-tests.txt)

~~~powershell
.\experiments\windows-feasibility\build.ps1
.\out\s004\GuideMeSmoke.exe test
py -3.11 -m unittest discover -s experiments/windows-feasibility -p test_measure.py -v
git diff --check
git diff --cached --check
git status --short --branch
~~~

Start with the failing **Explorer Home** view, focus Explorer and press F8 once after launching the new preflight. Home can still return unknown-state because check-P01 expects This PC. Inspect the survey and reason in the new JSONL under out/s004/attempts. Then repeat the command in a fresh process on **This PC** with Documents visible to test the intended state. Both runs are preflights. Physical smoke scoring remains open.

~~~powershell
# Run from the repository root.
.\experiments\windows-feasibility\build.ps1
.\out\s004\GuideMeSmoke.exe run check-P01
~~~

The baseline was master at a3825f065eb62231614ebc15ee103110d7c1324f with existing unstaged S004 and S004A changes. GPT-6.2 Sol, Medium and Agent were requested. The runtime identified gpt-6.2-sol. Effective effort and explicit mode are unconfirmed. One agent worked with zero subagents. No commit, push or new ticket was started. [Metadata](metadata.json)
