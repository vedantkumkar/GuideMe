using System;
using System.Diagnostics;
using System.Drawing;
using System.Linq;
using System.Collections.Generic;
using System.Threading;
using System.Windows.Automation;
using System.Windows.Forms;

namespace GuideMeSmoke {
    internal static class Checks {
        static int failures;
        static void Check(string name,bool ok) {
            Console.WriteLine(Program.Json.Serialize(new {check=name,passed=ok}));
            if (!ok) failures++;
        }
        static Sample S(string state) {
            var targets=new Dictionary<string,string> {{"this-pc","Documents"},{"documents","practice"},
                {"sibling","Back"},{"home","Accessibility"},{"system","Accessibility"},{"accessibility","Text size"}};
            string target;
            targets.TryGetValue(state,out target);
            return new Sample {State=state,Target=target,Id="test",Candidates=target==null?0:1,Bounds=target==null?null:new[]{1,2,8,9}};
        }
        static bool Route(string id,params string[] states) {
            var t=new Trial(id);
            for(int i=0;i<states.Length;i++) {
                var d=t.Decide(S(states[i]));
                if(i==states.Length-1) return d=="verified-end";
                if(d!="offer") return false;
                t.Offered();
            }
            return false;
        }
        internal static int Provider(IntPtr hwnd) {
            // Native dry run is restricted to this binary's dedicated synthetic test window.
            using(var owner=Process.GetProcessById(Native.Pid(hwnd))) {
                if(owner.MainModule.FileName!=Process.GetCurrentProcess().MainModule.FileName) return 2;
            }
            bool ok=false;
            var t=new Thread(()=>{
                try {
                    var elapsed=Stopwatch.StartNew();
                    var detail=new ObservationDiagnostic {Phase="root"};
                    var root=Observation.AcquireRoot(hwnd,Native.Pid(hwnd),detail);
                    Check("native.provider-shared-root-identity",root!=null && detail.RootAcquired);
                    if (root==null) return;
                    var mismatch=new ObservationDiagnostic {Phase="root"};
                    Check("native.provider-root-pid-mismatch",
                        Observation.AcquireRoot(hwnd,0,mismatch)==null && mismatch.Category=="root-identity-mismatch"
                        && mismatch.RootAcquired && mismatch.RootProcessId==Native.Pid(hwnd));
                    if (root.Current.Name!="S004 native test fixture") { Console.WriteLine("fixture-title-mismatch"); return; }
                    var match=root.FindAll(TreeScope.Children,new AndCondition(
                        new PropertyCondition(AutomationElement.NameProperty,"S004 synthetic button"),
                        new PropertyCondition(AutomationElement.ControlTypeProperty,ControlType.Button)));
                    Console.WriteLine("fixture direct child matches: "+match.Count);
                    ok=match.Count==1 && !match[0].Current.IsEnabled;
                    var labels=new[]{"S004 synthetic button","S004 absent label"};
                    var previous= root.FindAll(TreeScope.Descendants,new OrCondition(labels
                        .Select(label=>(Condition)new PropertyCondition(AutomationElement.NameProperty,label)).ToArray()));
                    Check("native.provider-existing-descendant-enumeration",previous.Cast<AutomationElement>().Count()==1);
                    detail.Phase="survey";
                    var survey=Observation.Survey(root,labels,detail,()=>{});
                    Check("native.provider-shared-bounded-survey",survey.Length==1 && detail.SurveyMatches==1 && detail.SurveyEntries==1);
                    Check("fixture.survey-parent-role-present",Observation.SurveyParentRole(()=>root,
                        parent=>ControlType.Pane)==ControlType.Pane.ProgrammaticName);
                    Check("fixture.survey-parent-role-null-control-type",
                        Observation.SurveyParentRole(()=>root,parent=>null)==null);
                    Check("fixture.survey-parent-role-unsupported-control-type",
                        Observation.SurveyParentRole(()=>root,parent=>AutomationElement.NotSupported)==null);
                    Check("fixture.survey-parent-role-absent-parent",
                        Observation.SurveyParentRole(()=>null,parent=>{throw new InvalidOperationException();})==null);
                    Check("fixture.survey-parent-role-disappeared-parent",
                        Observation.SurveyParentRole(()=>root,parent=>{throw new ElementNotAvailableException();})==null);
                    Check("fixture.survey-parent-role-element-lost-during-walk",
                        Observation.SurveyParentRole(()=>{throw new ElementNotAvailableException();},parent=>ControlType.Pane)==null);
                    ok=ok && failures==0;
                    Console.WriteLine("uia_fixture_lookup_ms="+elapsed.ElapsedMilliseconds);
                } catch(Exception e) { Console.WriteLine("fixture-provider-"+e.GetType().Name); ok=false; }
            });
            t.SetApartmentState(ApartmentState.MTA); t.Start(); t.Join(); return ok?0:1;
        }
        internal static int Run() {
            Check("synthetic.pc-breadcrumb",Observation.BreadcrumbState(new[]{"This PC"},"practice","sibling")=="this-pc");
            Check("synthetic.cloud-documents-rejected",Observation.BreadcrumbState(new[]{"OneDrive","Documents"},"practice","sibling")=="unknown");
            Check("synthetic.home-rejected",Observation.BreadcrumbState(new[]{"Home"},"practice","sibling")=="unknown");
            Check("synthetic.documents-not-ancestor-only",Observation.BreadcrumbState(new[]{"Documents","other"},"practice","sibling")=="unknown");
            var bounds=Rectangle.FromLTRB(10,20,40,60);
            long ms=Stopwatch.Frequency/1000;
            var proof=new TargetCheck {Id="target",Bounds=new[]{10,20,40,60},CheckedAt=160*ms};
            Check("synthetic.lease-progress-renews-current-target",
                Controller.CanRenew(proof,"target",bounds,100*ms,90*ms,185*ms));
            Check("synthetic.lease-progress-cannot-repaint",
                !Controller.CanRenew(proof,"target",Rectangle.Empty,100*ms,90*ms,185*ms));
            Check("synthetic.lease-progress-rejects-changed-id",
                !Controller.CanRenew(proof,"different",bounds,100*ms,90*ms,185*ms));
            Check("synthetic.lease-progress-rejects-moved-target",
                !Controller.CanRenew(proof,"target",Rectangle.FromLTRB(11,20,41,60),100*ms,90*ms,185*ms));
            Check("synthetic.lease-progress-rejects-stale-proof",
                !Controller.CanRenew(proof,"target",bounds,100*ms,90*ms,361*ms));
            Check("synthetic.lease-progress-rejects-prior-request",
                !Controller.CanRenew(proof,"target",bounds,161*ms,90*ms,185*ms));
            proof.Reason="target-hit-changed";
            Check("synthetic.lease-progress-rejects-invalid-hit",
                !Controller.CanRenew(proof,"target",bounds,100*ms,90*ms,185*ms));
            Check("synthetic.explorer-direct",Route("W01","this-pc","documents","practice-end"));
            Check("synthetic.explorer-recovery",Route("W02","this-pc","documents","sibling","documents","practice-end"));
            Check("synthetic.settings-direct",Route("W03","home","accessibility","text-size-end"));
            Check("synthetic.settings-recovery",Route("W04","home","system","accessibility","text-size-end"));
            Check("synthetic.skipped-step",!Route("W01","this-pc","practice-end"));
            Check("synthetic.skipped-recovery",!Route("W04","home","accessibility","text-size-end"));
            var trial=new Trial("W01");
            Check("synthetic.unoffered-transition",trial.Decide(S("documents"))=="pause");
            Check("synthetic.unknown-branch",trial.Decide(S("unknown"))=="pause");
            Check("synthetic.unchanged",trial.Decide(S("this-pc"))=="offer" && trial.Decide(S("this-pc"))=="offer");
            foreach (int count in new[]{0,2}) {
                var s=S("this-pc"); s.Candidates=count;
                Check("synthetic.count-"+count,trial.Decide(s)=="pause");
            }
            foreach(var reason in new[]{"disabled-hidden-or-foreign","occluded-or-unconfirmed-hit","stale","window-changed","observation-unavailable"}) {
                var s=S("this-pc"); s.Reason=reason;
                Check("synthetic.reject-"+reason,trial.Decide(s)=="pause");
            }
            var wrong=S("this-pc"); wrong.Target="Text size";
            Check("synthetic.reject-wrong-semantic-target",trial.Decide(wrong)=="pause");
            var empty=S("this-pc"); empty.Bounds=new[]{8,2,8,9};
            Check("synthetic.reject-empty-geometry",trial.Decide(empty)=="pause");
            var positive=new Trial("P01");
            positive.Decide(S("this-pc")); positive.Offered();
            Check("synthetic.positive-postcondition",positive.Decide(S("documents"))=="observed-target-outcome");
            Check("synthetic.cold-start-deadline",!Controller.TimedOut(0,3*Stopwatch.Frequency,true) &&
                Controller.TimedOut(0,7*Stopwatch.Frequency,true));
            var pre=new Trial("check-P01");
            Check("synthetic.preflight-never-offers",pre.Decide(S("this-pc"))=="preflight-match");
            var sample=S("this-pc");
            Check("protocol.roundtrip",Program.Json.Deserialize<Sample>(Program.Json.Serialize(sample)).Valid);
            using(var f=new Form { Text="S004 native test fixture" })
            using(var b=new Button {Text="S004 synthetic button",Enabled=false})
            using(var o=new Outline()) {
                f.Controls.Add(b);
                var h=f.Handle; var child=b.Handle;
                Check("native.hidden-fixture-window",!Native.IsWindowVisible(h));
                Check("native.wrong-app-rejected",!Native.App(h,true) && !Native.App(h,false));
                Check("native.hidden-root-rejected",!Native.Current(h,Native.Pid(h)));
                Check("native.outline-created-hidden",!Native.IsWindowVisible(o.Handle));
                Check("native.pmv2",Native.AreDpiAwarenessContextsEqual(Native.GetThreadDpiAwarenessContext(),(IntPtr)(-4)));
                Native.ShowWindow(h,4); // SW_SHOWNOACTIVATE on our synthetic fixture only
                Native.SetWindowPos(h,(IntPtr)(-1),0,0,0,0,0x0013);
                Application.DoEvents();
                var interior=f.RectangleToScreen(new Rectangle(36,64,110,35));
                var border=new Point(interior.Left-1,interior.Top+10);
                var center=new Point(interior.Left+10,interior.Top+10);
                var before=Native.GetForegroundWindow();
                bool clear=Native.WindowFromPoint(border)==h && Native.WindowFromPoint(center)==h;
                Check("native.fixture-hit-before-outline",clear);
                if (clear) {
                    o.PaintAt(interior);
                    Application.DoEvents();
                    Check("native.outline-visible-window",Native.IsWindowVisible(o.Handle));
                    Check("native.outline-window-bounds",Native.WindowBounds(o.Handle)==Rectangle.Inflate(interior,2,2));
                    Check("native.foreground-same-at-sample",before!=IntPtr.Zero && Native.GetForegroundWindow()==before);
                    Check("native.center-hit-fixture",Native.WindowFromPoint(center)==h);
                    Check("native.border-hit-fixture",Native.WindowFromPoint(border)==h);
                    o.Clear();
                    Check("native.outline-hidden-after-clear",!Native.IsWindowVisible(o.Handle));
                }
                using(var p=Program.Start("test-provider "+h.ToInt64())) {
                    var sw=Stopwatch.StartNew();
                    // Dispatch UIA messages continuously while the fixture provider runs.
                    using (var poll=new System.Windows.Forms.Timer { Interval=15 }) {
                        poll.Tick+=(sender,args)=>{
                            if (p.HasExited || sw.ElapsedMilliseconds>=5000) Application.ExitThread();
                        };
                        poll.Start();
                        Application.Run();
                    }
                    if (!p.HasExited) { p.Kill(); p.WaitForExit(); }
                    using (var output=p.StandardOutput) {
                        string line;
                        while ((line=output.ReadLine())!=null) {
                            if (line.StartsWith("{",StringComparison.Ordinal)) Console.WriteLine(line);
                            else Console.WriteLine(Program.Json.Serialize(new {provider_detail=line}));
                        }
                    }
                    Check("native.scoped-uia-disabled-button",p.ExitCode==0);
                    Console.WriteLine(Program.Json.Serialize(new {native_fixture_process_including_startup_ms=sw.ElapsedMilliseconds}));
                }
            }
            // Exercise the ordinary controller's withheld-consent close path. No hotkey or input.
            using(var panel=new Controller(new Trial("check-P01"),true)) {
                Check("native.withheld-no-observer",!panel.ObserverStarted);
                panel.Dispose();
                Check("native.cancel-before-bind-no-worker",!panel.ObserverStarted);
            }
            using(var waiting=Program.Start("worker 0 0 settings 0")) {
                using(var job=WorkerJob.Attach(waiting)) {
                    Check("native.idle-worker-alive",!waiting.HasExited);
                    long issued=Stopwatch.GetTimestamp();
                    var pending=waiting.StandardOutput.ReadLineAsync();
                    while (!Controller.TimedOut(issued,Stopwatch.GetTimestamp())) Thread.Sleep(15);
                    Check("synthetic.delayed-provider-timeout",!pending.IsCompleted);
                }
                Check("native.cancel-job-terminates-worker",waiting.WaitForExit(2000));
            }
            using (var rejected=Program.Start("worker 0 0 settings 0")) {
                using (var job=WorkerJob.Attach(rejected)) {
                    rejected.StandardInput.WriteLine("read"); rejected.StandardInput.Close();
                    bool exited=rejected.WaitForExit(3000);
                    var result=exited ? rejected.StandardOutput.ReadLine() : null;
                    var sampleResult=result==null?null:Program.Json.Deserialize<Sample>(result);
                    Check("native.worker-rejects-invalid-scope",sampleResult!=null &&
                        sampleResult.Reason=="observation-unavailable");
                    Check("protocol.worker-scoped-diagnostic",sampleResult!=null && !sampleResult.Valid &&
                        sampleResult.Diagnostic!=null && sampleResult.Diagnostic.Phase=="binding" && sampleResult.Diagnostic.Operation=="foreground-scope" &&
                        sampleResult.Diagnostic.Category=="scope-changed" && sampleResult.Diagnostic.HResult!=null &&
                        !sampleResult.Diagnostic.RootAcquired && sampleResult.Survey==null && sampleResult.End>=sampleResult.Begin);
                }
            }
            return failures==0 ? 0 : 1;
        }
    }
}
