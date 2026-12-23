"""Could an existing document see a missed fault after a small change? Each change is made here on a copy and run right and faulty."""
import json,subprocess,sys,shutil
from pathlib import Path
from plant import plant
from evrun import run
S=Path('..').resolve(); F={x["id"]:x for x in map(json.loads,open('faults.jsonl'))}
D=lambda n:json.load(open('E3/tests/documents/%s.json'%n)); E=[]
d=D("wide-numbers"); d["grant"]["W"]=2**128; E.append(("F18","wide-numbers",d,"W 2000 -> 2^128"))
d=D("a-stop-that-is-never-reached-changes-nothing"); d["selection"]=["d","x",2**32+1]; d["context"]["schedule"]["selection"][2]=2**64+1; E.append(("C01","a-stop-that-is-never-reached-changes-nothing",d,"both visits made large"))
d=D("one-site-at-both-places-of-a-prim"); s=d["program"]["definitions"]["d"]["sites"]; s["a"]=["let","q","r"]; s["q"]=["case_of","t","truth",[],"u"]; s["t"]=["local","d.p"]; s["u"]=["literal","n"]; s["r"]=["local","d.p"]; E.append(("C04","one-site-at-both-places-of-a-prim",d,"d.a becomes a let over an analysis"))
d=D("five-grounds-in-declarations"); d["pool"]["zc"]=["case",d["declarations"][-1][0],1,1,list(d["pool"])[0]]; d["program"]["definitions"]["d"]["sites"]; d["builtin_pool"].append("zc"); E.append(("F09","five-grounds-in-declarations",d,"a reserved case, number 1 of 1, of a choice with no single count"))
d=D("operand-in-the-first-rule-of-variables-is-an-analysis"); f=d["program"]["definitions"]["f"]; f["sites"]["o"]=["case_of","r","truth",[],"v"]; f["sites"]["r"]=["local","f.r1.y"]; f["rules"][1]["body"]="o"; E.append(("F05","operand-in-the-first-rule-of-variables-is-an-analysis",d,"the second body becomes an analysis whose else is the old body"))
out=[]
for k,n,d,what in E:
    raw=json.dumps(d,ensure_ascii=False,separators=(",",":")).encode(); f=Path('ext')/(n+'.json'); f.write_bytes(raw+b"\n"); x=F[k]
    if x["side"]=="evaluator":
        a=[[run(str(r),raw,o) for o in("ordinary","linked-exact")] for r in(S/'ref-decided-src/ref',(Path('ev')/k/'ref').resolve())]
        right="exit %d %s"%(a[0][0][0],a[0][0][2].decode().strip()[:60]); seen=any(u[:2]!=v[:2] or u[2]!=v[2] for u,v in zip(*a))
    else:
        t=plant(x,S/'repo-decided',Path('tr')/k).resolve()
        g,b=(subprocess.run([sys.executable,'-B','onecompiled.py',str(r),str(f)],capture_output=True,text=True).stdout for r in(S/'repo-decided',t)); shutil.rmtree(t)
        right="agrees" if "DIFFERS" not in g else "right tree differs: "+g; seen="DIFFERS" in b
    out.append(dict(fault=k,document=n,change=what,right=right,noticed=seen)); print(out[-1])
json.dump(out,open('extensions.json','w'),indent=1)
