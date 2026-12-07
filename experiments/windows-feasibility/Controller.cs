using System;
using System.Diagnostics;
using System.Drawing;
using System.IO;
using System.Threading.Tasks;
using System.Windows.Forms;

namespace GuideMeSmoke {
    internal sealed class Controller : Form {
        readonly Trial trial;
        readonly Outline outline=new Outline();
        readonly Label status=new Label { AutoSize=false,Dock=DockStyle.Fill };
        readonly Button stop=new Button { Text="Stop and revoke (F9)",Dock=DockStyle.Bottom,Height=38 };
        readonly Timer timer=new Timer { Interval=25 };
        readonly StreamWriter log;
        Process worker;
        WorkerJob job;
        bool confirmingEnd, received;
        Task<string> reply;
        IntPtr root;
        int pid;
        long issued,lease;
        Rectangle window, painted;
        uint dpi;
        bool active,ended;
        internal bool ObserverStarted { get; private set; }
        string identity;
        internal Controller(Trial t,bool automatedCheck=false) {
            trial=t;
            Text="GuideMe S004 | "+t.Id;
            TopMost=true; ClientSize=new Size(360,155);
            // Keep the consent panel away from the navigation pane on startup.
            StartPosition=FormStartPosition.Manual;
            var workspace=Screen.PrimaryScreen.WorkingArea;
            Location=new Point(workspace.Right-Width-16,workspace.Bottom-Height-16);
            Controls.Add(status); Controls.Add(stop);
            status.Text="Observation is off. Focus the intended "+(t.Explorer ? "Explorer" : "Settings")+
                " window. Press F8 there to consent to read that window for this attempt. F9 stops.";
            var folder=Path.Combine(Program.Dir,automatedCheck ? "test-attempts" : "attempts");
            Directory.CreateDirectory(folder);
            var name=t.Id+"-"+Guid.NewGuid().ToString("N")+".jsonl";
            log=new StreamWriter(new FileStream(Path.Combine(folder,name),FileMode.CreateNew,FileAccess.Write,FileShare.Read));
            log.AutoFlush=true;
            Event("ready",new {trial=t.Id,utc=DateTime.UtcNow.ToString("o"),display=Program.Inventory(),qpc_frequency=Stopwatch.Frequency});
            Shown+=(s,e)=>{
                if (!Native.RegisterHotKey(Handle,8,0x4000,0x77) || !Native.RegisterHotKey(Handle,9,0x4000,0x78))
                    End("hotkey-unavailable");
            };
            stop.Click+=(s,e)=>End("revoked");
            timer.Tick+=(s,e)=>{try { Tick(); } catch(Exception) { End("controller-error"); }};
            FormClosing+=(s,e)=>End("closed");
        }
        void Event(string kind,object data) {
            log.WriteLine(Program.Json.Serialize(new {event_type=kind,qpc=Stopwatch.GetTimestamp(),data=data}));
        }
        protected override void WndProc(ref Message m) {
            if (m.Msg==0x0312) {
                try {
                    if ((int)m.WParam==9) End("revoked");
                    if ((int)m.WParam==8 && !active && !ended) Begin();
                } catch(Exception) { End("start-error"); }
            } else base.WndProc(ref m);
        }
        void Begin() {
            root=Native.GetForegroundWindow(); pid=Native.Pid(root);
            var subject=Native.ObservationWindow(root,trial.Explorer);
            if (subject==IntPtr.Zero || !Native.Current(root,pid)) { End("scope-rejected"); return; }
            window=Native.WindowBounds(root); dpi=Native.GetDpiForWindow(root);
            var overlay=outline.Handle;
            Native.UnregisterHotKey(Handle,8);
            active=true;
            Event("consent",new {hwnd=root.ToInt64(),pid=pid,root_class=Native.Class(root),subject_hwnd=subject.ToInt64(),subject_pid=Native.Pid(subject),dpi=dpi,
                app_version=FileVersionInfo.GetVersionInfo(Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.Windows),trial.Explorer?"explorer.exe":@"ImmersiveControlPanel\SystemSettings.exe")).FileVersion,
                app=trial.Explorer?"explorer":"settings",focus="bound-window",preflight=trial.Preflight});
            worker=Program.Start("worker "+root.ToInt64()+" "+pid+" "+(trial.Explorer?"explorer":"settings")+(trial.Preflight?"-check":"")+" "+overlay.ToInt64()+" "+subject.ToInt64()+" "+Native.Pid(subject));
            job=WorkerJob.Attach(worker);
            ObserverStarted=true;
            status.Text="Observing the selected window. F9 stops. Waiting for a verified screen.";
            timer.Start();
            Request();
        }
        void Request() {
            issued=Stopwatch.GetTimestamp();
            worker.StandardInput.WriteLine("read");
            worker.StandardInput.Flush();
            reply=worker.StandardOutput.ReadLineAsync();
        }
        void HideOutline(string reason) {
            outline.Clear();
            if (!painted.IsEmpty) Event("hide-call",new {reason=reason});
            painted=Rectangle.Empty; identity=null;
        }
        void End(string reason) {
            if (ended) return;
            ended=true; active=false; timer.Stop();
            // Hide first, before diagnostics or waiting for provider termination.
            outline.Clear();
            var hide=Stopwatch.GetTimestamp();
            if (worker!=null) {
                if (job!=null) { job.Dispose(); job=null; }
                else if (!worker.HasExited) worker.Kill();
                if (!worker.WaitForExit(1500)) {
                    worker.Kill();
                    if (!worker.WaitForExit(1500)) {
                        Event("termination-unconfirmed",new {reason=reason});
                        status.Text="Observer exit unconfirmed. End this experiment immediately.";
                        return;
                    }
                }
                worker.Dispose(); worker=null;
            }
            Native.UnregisterHotKey(Handle,8); Native.UnregisterHotKey(Handle,9);
            Event("stopped",new {reason=reason,hide_call_qpc=hide,worker_exited=true,had_outline=!painted.IsEmpty});
            status.Text="Observation off. "+reason+". Close this panel to finish the attempt.";
            stop.Enabled=false;
        }
        internal static bool TimedOut(long start,long now,bool first=false) {
            // The initial COM/provider load has no active outline. Later reads
            // have a shorter deadline, independent of the 200 ms paint lease.
            return Program.Ms(now-start)>(first ? 6000 : 2000);
        }
        internal static bool CanRenew(TargetCheck check,string id,Rectangle bounds,long issued,long lease,long now) {
            return check.Reason==null && !bounds.IsEmpty && check.Id==id &&
                check.Bounds!=null && check.Bounds.Length==4 && Program.Rect(check.Bounds)==bounds &&
                check.CheckedAt>=issued && check.CheckedAt>lease && check.CheckedAt<=now && Program.Ms(now-check.CheckedAt)<=200;
        }
        bool ClearForPaint(Rectangle bounds,string reason) {
            var detail=new ObservationDiagnostic();
            if (Native.Clear(root,outline.Handle,bounds,detail)) return true;
            outline.Clear();
            Event("geometry-rejected",new {reason=reason, detail.GeometryCheck, detail.OverlapClass});
            End(reason);
            return false;
        }
        void Tick() {
            if (!active) return;
            if (!Native.Current(root,pid)) { End("lost-foreground"); return; }
            if (window!=Native.WindowBounds(root) || dpi!=Native.GetDpiForWindow(root)) { End("window-changed"); return; }
            long now=Stopwatch.GetTimestamp();
            if (!painted.IsEmpty) {
                if (!ClearForPaint(painted,"occluded")) return;
                if (Program.Ms(now-lease)>200) {
                    HideOutline("lease-expired");
                    status.Text="Observing. Waiting for a current target. F9 stops.";
                }
            }
            if (TimedOut(issued,now,!received)) { End("provider-timeout"); return; }
            if (!reply.IsCompleted) return;
            string line=reply.GetAwaiter().GetResult();
            if (line==null) { End("provider-exited"); return; }
            const string prefix="target-check ";
            if (line.StartsWith(prefix,StringComparison.Ordinal)) {
                var check=Program.Json.Deserialize<TargetCheck>(line.Substring(prefix.Length));
                if (!painted.IsEmpty) {
                    if (CanRenew(check,identity,painted,issued,lease,Stopwatch.GetTimestamp())) lease=check.CheckedAt;
                    else HideOutline(check.Reason??"target-check-rejected");
                    Event("target-check",check);
                }
                reply=worker.StandardOutput.ReadLineAsync();
                return;
            }
            received=true;
            var s=Program.Json.Deserialize<Sample>(line);
            string decision=trial.Decide(s);
            bool focused=Native.Current(root,pid);
            if (s.Begin<issued || s.End<s.Begin || Program.Ms(now-s.End)>200 ||
                s.ProcessId!=pid || s.Dpi!=dpi || s.Window==null || Program.Rect(s.Window)!=window ||
                !focused || Native.WindowBounds(root)!=window || Native.GetDpiForWindow(root)!=dpi) decision="pause";
            bool endpoint=decision=="verified-end" || decision=="observed-target-outcome";
            if (confirmingEnd && !endpoint) decision="pause";
            if (endpoint && !confirmingEnd) {
                HideOutline("checking-end");
                Event("sample",new {observation=s,decision="confirm-end",focus="bound-window"});
                confirmingEnd=true;
                Request(); return;
            }
            if (decision=="pause" || endpoint || decision=="preflight-match") {
                HideOutline(decision);
                Event("sample",new {observation=s,decision=decision,focus=focused?"bound-window":"lost"});
                End(decision=="pause" ? (s.Reason??"unexpected-or-stale") : decision); return;
            }
            Rectangle r=Program.Rect(s.Bounds);
            if (!Native.Current(root,pid) || Native.WindowBounds(root)!=window || Native.GetDpiForWindow(root)!=dpi) { End("unsafe-geometry"); return; }
            if (!ClearForPaint(r,"unsafe-geometry")) return;
            if (painted!=r || identity!=s.Id) {
                HideOutline("new-target");
                // Check expiry immediately before publishing, including pre-paint work.
                if (Program.Ms(Stopwatch.GetTimestamp()-s.End)>200) { End("stale-before-paint"); return; }
                outline.PaintAt(r);
                if (Native.GetForegroundWindow()!=root) { End("focus-changed-at-paint"); return; }
                painted=r; identity=s.Id;
                Event("paint-call-returned",new {interior=s.Bounds,focus="bound-window",target=s.Target});
            }
            lease=s.End;
            status.Text="Observing. "+Instruction(s.Target)+" F9 stops.";
            Event("sample",new {observation=s,decision=decision,focus=focused?"bound-window":"lost"});
            trial.Offered();
            Request();
        }
        static string Instruction(string target) {
            switch(target) {
                case "practice": return "Open the GuideMe practice folder.";
                case "Back": return "Go back to Documents.";
                default: return "Open "+target+".";
            }
        }
        protected override void Dispose(bool disposing) {
            if (disposing) {
                if (!ended) End("disposed");
                timer.Dispose(); outline.Dispose(); log.Dispose();
            }
            base.Dispose(disposing);
        }
    }
}
