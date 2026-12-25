"""beside.py make|judge TRIAL FOLDER : programs in which no rule may fit, with every small allowance and with stops, run by patched images on Linux (make),
beside the answers of LoomE4's own runner (FOLDER/answers.txt from `e4run FOLDER/starts.jsonl`) (judge). list.txt is for `textcheck4`."""
import os, sys, json, copy, collections; os.environ["TREE"]="e4"; from pathlib import Path; sys.path[:0]=[sys.argv[2],str(Path(__file__).parent)]; F=Path(sys.argv[3]); F.mkdir(exist_ok=True)
if sys.argv[1]=="make":
    sys.argv.append(sys.argv[2]); import lab, gap, two
    def cut(d,name,k): d=copy.deepcopy(d); r=d["program"]["definitions"][name]; dead=r["rules"].pop(k); return d
    def prune(d,name):
        x=d["program"]["definitions"][name]; live=set(); go=[r["body"] for r in x["rules"]]
        while go:
            s=go.pop(); live.add(s)
            for e in x["sites"][s][1:]: go+=[c for c in (e if type(e) is list else [e]) if type(c) is str and c in x["sites"] and c not in live and x["sites"][s][0] not in ("local","literal")]
        x["sites"]={k:v for k,v in x["sites"].items() if k in live}; return d
    hand=prune(cut(two.jump,"down",3),"down")
    def with_input(d,v):
        d=copy.deepcopy(d); p=d["pool"]; p.pop("input"); p["i0"]=5; x="i0"
        for k in range(v): p["i%d"%(k+1)]=["case","option",2,1,x]; x="i%d"%(k+1)
        p["input"]=p.pop(x); return d
    docs=[("gap%d%s"%(k,i),gap.gap(k,i)) for k,i in [(0,"zero"),(2,"zero"),(0,"nat"),(0,"other"),(2,"other"),(3,"nat"),(1,"unit")]]+[("hand%d"%v,with_input(hand,v)) for v in range(5)]
    docs+=[("set-"+n,json.loads(l)) for n,l in __import__("starts").rows(Path(sys.argv[2]).parent/"e4")]
    starts=[]; runs=[]; text=[]
    for n,d in docs:
        (F/(n+".json")).write_bytes(lab.raw(d)); (F/(n+".c.txt")).write_bytes(lab.a1_emit.emit(lab.raw(d),"production")[0]); text.append("%s %s"%(F/(n+".json"),F/(n+".c.txt")))
        im=lab.image(d,harness=False); z=lab.run(im,lab.grant(d,1000,1000)); ev=[json.loads(x) for x in z.out.splitlines()]; ev=[x for x in ev if x.get("kind")=="private-event"]
        cases=[d]+[lab.grant(d,w,1000) for w in range(0,45)]+[lab.grant(d,1000,c) for c in range(0,8)]
        for x in ev:
            for a in ("before-quote","hold","commit"): cases.append(lab.plan(lab.grant(d,1000,1000),[x["definition"],x["occurrence"],x["visit"]],a))
        for c in cases:
            z=lab.run(im,c); ls=[json.loads(x) for x in z.out.splitlines()]; ev=[x for x in ls if x.get("kind")=="private-event"]
            starts.append(lab.raw(c)); runs.append(json.dumps([n,z.exit,z.err,len(ev),ls[-1]["projection"] if ls else None,ls[-1]["kind"],sum(x.get("selection")=="unmatched" for x in ls),ev[-1].get("settled") if ev else None]))
    (F/"starts.jsonl").write_bytes(b"".join(starts)); (F/"runs.txt").write_text("\n".join(runs)+"\n"); (F/"list.txt").write_text("\n".join(text)+"\n"); print(len(runs),"runs")
else:
    n=collections.Counter(); wrong=[]
    for r,a in zip((F/"runs.txt").read_text().splitlines(),(F/"answers.txt").read_text().splitlines(),strict=True):
        name,exit,err,ev,p,kind,un,left=json.loads(r); a=json.loads(a)["ordinary"]; o=a.get("run") or {}; e=o.get("end") or {}
        n[(name.rstrip("0123456789"),exit,e.get("kind"))]+=1
        if e.get("kind")=="failure": ok=exit==0 and un==1 and p.get("failure")=={"held":[],"payload":{"arguments":[int(x) if type(x) is str and x.isdigit() else x for x in e["arguments"]],"definition":e["definition"]}} and "stop" not in p and "result" not in p
        elif e.get("kind")=="return": ok=exit==0 and un==0 and str(p.get("result"))==str(e["result"])
        elif e.get("kind")=="cut": ok=exit==0 and un==0 and p.get("stop",{}).get("axis")==e["axis"]
        elif e.get("kind")=="interruption": ok=exit==0 and un==0 and p.get("stop",{}).get("cause")==e["cause"]
        else: ok=False
        stop=e.get("kind") in ("cut","interruption") # a refused or stopped event has a line too; one stopped after its commit is in both
        ok=ok and ev==len(o["events"])+(stop and e.get("after")!="commit") and left==(e.get("before") or (o["events"][-1]["after"] if o["events"] else [1000,1000]))
        if not ok and len(wrong)<5: wrong.append((r[:400],json.dumps(e)[:400],len(o.get("events",[]))))
        n["different"]+=not ok
    for k,v in n.items(): print(v,k)
    for w in wrong: print(w)
