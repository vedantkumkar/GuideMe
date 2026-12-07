using System;
using System.Diagnostics;
using System.Drawing;
using System.Globalization;
using System.IO;
using System.Linq;
using System.Reflection;
using System.Security.Principal;
using System.Threading;
using System.Web.Script.Serialization;
using System.Windows.Forms;

namespace GuideMeSmoke {
    internal static class Program {
        internal static readonly string Dir=AppDomain.CurrentDomain.BaseDirectory;
        internal static readonly JavaScriptSerializer Json=new JavaScriptSerializer();
        internal static IntPtr OverlayHandle;
        internal static string Seed() {
            string name=File.ReadAllText(Path.Combine(Dir,"fixture-id.txt")).Trim();
            Guid guid;
            if (!Guid.TryParseExact(name,"N",out guid)) throw new InvalidDataException();
            return name;
        }
        internal static double Ms(long ticks) { return ticks*1000.0/Stopwatch.Frequency; }
        internal static Rectangle Rect(int[] e) { return Rectangle.FromLTRB(e[0],e[1],e[2],e[3]); }
        internal static Process Start(string args) {
            var p=new ProcessStartInfo(Assembly.GetExecutingAssembly().Location,args) {
                UseShellExecute=false, CreateNoWindow=true,RedirectStandardInput=true,RedirectStandardOutput=true
            };
            return Process.Start(p);
        }
        internal static object Inventory() {
            var screens=Screen.AllScreens.Select(s=>{
                var r=s.Bounds;
                uint x,y;
                if (Native.GetDpiForMonitor(Native.MonitorFromPoint(r.Location,2),0,out x,out y)!=0)
                    throw new InvalidOperationException();
                return new {primary=s.Primary,origin=new[]{r.X,r.Y},pixels=new[]{r.Width,r.Height},dpi=new[]{x,y},scale_percent=x*100.0/96};
            }).ToArray();
            return new {monitors=screens,pmv2=true,
                interactive=Environment.UserInteractive,session=Process.GetCurrentProcess().SessionId,
                ui_language=CultureInfo.CurrentUICulture.Name,qpc_frequency=Stopwatch.Frequency,
                monitor_api="Screen.AllScreens in per-monitor-aware v2 process"};
        }
        static void Worker(string[] a) {
            var h=new IntPtr(long.Parse(a[1])); int pid=int.Parse(a[2]);
            bool explorer=a[3].StartsWith("explorer",StringComparison.Ordinal);
            OverlayHandle=new IntPtr(long.Parse(a[4]));
            var subject=a.Length==7 ? new IntPtr(long.Parse(a[5])) : h;
            int subjectPid=a.Length==7 ? int.Parse(a[6]) : pid;
            var observer=new Observation(h,pid,subject,subjectPid,explorer,explorer ? Seed() : "");
            // Exactly one query per request, no subscriptions, proxies stay on this MTA.
            string line;
            while ((line=Console.ReadLine())=="read") {
                var sample=observer.Read(a[3].EndsWith("-check",StringComparison.Ordinal),
                    check=>Console.WriteLine("target-check "+Json.Serialize(check)));
                Console.WriteLine(Json.Serialize(sample));
            }
        }
        [STAThread]
        static int Main(string[] a) {
            try {
                if (!Native.SetProcessDpiAwarenessContext((IntPtr)(-4)) &&
                    !Native.AreDpiAwarenessContextsEqual(Native.GetThreadDpiAwarenessContext(),(IntPtr)(-4)))
                    throw new InvalidOperationException("Physical DPI context unavailable.");
                if (a.Length==1 && a[0]=="inventory") { Console.WriteLine(Json.Serialize(Inventory())); return 0; }
                if (new WindowsPrincipal(WindowsIdentity.GetCurrent()).IsInRole(WindowsBuiltInRole.Administrator))
                    throw new InvalidOperationException("Run S004 as a standard user.");
                if ((a.Length==5 || a.Length==7) && a[0]=="worker") {
                    // No UIA calls on the controller's STA.
                    var t=new Thread(()=>Worker(a)); t.SetApartmentState(ApartmentState.MTA); t.Start(); t.Join(); return 0;
                }
                if (a.Length==1 && a[0]=="test") return Checks.Run();
                if (a.Length==2 && a[0]=="test-provider") return Checks.Provider(new IntPtr(long.Parse(a[1])));
                if (a.Length==2 && a[0]=="run") {
                    var trial=new Trial(a[1]);
                    if (trial.Explorer) Seed();
                    Application.EnableVisualStyles();
                    using (var panel=new Controller(trial)) Application.Run(panel);
                    return 0;
                }
                Console.Error.WriteLine("Use inventory, test, or run <P01..P08 | W01..W04 | check-ID>.");
                return 2;
            } catch (Exception e) {
                Console.Error.WriteLine("S004 stopped ("+e.GetType().Name+"). Check build, fixture and operator guide.");
                return 1;
            }
        }
    }
}
