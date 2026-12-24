import sys,json,hashlib
S=sys.argv[1]; T=S+"/tree/compiler/m2/development/"; sys.path.insert(0,S+"/mk"); import build; from writer import write,CHOICES
d=build.start("Three","and",1,1); d["batch"]="E4"; d["pool"]={"x":3}; d["program"]["definitions"]["d"]["sites"]={**{"c%d"%i:["case_of","c%d"%(i+1),"truth",[],"e%d"%i] for i in (1,2)},"c3":["case_of","s","truth",[],"e3"],"s":["local","d.p"],**{"e%d"%i:["literal","x"] for i in (1,2,3)}}; d["program"]["definitions"]["d"]["root"]="c1"; d["selection"]=["d","entry",1]
c,t,_=write(json.dumps(d),"ordinary",CHOICES); R=[json.loads(x) for x in t.splitlines()]; ctx=next(r["start_context"] for r in R if "start_context" in r)
for r in R:
    if r.get("start_context")==ctx: r["start_context"]=None
row=dict(name="three open analyses",ends="result",observer="ordinary",sha256=hashlib.sha256(t.encode()).hexdigest(),start=d,context=ctx,records=R); l=json.dumps(row,ensure_ascii=False,separators=(",",":"))
p=T+"stream_compare_test.json"; s=open(p,encoding="utf-8").read(); assert "three open" not in s; i=s.rstrip().rindex("]"); s=s[:i].rstrip()+",\n"+l+"\n]\n"; json.loads(s); open(p,"w",encoding="utf-8",newline="\n").write(s)
p=T+"stream_compare_test.py"; s=open(p,encoding="utf-8").read(); a="    def test_a_stack_stop_needs_the_open_calls_of_the_image(self):\n"; assert s.count(a)==1
s=s.replace(a,'''    def test_what_follows_a_guard_inside_three_open_analyses(self):
        """After the stop record come three cuts and then the projection. One with a stop leaves the run incomplete, one with a result is a mismatch."""
        case = KEPT["three open analyses"]
        at = next(i for i, r in enumerate(case.records) if r.get("occurrence") == "s" and r["kind"] == "private-event")
        before = next(x for x, r in zip(reversed(case.lines[:at]), reversed(case.records[:at])) if r["kind"] == "private-event")
        stop = a1_compare.stop_record(case.records[at], json.loads(before)["latest_debit"], "memory guard")
        enters = [r for r in case.records[:at] if r.get("transition") == "analysis-enter"]
        self.assertEqual(len(enters), 3)
        cuts = [a1_emit.encode(a1_compare.subject_cut(r, json.loads(stop))) for r in reversed(enters)]
        last = case.records[-1]
        stopped = dict(last, projection=dict({k: v for k, v in last["projection"].items() if k != "result"}, stop=dict(cause="memory guard")), private_projection_accesses=[])
        whole = b"".join(case.lines)
        for end, due in ((stopped, "incomplete"), (last, "established mismatch")):
            image = b"".join([*case.lines[:at], stop, *cuts, a1_emit.encode(end)])
            self.assertEqual(verdict(case, whole, image, (0, 0))["conclusion"], due)

'''+a); open(p,"w",encoding="utf-8",newline="\n").write(s)
