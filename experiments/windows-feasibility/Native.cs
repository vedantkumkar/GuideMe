using System;
using System.Diagnostics;
using System.Drawing;
using System.IO;
using System.Runtime.InteropServices;
using System.Text;
using System.Windows.Forms;

namespace GuideMeSmoke {
    internal static class Native {
        [StructLayout(LayoutKind.Sequential)]
        internal struct Rect {
            public int L, T, R, B;
            public Rectangle Bounds { get { return Rectangle.FromLTRB(L,T,R,B); } }
        }
        [DllImport("user32.dll")] internal static extern bool SetProcessDpiAwarenessContext(IntPtr context);
        [DllImport("user32.dll")] internal static extern IntPtr GetThreadDpiAwarenessContext();
        [DllImport("user32.dll")] internal static extern bool AreDpiAwarenessContextsEqual(IntPtr a, IntPtr b);
        [DllImport("user32.dll")] internal static extern IntPtr GetForegroundWindow();
        [DllImport("user32.dll")] internal static extern bool GetWindowRect(IntPtr h, out Rect r);
        [DllImport("user32.dll")] internal static extern uint GetDpiForWindow(IntPtr h);
        [DllImport("user32.dll")] internal static extern bool IsIconic(IntPtr h);
        [DllImport("user32.dll")] internal static extern bool IsWindowVisible(IntPtr h);
        [DllImport("user32.dll")] internal static extern uint GetWindowThreadProcessId(IntPtr h, out int pid);
        [DllImport("user32.dll", CharSet=CharSet.Unicode)] static extern int GetClassName(IntPtr h, StringBuilder s, int n);
        [DllImport("user32.dll")] internal static extern IntPtr GetAncestor(IntPtr h, uint flags);
        [DllImport("user32.dll")] internal static extern IntPtr WindowFromPoint(Point p);
        [DllImport("user32.dll")] static extern IntPtr GetWindow(IntPtr h, uint cmd);
        [DllImport("user32.dll")] internal static extern bool RegisterHotKey(IntPtr h, int id, uint mods, uint key);
        [DllImport("user32.dll")] internal static extern bool UnregisterHotKey(IntPtr h, int id);
        [DllImport("user32.dll")] internal static extern bool SetWindowPos(IntPtr h, IntPtr after, int x, int y, int w, int height, uint flags);
        [DllImport("user32.dll")] internal static extern bool ShowWindow(IntPtr h, int cmd);
        [DllImport("user32.dll")] internal static extern IntPtr MonitorFromPoint(Point p, uint flags);
        [DllImport("shcore.dll")] internal static extern int GetDpiForMonitor(IntPtr m, int type, out uint x, out uint y);
        [DllImport("dwmapi.dll")] static extern int DwmGetWindowAttribute(IntPtr h, int attr, out int value, int size);
        [DllImport("kernel32.dll", CharSet=CharSet.Unicode, SetLastError=true)]
        static extern bool QueryFullProcessImageName(IntPtr h, uint flags, StringBuilder s, ref int length);
        [DllImport("kernel32.dll")] static extern IntPtr OpenProcess(uint access, bool inherit, int pid);
        [DllImport("kernel32.dll")] static extern bool CloseHandle(IntPtr h);
        [DllImport("advapi32.dll")] static extern bool OpenProcessToken(IntPtr h, uint access, out IntPtr token);
        [DllImport("advapi32.dll")] static extern bool GetTokenInformation(IntPtr h, int type, out int value, int size, out int returned);

        internal static string Class(IntPtr h) {
            var s = new StringBuilder(256);
            return GetClassName(h,s,s.Capacity) > 0 ? s.ToString() : "";
        }
        internal static int Pid(IntPtr h) { int pid; GetWindowThreadProcessId(h,out pid); return pid; }
        internal static bool App(IntPtr h, bool explorer) {
            if (h == IntPtr.Zero || h != GetAncestor(h,2)) return false;
            string cls = Class(h);
            if (explorer ? cls != "CabinetWClass" : cls != "ApplicationFrameWindow" && cls != "Windows.UI.Core.CoreWindow")
                return false;
            return ImageMatches(h,explorer ? "explorer.exe" : @"ImmersiveControlPanel\SystemSettings.exe");
        }
        internal static IntPtr ObservationWindow(IntPtr frame,bool explorer) {
            if (App(frame,explorer)) return frame;
            if (explorer || frame==IntPtr.Zero || frame!=GetAncestor(frame,2) || Class(frame)!="ApplicationFrameWindow" ||
                !ImageMatches(frame,@"System32\ApplicationFrameHost.exe")) return IntPtr.Zero;
            IntPtr child=IntPtr.Zero, match=IntPtr.Zero;
            // Accept only one visible Settings core window directly hosted by this frame.
            while ((child=FindWindowEx(frame,child,"Windows.UI.Core.CoreWindow",null))!=IntPtr.Zero) {
                if (!IsWindowVisible(child)) continue;
                if (match!=IntPtr.Zero || !ImageMatches(child,@"ImmersiveControlPanel\SystemSettings.exe")) return IntPtr.Zero;
                match=child;
            }
            return match;
        }
        [DllImport("user32.dll",CharSet=CharSet.Unicode)]
        static extern IntPtr FindWindowEx(IntPtr parent,IntPtr after,string cls,string title);
        static bool ImageMatches(IntPtr h,string relativePath) {
            var proc = OpenProcess(0x1000,false,Pid(h));
            if (proc == IntPtr.Zero) return false;
            try {
                var s = new StringBuilder(1024);
                int n = s.Capacity;
                IntPtr token;
                if (!QueryFullProcessImageName(proc,0,s,ref n) || !OpenProcessToken(proc,8,out token)) return false;
                try {
                    int elevation, size;
                    if (!GetTokenInformation(token,20,out elevation,4,out size) || elevation != 0) return false;
                } finally { CloseHandle(token); }
                var expected = Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.Windows),
                    relativePath);
                return String.Equals(expected,s.ToString(),StringComparison.OrdinalIgnoreCase);
            } finally { CloseHandle(proc); }
        }
        internal static bool Current(IntPtr h, int pid) {
            int cloaked;
            return h != IntPtr.Zero && h == GetForegroundWindow() && Pid(h) == pid &&
                IsWindowVisible(h) && !IsIconic(h) && DwmGetWindowAttribute(h,14,out cloaked,4) == 0 && cloaked == 0;
        }
        internal static Rectangle WindowBounds(IntPtr h) {
            Rect rect;
            return GetWindowRect(h,out rect) ? rect.Bounds : Rectangle.Empty;
        }
        internal static Point[] Samples(Rectangle r) {
            return new [] {new Point(r.Left+1,r.Top+1),new Point(r.Right-2,r.Top+1),
                new Point(r.Left+1,r.Bottom-2),new Point(r.Right-2,r.Bottom-2),
                new Point(r.Left+r.Width/2,r.Top+r.Height/2)};
        }
        static string SafeWindowClass(IntPtr hwnd) {
            var cls=Class(hwnd);
            return System.Text.RegularExpressions.Regex.IsMatch(cls,@"^[A-Za-z0-9_.:-]{1,80}$") ? cls : "other";
        }
        internal static bool Clear(IntPtr root, IntPtr overlay, Rectangle r, ObservationDiagnostic detail=null) {
            if (detail!=null) detail.GeometryCheck="containment";
            if (r.Width < 4 || r.Height < 4) return false;
            Rectangle outer = Rectangle.Inflate(r,2,2);
            if (!WindowBounds(root).Contains(outer) || !Screen.FromRectangle(r).Bounds.Contains(outer)) return false;
            if (detail!=null) detail.GeometryCheck="point-owner";
            foreach (var p in Samples(r)) {
                var owner=GetAncestor(WindowFromPoint(p),2);
                if (owner==root) continue;
                if (detail!=null) {
                    detail.GeometryCheck=owner==IntPtr.Zero ? "hit-null" : owner==overlay ? "hit-outline" :
                        Pid(owner)==Pid(overlay) ? "hit-panel" : Pid(owner)==Pid(root) ? "hit-other-app-window" : "hit-foreign";
                    if (owner!=IntPtr.Zero) detail.OverlapClass=SafeWindowClass(owner);
                }
                return false;
            }
            // Reject even a partial intersection from another visible top-level surface.
            if (detail!=null) detail.GeometryCheck="z-order";
            var other = root;
            for (int i=0; i<1024; i++) {
                other = GetWindow(other,3); // GW_HWNDPREV
                if (other == IntPtr.Zero) return true;
                if (other == overlay || !IsWindowVisible(other) || IsIconic(other)) continue;
                int cloaked;
                if (DwmGetWindowAttribute(other,14,out cloaked,4) != 0) return false;
                if (cloaked != 0) continue;
                if (WindowBounds(other).IntersectsWith(outer)) {
                    if (detail!=null) {
                        detail.GeometryCheck=Pid(other)==Pid(overlay) ? "panel-overlap" : "window-overlap";
                        detail.OverlapClass=SafeWindowClass(other);
                    }
                    return false;
                }
            }
            return false;
        }
    }

    // The region contains only the four outside edges. The interior is a real hole.
    internal sealed class Outline : Form {
        internal Outline() {
            FormBorderStyle = FormBorderStyle.None;
            ShowInTaskbar = false;
            BackColor = Color.DeepPink;
            AutoScaleMode = AutoScaleMode.None;
            Opacity = 0.99;
        }
        protected override bool ShowWithoutActivation { get { return true; } }
        protected override CreateParams CreateParams {
            get {
                var p = base.CreateParams;
                p.ExStyle |= 0x080800A0; // NOACTIVATE | LAYERED | TOOLWINDOW | TRANSPARENT
                return p;
            }
        }
        protected override void WndProc(ref Message m) {
            if (m.Msg == 0x84) { m.Result = (IntPtr)(-1); return; } // HTTRANSPARENT
            if (m.Msg == 0x21) { m.Result = (IntPtr)3; return; } // MA_NOACTIVATE
            base.WndProc(ref m);
        }
        internal void PaintAt(Rectangle r) {
            Rectangle outer = Rectangle.Inflate(r,2,2);
            var region = new Region(new Rectangle(Point.Empty,outer.Size));
            region.Exclude(new Rectangle(2,2,r.Width,r.Height));
            Region = region;
            if (!Native.SetWindowPos(Handle,(IntPtr)(-1),outer.X,outer.Y,outer.Width,outer.Height,0x0050))
                throw new InvalidOperationException("paint-call-failed");
            Invalidate();
            Update();
        }
        internal void Clear() { if (IsHandleCreated) Native.ShowWindow(Handle,0); }
    }
}
