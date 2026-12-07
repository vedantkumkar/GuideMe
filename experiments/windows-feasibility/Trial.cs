using System;
using System.Collections.Generic;

namespace GuideMeSmoke {
    // Routes are frozen in order. Each state must be observed, and each offered
    // action acknowledged by the controller before the next state is eligible.
    internal sealed class Trial {
        internal readonly string Id;
        internal readonly bool Explorer, Workflow, Preflight;
        static readonly Dictionary<string,string> Targets=new Dictionary<string,string> {
            {"this-pc","Documents"},{"documents","practice"},{"sibling","Back"},
            {"home","Accessibility"},{"system","Accessibility"},{"accessibility","Text size"}
        };
        static readonly Dictionary<string,string> Outcomes=new Dictionary<string,string> {
            {"this-pc","documents"},{"documents","practice-end"},{"home","accessibility"},{"accessibility","text-size-end"}
        };
        readonly string[] route;
        int index;
        bool offered;
        internal Trial(string id) {
            Id=id;
            var routes=new Dictionary<string,string[]> {
                {"P01",new[]{"this-pc"}},{"P02",new[]{"this-pc"}},
                {"P03",new[]{"documents"}},{"P04",new[]{"documents"}},
                {"P05",new[]{"home"}},{"P06",new[]{"home"}},
                {"P07",new[]{"accessibility"}},{"P08",new[]{"accessibility"}},
                {"W01",new[]{"this-pc","documents","practice-end"}},
                {"W02",new[]{"this-pc","documents","sibling","documents","practice-end"}},
                {"W03",new[]{"home","accessibility","text-size-end"}},
                {"W04",new[]{"home","system","accessibility","text-size-end"}}
            };
            var key=id.StartsWith("check-",StringComparison.Ordinal) ? id.Substring(6) : id;
            Preflight=key!=id;
            // Negative probes start from the same frozen locators as positive runs.
            if (key.StartsWith("N",StringComparison.Ordinal)) {
                int n;
                if (!int.TryParse(key.Substring(1),out n) || n<1 || n>14 || key!="N"+n.ToString("00"))
                    throw new ArgumentException("Unknown negative probe.");
                key=n==6 || n==7 ? "W03" : "P01";
            }
            if (!routes.TryGetValue(key,out route)) throw new ArgumentException("Unknown trial ID.");
            Explorer=route[0]=="this-pc" || route[0]=="documents";
            Workflow=key.StartsWith("W");
        }
        internal string Decide(Sample s) {
            if (!s.Valid) return "pause";
            string expected;
            if (Targets.TryGetValue(s.State,out expected)) {
                if (s.Target!=expected || s.Candidates!=1 || s.Bounds==null || s.Bounds.Length!=4 ||
                    s.Bounds[2]<=s.Bounds[0] || s.Bounds[3]<=s.Bounds[1] || String.IsNullOrEmpty(s.Id)) return "pause";
            } else if ((s.State!="practice-end" && s.State!="text-size-end") || s.Target!=null) return "pause";
            if (s.State!=route[index]) {
                if (!Workflow && offered && !Id.StartsWith("N",StringComparison.Ordinal)) {
                    if (s.State==Outcomes[route[0]]) return "observed-target-outcome";
                }
                if (!Workflow || !offered || index+1>=route.Length || s.State!=route[index+1]) return "pause";
                index++; offered=false;
            }
            if (Workflow && index==route.Length-1) return "verified-end";
            return Preflight ? "preflight-match" : "offer";
        }
        internal void Offered() { offered=true; }
    }
}
