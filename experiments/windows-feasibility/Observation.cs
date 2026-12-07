using System;
using System.Diagnostics;
using System.Drawing;
using System.IO;
using System.Linq;
using System.Windows.Automation;
using A = System.Windows.Automation.AutomationElement;
using C = System.Windows.Automation.ControlType;

namespace GuideMeSmoke {
    internal sealed class ObservationDiagnostic {
        public string Phase, Operation, Category, ExceptionType, HResult;
        public bool RootAcquired;
        public int? BreadcrumbBars, Crumbs, NavigationTrees, DesktopNodes, DocumentsItems, ItemViews;
        public string LocationSource, GeometryCheck, OverlapClass;
        public int[] ProposedBounds;
        public int? RootWindowHandle, RootProcessId, SurveyMatches, SurveyEntries, LastQueryMatches;
    }

    internal sealed class TargetCheck {
        public string Id, Reason, GeometryCheck, OverlapClass;
        public int[] Bounds;
        public long CheckedAt;
    }

    internal sealed class Sample {
        public string State = "unknown", Target, Role, Id, Reason, RootClass;
        public int Candidates, ProcessId;
        public object[] Survey;
        public ObservationDiagnostic Diagnostic;
        public int[] Bounds, Window;
        public uint Dpi;
        public long Begin, End;
        public bool Valid { get { return Reason == null && State != "unknown"; } }
    }

    internal sealed class Observation {
        readonly IntPtr hwnd,subject;
        readonly int pid,subjectPid;
        readonly bool explorer;
        readonly string seed;
        A root, checkedElement;
        Sample checkedTarget;
        string checkedName;
        Action<TargetCheck> progress;
        long lastTargetCheck;
        ObservationDiagnostic diagnostic;
        internal Observation(IntPtr h,int p,IntPtr child,int childPid,bool e,string s) {
            hwnd=h; pid=p; subject=child; subjectPid=childPid; explorer=e; seed=s;
        }
        void Guard() {
            if (!Native.Current(hwnd,pid) || subject==IntPtr.Zero || Native.Pid(subject)!=subjectPid || Native.GetAncestor(subject,2)!=hwnd) throw new ScopeChangedException();
        }
        sealed class ScopeChangedException : Exception {}

        static Condition Eq(AutomationProperty p, object v) { return new PropertyCondition(p,v); }
        static Condition Names(params string[] names) {
            var c = names.Select(n => Eq(A.NameProperty,n)).ToArray();
            return c.Length == 1 ? c[0] : new OrCondition(c);
        }
        static Condition Types(params C[] types) {
            var c = types.Select(t => Eq(A.ControlTypeProperty,t)).ToArray();
            return c.Length == 1 ? c[0] : new OrCondition(c);
        }
        A[] Find(A parent, Condition condition) {
            CheckDuringDiscovery();
            Guard();
            var matches=parent.FindAll(TreeScope.Descendants,condition);
            diagnostic.LastQueryMatches=matches.Count;
            return matches.Cast<A>().ToArray();
        }
        A[] Named(A parent, string name, params C[] types) {
            return Find(parent,new AndCondition(Names(name),Types(types)));
        }
        static bool Shown(A e) { return !e.Current.IsOffscreen && !e.Current.BoundingRectangle.IsEmpty; }
        bool FileMarker(A list,string stem) {
            return Find(list,new AndCondition(Names(stem,stem+".txt"),Types(C.ListItem,C.DataItem))).Count(Shown)==1;
        }
        bool Marker(A parent,string name,params C[] types) {
            return Named(parent,name,types).Count(Shown) == 1;
        }
        bool Selected(string name) {
            var items = Named(root,name,C.ListItem,C.TreeItem,C.TabItem);
            object pattern;
            return items.Length == 1 && Shown(items[0]) && items[0].TryGetCurrentPattern(SelectionItemPattern.Pattern,out pattern)
                && ((SelectionItemPattern)pattern).Current.IsSelected;
        }
        static int[] Edges(Rectangle r) { return new [] {r.Left,r.Top,r.Right,r.Bottom}; }
        internal static string BreadcrumbState(string[] path,string practice,string sibling) {
            if (path.SequenceEqual(new[]{"This PC"})) return "this-pc";
            if (path.SequenceEqual(new[]{"Documents"})) return "documents";
            if (path.SequenceEqual(new[]{"Documents",practice})) return "practice-end";
            if (path.SequenceEqual(new[]{"Documents",sibling})) return "sibling";
            return "unknown";
        }

        string Location(string practice,string sibling) {
            var bars=Find(root,Eq(A.AutomationIdProperty,"PART_BreadcrumbBar")).Where(Shown).ToArray();
            diagnostic.BreadcrumbBars=bars.Length;
            if (bars.Length>1) return "unknown";
            if (bars.Length==1) {
                diagnostic.LocationSource="breadcrumb";
                var crumbs=Find(bars[0],Types(C.SplitButton)).Where(Shown).ToArray();
                diagnostic.Crumbs=crumbs.Length;
                if (crumbs.Length<1 || crumbs.Length>2) return "unknown";
                return BreadcrumbState(crumbs.Select(e=>e.Current.Name).ToArray(),practice,sibling);
            }
            diagnostic.LocationSource="toolbar";
            var docs=Environment.GetFolderPath(Environment.SpecialFolder.MyDocuments);
            string[] docAddresses={"Address: Documents","Address: "+docs,"Address: This PC > Documents"};
            Func<string,string[]> addresses=name=>new[]{"Address: "+Path.Combine(docs,name),
                "Address: Documents > "+name,"Address: This PC > Documents > "+name};
            var allowed=new[]{"Address: This PC"}.Concat(docAddresses).Concat(addresses(practice)).Concat(addresses(sibling));
            var barsByName=Find(root,new AndCondition(Types(C.ToolBar),Names(allowed.ToArray()))).Where(Shown).ToArray();
            if (barsByName.Length!=1) return "unknown";
            string address=barsByName[0].Current.Name;
            if (address=="Address: This PC") return "this-pc";
            if (docAddresses.Contains(address)) return "documents";
            if (addresses(practice).Contains(address)) return "practice-end";
            if (addresses(sibling).Contains(address)) return "sibling";
            return "unknown";
        }

        static bool IsImmediateChild(TreeWalker walker,A element,A expected) {
            var parent=walker.GetParent(element);
            return SameElement(parent,expected);
        }

        static bool SameElement(A left,A right) {
            return left!=null && right!=null && Automation.Compare(left,right);
        }

        A[] LocalDocuments() {
            var trees=Find(root,new AndCondition(Types(C.Tree),new OrCondition(
                Eq(A.AutomationIdProperty,"100"),
                new PropertyCondition(A.NameProperty,"Navigation Pane",PropertyConditionFlags.IgnoreCase))))
                .Where(Shown).ToArray();
            diagnostic.NavigationTrees=trees.Length;
            if (trees.Length!=1) return new A[0];
            var all=Named(trees[0],"Documents",C.TreeItem);
            diagnostic.DocumentsItems=all.Length;
            // The local pinned item is a direct child of the tree's Desktop root.
            // Cloud Documents is nested beneath a different provider node.
            var walker=TreeWalker.ControlViewWalker;
            var desktops=Named(trees[0],"Desktop",C.TreeItem)
                .Where(e=>IsImmediateChild(walker,e,trees[0])).ToArray();
            diagnostic.DesktopNodes=desktops.Length;
            if (desktops.Length!=1) return new A[0];
            return all.Where(e=>IsImmediateChild(walker,e,desktops[0])).ToArray();
        }

        A[] Explorer(Sample s) {
            string practice="GuideMe-Practice-"+seed, sibling="GuideMe-Sibling-"+seed;
            string location=Location(practice,sibling);
            if (location=="unknown") return new A[0];
            if (location=="this-pc") {
                s.State=location; s.Target="Documents";
                return LocalDocuments();
            }
            var views=Find(root,new OrCondition(Eq(A.AutomationIdProperty,"ItemsView"),
                new AndCondition(Types(C.List),Names("Items View")))).Where(Shown).ToArray();
            diagnostic.ItemViews=views.Length;
            if (views.Length!=1) return new A[0];
            var list=views[0];
            if (location=="documents" && Marker(list,sibling,C.ListItem,C.DataItem)) {
                s.State="documents"; s.Target="practice";
                return Named(list,practice,C.ListItem,C.DataItem);
            }
            if (location=="practice-end" && FileMarker(list,"GuideMe-Finish-"+seed)) {
                s.State="practice-end"; return new A[0];
            }
            if (location=="sibling" && FileMarker(list,"GuideMe-Sibling-Marker-"+seed)) {
                s.State="sibling"; s.Target="Back";
                return Find(root,new AndCondition(Types(C.Button),Names("Back","Back to Documents"),
                    new OrCondition(Eq(A.AutomationIdProperty,"Back"),Eq(A.AutomationIdProperty,"backButton"))));
            }
            return new A[0];
        }
        A CompactHeadingGroup(string name) {
            // Compact Settings exposes page breadcrumbs as buttons containing their own labels.
            var buttons=Named(root,name,C.Button).Where(Shown).ToArray();
            if (buttons.Length!=1) return null;
            var group=TreeWalker.ControlViewWalker.GetParent(buttons[0]);
            return group!=null && group.Current.ControlType==C.Group && Marker(buttons[0],name,C.Text)
                ? group : null;
        }

        A[] Settings(Sample s) {
            bool selectedAccessibility=Selected("Accessibility");
            var compactAccessibility=selectedAccessibility ? null : CompactHeadingGroup("Accessibility");
            if (selectedAccessibility || compactAccessibility!=null) {
                bool textSizeHeading=selectedAccessibility
                    ? Marker(root,"Text size",C.Text)
                    : SameElement(compactAccessibility,CompactHeadingGroup("Text size"));
                if (textSizeHeading && Marker(root,"Text size",C.Slider)) {
                    s.State="text-size-end"; return new A[0];
                }
                if (selectedAccessibility && Marker(root,"Visual effects",C.Button,C.ListItem,C.Hyperlink)) {
                    s.State="accessibility"; s.Target="Text size";
                    return Named(root,"Text size",C.Button,C.ListItem,C.Hyperlink);
                }
                if (compactAccessibility!=null) {
                    var visualEffects=Named(root,"Visual effects",C.ListItem).Where(Shown).ToArray();
                    if (visualEffects.Length==1) {
                        var walker=TreeWalker.ControlViewWalker;
                        var container=walker.GetParent(visualEffects[0]);
                        if (container!=null && container.Current.ControlType==C.Group) {
                            s.State="accessibility"; s.Target="Text size";
                            return Named(container,"Text size",C.ListItem)
                                .Where(item=>IsImmediateChild(walker,item,container)).ToArray();
                        }
                    }
                }
            }
            if (Selected("Home")) s.State="home";
            else if (Selected("System") && Marker(root,"Display",C.Button,C.ListItem,C.Hyperlink)) s.State="system";
            else return new A[0];
            s.Target="Accessibility";
            // Settings navigation items must share the selected item's immediate container.
            var selected = Named(root,s.State=="home" ? "Home" : "System",C.ListItem,C.TreeItem,C.TabItem).Single();
            var navigation = TreeWalker.ControlViewWalker.GetParent(selected);
            Guard();
            return navigation.FindAll(TreeScope.Children,new AndCondition(Names("Accessibility"),Types(C.ListItem,C.TreeItem,C.TabItem))).Cast<A>().ToArray();
        }
        internal static A AcquireRoot(IntPtr hwnd, int pid, ObservationDiagnostic detail) {
            detail.Operation="from-hwnd";
            var element=A.FromHandle(hwnd);
            detail.RootAcquired=element!=null;
            if (element==null) {
                detail.Category="null-root";
                return null;
            }
            detail.Operation="root-native-window-handle";
            detail.RootWindowHandle=element.Current.NativeWindowHandle;
            detail.Operation="root-process-id";
            detail.RootProcessId=element.Current.ProcessId;
            detail.Operation="compare-root-identity";
            if (new IntPtr(detail.RootWindowHandle.Value)!=hwnd || detail.RootProcessId!=pid) {
                detail.Category="root-identity-mismatch";
                return null;
            }
            return element;
        }

        // Parent roles are optional survey metadata. Semantic locators check ancestry separately.
        internal static string SurveyParentRole(Func<A> getParent, Func<A,object> getControlType) {
            try {
                var parent=getParent();
                if (parent==null) return null;
                var controlType=getControlType(parent) as C;
                return controlType==null ? null : controlType.ProgrammaticName;
            } catch (ElementNotAvailableException) {
                return null;
            }
        }

        internal static object[] Survey(A root,string[] labels,ObservationDiagnostic detail,Action guard) {
            detail.Operation="survey-find-descendants";
            guard();
            var matches=root.FindAll(TreeScope.Descendants,Names(labels));
            detail.SurveyMatches=matches.Count;
            detail.SurveyEntries=0;
            var entries=new System.Collections.Generic.List<object>();
            for (int i=0; i<Math.Min(matches.Count,32); i++) {
                detail.Operation="survey-scope";
                guard();
                var element=matches[i];
                detail.Operation="survey-label";
                var name=element.Current.Name;
                var label=labels.Contains(name) ? (name.StartsWith("GuideMe-Practice-",StringComparison.Ordinal) ? "practice" : name) : "changed";
                detail.Operation="survey-role";
                var role=element.Current.ControlType.ProgrammaticName;
                detail.Operation="survey-parent-role";
                var parentRole=SurveyParentRole(
                    ()=>TreeWalker.ControlViewWalker.GetParent(element),
                    parent=>parent.GetCurrentPropertyValue(A.ControlTypeProperty,true));
                detail.Operation="survey-enabled";
                var enabled=element.Current.IsEnabled;
                detail.Operation="survey-visibility";
                entries.Add(new {label=label,role=role,parent_role=parentRole,enabled=enabled,visible=Shown(element)});
                detail.SurveyEntries=entries.Count;
            }
            return entries.ToArray();
        }

        void Unavailable(Sample sample, Exception error) {
            sample.Reason="observation-unavailable";
            diagnostic.Category=error is ScopeChangedException ? "scope-changed" : "exception";
            diagnostic.ExceptionType=error.GetType().Name;
            diagnostic.HResult=error.HResult.ToString("X8");
        }
        void CheckDuringDiscovery() {
            if (progress==null || checkedElement==null ||
                Program.Ms(Stopwatch.GetTimestamp()-lastTargetCheck)<65) return;
            var check=new Sample();
            var geometry=new ObservationDiagnostic();
            long started=Stopwatch.GetTimestamp();
            string reason;
            try {
                Validate(checkedElement,check,geometry);
                reason=check.Reason;
                if (reason==null && (check.Id!=checkedTarget.Id || check.Role!=checkedTarget.Role ||
                    checkedElement.Current.Name!=checkedName || !check.Bounds.SequenceEqual(checkedTarget.Bounds)))
                    reason="target-changed";
                if (reason==null && !TargetOwnsPoint(checkedElement)) reason="target-hit-changed";
            } catch (ElementNotAvailableException) {
                reason="target-unavailable";
            }
            Guard();
            lastTargetCheck=Stopwatch.GetTimestamp();
            // Timestamp the start of the proof so a slow or blocked provider call cannot renew it.
            progress(new TargetCheck { Id=checkedTarget.Id, Bounds=check.Bounds, Reason=reason, CheckedAt=started,
                GeometryCheck=geometry.GeometryCheck, OverlapClass=geometry.OverlapClass });
            if (reason!=null) checkedElement=null;
        }

        bool TargetOwnsPoint(A expected) {
            var hit=A.FromPoint(clickablePoint);
            var walker=TreeWalker.RawViewWalker;
            for (int depth=0; hit!=null && depth<12 && hit.Current.ProcessId==subjectPid; depth++) {
                if (SameElement(hit,expected)) return true;
                if (SameElement(hit,root)) break;
                hit=walker.GetParent(hit);
            }
            return false;
        }

        System.Windows.Point clickablePoint;
        internal Sample Read(bool survey,Action<TargetCheck> report=null) {
            progress=survey ? null : report;
            lastTargetCheck=0;
            var s = new Sample { Begin=Stopwatch.GetTimestamp(), ProcessId=pid };
            diagnostic=new ObservationDiagnostic {Phase="binding",Operation="foreground-scope"};
            s.Diagnostic=diagnostic;
            try {
                Guard();
                diagnostic.Operation="native-app-identity";
                if (Native.ObservationWindow(hwnd,explorer)!=subject) {
                    diagnostic.Category="native-app-rejected";
                    s.Reason="observation-unavailable";
                    return s;
                }
                diagnostic.Operation="native-window-geometry";
                s.RootClass=Native.Class(hwnd);
                var window = Native.WindowBounds(hwnd);
                s.Window=Edges(window); s.Dpi=Native.GetDpiForWindow(hwnd);
                diagnostic.Phase="root";
                root=AcquireRoot(subject,subjectPid,diagnostic);
                if (root==null) {
                    s.Reason="observation-unavailable";
                    return s;
                }
                if (survey) {
                    diagnostic.Phase="survey";
                    var labels=explorer ? new [] {"Documents","GuideMe-Practice-"+seed,"Back","Back to Documents"} :
                        new [] {"Home","Accessibility","System","Display","Visual effects","Text size"};
                    s.Survey=Survey(root,labels,diagnostic,Guard);
                }
                diagnostic.Phase="discovery";
                diagnostic.Operation=explorer?"explorer-state-and-target":"settings-state-and-target";
                var items = explorer ? Explorer(s) : Settings(s);
                s.Candidates=items.Length;
                if (s.Target!=null) {
                    if (items.Length!=1) s.Reason=items.Length==0 ? "missing" : "ambiguous";
                    else {
                        diagnostic.Phase="validation";
                        diagnostic.Operation="target-properties-and-geometry";
                        Validate(items[0],s);
                    }
                } else if (s.State=="unknown") s.Reason="unknown-state";
                diagnostic.Operation="check-window-stability";
                Guard();
                if (Native.WindowBounds(hwnd)!=window || Native.GetDpiForWindow(hwnd)!=s.Dpi) s.Reason="window-changed";
                if (s.Valid && s.Target!=null) Confirm(s);
                if (s.Reason==null) {
                    diagnostic.Phase="complete";
                    diagnostic.Operation=null;
                } else {
                    diagnostic.Category=s.Reason;
                }
            } catch (Exception error) {
                Unavailable(s,error);
            } finally {
                progress=null;
                if (!s.Valid || s.Target==null) checkedElement=null;
                s.End=Stopwatch.GetTimestamp();
            }
            return s;
        }

        void Confirm(Sample s) {
            diagnostic.Phase="freshness";
            diagnostic.Operation="rediscover-target";

            // A provider can change the page while a target is being resolved.
            var confirm=new Sample();
            var fresh=explorer ? Explorer(confirm) : Settings(confirm);
            diagnostic.Operation="compare-fresh-target";
            if (confirm.State!=s.State || confirm.Target!=s.Target || fresh.Length!=1 ||
                !String.Equals(String.Join(".",fresh[0].GetRuntimeId()),s.Id)) s.Reason="stale";
            else {
                diagnostic.Operation="revalidate-target-geometry";
                Validate(fresh[0],confirm);
                if (confirm.Reason!=null || !confirm.Bounds.SequenceEqual(s.Bounds)) s.Reason="stale";
                else {
                    checkedElement=fresh[0];
                    checkedTarget=s;
                    checkedName=checkedElement.Current.Name;
                }
            }
            diagnostic.Operation="check-foreground-after-refresh";
            Guard();
        }
        void Validate(A e, Sample s, ObservationDiagnostic detail=null) {
            detail=detail??diagnostic;
            Guard();
            if (!e.Current.IsEnabled || !Shown(e) || e.Current.ProcessId!=subjectPid) { s.Reason="disabled-hidden-or-foreign"; return; }
            var raw=e.Current.BoundingRectangle;
            var r=Rectangle.FromLTRB((int)Math.Ceiling(raw.Left),(int)Math.Ceiling(raw.Top),
                (int)Math.Floor(raw.Right),(int)Math.Floor(raw.Bottom));
            // The worker must ignore only this session's own transparent outline.
            System.Windows.Point clickable;
            detail.ProposedBounds=Edges(r);
            if (!Native.Clear(hwnd,Program.OverlayHandle,r,detail)) {
                s.Reason="occluded-or-unconfirmed-hit"; return;
            }
            detail.GeometryCheck="provider-clickable-point";
            if (!e.TryGetClickablePoint(out clickable)) {
                s.Reason="occluded-or-unconfirmed-hit"; return;
            }
            var point=new Point((int)Math.Floor(clickable.X),(int)Math.Floor(clickable.Y));
            Guard();
            detail.GeometryCheck="clickable-point-owner";
            if (!r.Contains(point) || Native.GetAncestor(Native.WindowFromPoint(point),2)!=hwnd) {
                s.Reason="occluded-or-unconfirmed-hit"; return;
            }
            if (e.Current.BoundingRectangle!=raw || !e.Current.IsEnabled || !Shown(e)) { s.Reason="stale"; return; }
            clickablePoint=clickable;
            s.Role=e.Current.ControlType.ProgrammaticName;
            s.Id=String.Join(".",e.GetRuntimeId());
            detail.GeometryCheck="validated";
            s.Bounds=Edges(r);
        }
    }
}
