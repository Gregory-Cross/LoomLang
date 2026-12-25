"""gap.py OUT TRIAL : writes gap.json and gap.c.txt, a small program in which a call may find no rule, by the patched emitter; and runs it."""
import os, sys, json; os.environ["TREE"]="e4"; from pathlib import Path; O=Path(sys.argv[1]); sys.path.insert(0,sys.argv[-1])
from two import *
# main(x) = [one, f(x, one)];  f(zero, q) = q;  f(succ(p), w) = f(p, w+1).  Nothing else fits: f(anything else, w) fails, after the jumps
DEFS=dict(main=D("x","t",t=["tuple",["n","c"]],n=K("one"),c=["call","f",["x1","n1"]],x1=L("main.x"),n1=K("one")),
  f=DR("a b",R("q1",Con("peano",0),V("q")),R("again",Con("peano",1,V("p")),V("w")),q1=L("f.r0.q"),again=["call","f",["p1","s"]],p1=L("f.r1.p"),s=["prim","add",["w1","o"]],w1=L("f.r1.w"),o=K("one")))
def gap(k,inner,W=1000,**kw):
    pool=dict(one=1,e=["tuple",[]]); v=inner
    if inner=="zero": pool["b"]=["case","peano",2,0,"e"]; v="b"
    elif inner=="nat": pool["b"]=5; v="b"
    elif inner=="unit": v="e"
    elif inner=="other": pool["b"]=["case","option",2,1,"one"]; v="b"
    for i in range(k): pool["s%d"%i]=["case","peano",2,1,v]; v="s%d"%i
    x=pool.pop(v); names={k:w for k,w in pool.items()}
    d=doc(DEFS,names,x,W,1000,**kw); d["declarations"]=dict(peano=2); return d
if __name__=="__main__":
    d=gap(2,"other"); (O/"gap.json").write_bytes(raw(d)); (O/"gap.c.txt").write_bytes(a1_emit.emit(raw(d),"production")[0])
    for k,i in [(0,"zero"),(2,"zero"),(0,"nat"),(0,"other"),(2,"other"),(3,"nat"),(1,"unit")]:
        d=gap(k,i)
        for ob in ("ordinary","linked-exact"):
            f=image(d,harness=False); z=run(f,d,ob); ls=[json.loads(x) for x in z.out.splitlines()]
            print(json.dumps(dict(input=[k,i],observer=ob,exit=z.exit,err=z.err,lines=len(ls),kind=ls[-1]["kind"],keys=sorted(ls[-1]),projection=ls[-1]["projection"],before=[x.get("transition") or x["kind"] for x in ls[-2:-1]])))
            if (k,i,ob)==(2,"other","linked-exact"): (O/"gap.stdout.txt").write_bytes(z.out)
