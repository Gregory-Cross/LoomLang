"""joint.py: real images beside the Lean evaluator e4run and beside `answer` of textcheck4 --begins. A case is (name, document, depth).
What is compared, if the exit is 0: the payments (place, visit, event, price, balance after), the end (kind, axis, cause, place, result), the balances left.
Fault=... plants a fault in the runtime, to see that the comparison notices it."""
import os; os.environ["TREE"]="e4"
import lab, json, subprocess, collections, hashlib, concurrent.futures as cf
E4RUN=str(lab.S/"e4/reference/lean/E4/.lake/build/bin/e4run"); TC=str(lab.S/"e4/reference/lean/E4-text/.lake/build/bin/textcheck4")
W=lab.WORK; W.mkdir(exist_ok=True)
def lean(docs):
    f=W/("j%d.jsonl"%os.getpid()); f.write_bytes(b"".join(lab.raw(d) for d in docs))
    o=subprocess.run(["bash","-c","ulimit -v 4000000; exec timeout ${EV:-3} "+E4RUN+" "+str(f)],capture_output=True); assert o.returncode==0,o.stderr[-500:]
    l=[json.loads(x) for x in o.stdout.decode().split("\n") if x]; assert len(l)==len(docs),(len(l),len(docs)); return l
def seen(z):
    """what the record says, or None"""
    L=[json.loads(x) for x in z.out.splitlines()]
    if not L: return None
    k=L[-1]["kind"]
    if k=="pre-entry": return dict(kind="report",lines=len(L),cause=L[-1]["report"].get("cause"))
    ev=[]; stop=None; bal=None
    for x in L:
        if x["kind"]!="private-event": continue
        bal=x["settled"]
        if x["committed_prefix_after"]>x["committed_prefix_before"]: ev.append([[x["definition"],x["occurrence"],x["visit"]],x["event"],x["event_debit"],x["settled"]])
        if x["phase"]!="Commit" or "terminal" in x and "stop" in (x["terminal"] or {}): stop=x
    p=L[-1].get("projection",{}); return dict(kind=k,events=ev,stop=stop,bal=bal,result=p.get("result"),laststop=p.get("stop"),available=p.get("available"))
def compare(z,want,ob="ordinary"):
    """[] if they agree"""
    s=seen(z); o=want["ordinary"] if ob=="ordinary" or "run" in want["ordinary"] and "sample" in want[ob] else want[ob]; bad=[]
    if "run" not in o:
        if z.exit==0:
            if "report" not in o: return ["exit 0 where Lean says "+json.dumps(o)[:100]]
            if s["kind"]!="report" or s["lines"]!=1 : bad.append("a report is due, seen "+s["kind"])
            r=o["report"]; c=r if type(r) is str else r.get("cause")
            if s.get("cause")!=c: bad.append("cause %s, not %s"%(s.get("cause"),c))
        return bad
    if z.exit!=0: return []
    if s["kind"]!="public-projection": return ["exit 0 with "+s["kind"]+" where Lean runs"]
    r=o["run"]; we=[[e["place"],e["event"],e["price"],e["after"]] for e in r["events"]]
    if we!=s["events"]:
        i=next((i for i,(a,b) in enumerate(zip(we,s["events"])) if a!=b),min(len(we),len(s["events"]))); bad.append("payment %d of %d/%d: Lean %s, image %s"%(i,len(we),len(s["events"]),we[i:i+1],s["events"][i:i+1]))
    if r["balances"]!=s["bal"]: bad.append("balances %s %s"%(r["balances"],s["bal"]))
    e=r["end"]
    if e["kind"]=="return":
        if s["laststop"] is not None or str(s["result"])!=str(e["result"]): bad.append("result %s %s %s"%(str(e["result"])[:80],str(s["result"])[:80],s["laststop"]))
    elif e["kind"]=="cut":
        if (s["laststop"] or {}).get("axis")!=e["axis"]: bad.append("end %s %s"%(e["axis"],s["laststop"]))
    elif e["kind"]=="interruption":
        t=((s["stop"] or {}).get("terminal") or {}).get("stop",{})
        if (s["laststop"] or {}).get("cause")!=e["cause"] or [t.get("definition"),t.get("occurrence"),t.get("visit")]!=e["place"] or t.get("after")!=e["after"]: bad.append("end %s %s %s"%(e,s["laststop"],str(t)[:200]))
    else: bad.append("end "+e["kind"])
    return bad
def answers(cases,images,observers):
    """what Begins.lean says of each start on its text"""
    d=W/("b%d"%os.getpid()); d.mkdir(exist_ok=True); L=[]; texts={}
    for i,((n,x,q),ob) in enumerate(zip(cases,observers)):
        (d/("%d.json"%i)).write_bytes(lab.a1_emit.prepare(lab.raw(x),ob)[1])
        t=lab.bundle(x,q)["program.c"]; t=t[t.index(b'#include "a1.h"'):]; h=hashlib.sha256(t).hexdigest()[:16]
        if h not in texts: (d/(h+".c")).write_bytes(t); texts[h]=1
        L.append("%s/%d.json %s/%s.c"%(d,i,d,h))
    (d/"list").write_text("\n".join(L)+"\n"); return subprocess.run([TC,"--begins",str(d/"list")],capture_output=True,text=True).stdout.splitlines()
def go(cases,edits=(),begins=True,quiet=False):
    """cases: (name,doc,depth). Gives the differences"""
    cases=list(cases); keep=[]; refused=collections.Counter()
    for c in cases:
        try: lab.bundle(c[1],c[2]); keep.append(c)
        except Exception as e: refused["emitter: "+str(e)[:60]]+=1
    cases=keep; L=lean([c[1] for c in cases]); obs=["linked-exact" if i%2 else "ordinary" for i in range(len(cases))]
    B=answers(cases,None,obs) if begins else [""]*len(cases)
    byimg=collections.OrderedDict()
    for i,(n,d,q) in enumerate(cases): byimg.setdefault((json.dumps(d["program"]),q,json.dumps(d.get("declarations"))),[]).append(i)
    imgs={}
    def build(k): i=byimg[k][0]; return k,[ (j,None) for j in byimg[k]]
    for i,(n,d,q) in enumerate(cases): imgs[i]=lab.image(d,q,harness=False,edits=edits)
    with cf.ThreadPoolExecutor(4) as ex: Z=list(ex.map(lambda i: lab.run(imgs[i],cases[i][1],obs[i]),range(len(cases))))
    out=[]; ex=collections.Counter()
    for i,z in enumerate(Z):
        bad=compare(z,L[i],obs[i]); a=B[i] if i<len(B) else "?"
        last=z.last.get("kind"); kind="run" if last=="public-projection" else "report" if last=="pre-entry" else "none"
        if begins and z.exit==0 and a!=kind: bad.append("Begins.lean says %s, image %s"%(a,kind))
        if begins and z.exit==2 and a in("run","report"): ex["exit 2 where Begins.lean says "+a+": "+str(z.err[-1:])[:90]]+=1
        o=L[i]["ordinary"]; ex["exit %d, %s, Lean %s"%(z.exit,kind,o["run"]["end"]["kind"] if "run" in o else list(o)[0])]+=1
        if z.exit==3: ex["  "+str(z.err[-1:])[:90]]+=1
        if bad: out.append((cases[i][0],obs[i],bad))
    if not quiet:
        print("cases",len(cases),"different",len(out))
        for k,v in sorted(ex.items()): print("  ",v,k)
        for k,v in refused.items(): print("  ",v,k)
        for x in out[:12]: print("  DIFFERENT",x[0],x[1],str(x[2])[:700])
    return out
