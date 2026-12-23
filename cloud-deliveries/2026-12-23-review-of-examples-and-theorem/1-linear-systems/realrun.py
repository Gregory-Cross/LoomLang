"""My own random starts, purchased from the REAL reference evaluator. usage: realrun.py DELIVERY EVALUATOR SEED COUNT [fault]
For each: verdict = the oracle's, and result, work, construction, events = loomlite's. Then exact grant, work-1, construction-1."""
import sys,json,random,collections,copy
from pathlib import Path
from loomlite import *; from oracle import *; from starts30 import real,P,D
R=random.Random(int(sys.argv[3])); N=int(sys.argv[4]); fault=len(sys.argv)>5
if fault:   # planted fault: positive(0) answers true, so a zero denominator passes (the reader refuses programs with unused sites, so a guard is spoiled, not cut out)
    P=copy.deepcopy(P); d=P["full"]["definitions"]["positive"]["sites"]; assert d["s005"]==["literal","false"]; d["s005"]=["literal","true"]
T0={k:json.load(open(D/"starts"/f)) for k,f in(("full","full-half.json"),("scalar","scalar-unit.json"))}
def encode(kind,v,W,C,name):
    doc=copy.deepcopy(T0[kind]); keep={k:x for k,x in doc["pool"].items() if not k.startswith("v0")}
    inv={}; pool=dict(keep); dec=decode(doc)
    for k in keep: inv[typed(dec(k))]=k
    def e(x):
        t=typed(x)
        if t in inv: return inv[t]
        if type(x) is int: spec=x if x<2**50 else ["natural",bits(x),bin(x)[:1:-1]]
        elif type(x) is Case: spec=["case",x.name,{"order":3,"solution":1,"contradiction":1}.get(x.name,2),x.tag,e(x.payload)]
        else: spec=["tuple",[e(y) for y in x]]
        l="q%d"%len(pool); pool[l]=spec; inv[t]=l; return l
    r=e(v); doc.update(start=name,pool=pool,admissions={"H0":r},grant={"W":W,"C":C}); doc["program"].update(P[kind])
    s=doc["program"]["definitions"][P[kind]["entry"]]; doc["selection"]=[P[kind]["entry"],next(k for k,n in s["sites"].items() if n[0]=="literal"),1]
    return doc
def typed(x): return ("n",x) if type(x) is int else (("c",x.name,x.tag,typed(x.payload)) if type(x) is Case else ("t",)+tuple(map(typed,x)))
M={k:Machine(p,CONST.get) for k,p in P.items()}; T=collections.Counter(); bad=[]; runs=0
for i in range(N):
    kind="scalar" if i%4==3 and not fault else "full"
    if kind=="scalar":
        x=R.choice([0,1,2,R.getrandbits(70)]); a=R.choice([0,1,1,2]); v=(a,R.choice([a*x,x,0,1]),Case("certificate",R.choice([0,1]),R.choice([x,1])))
        for _ in range(R.choice([0,0,1])): v=mutate(R,v)
        o=judge_scalar(v)
    else:
        v=rnd_case(R); 
        if fault and type(v) is tuple and len(v)==5 and type(v[4]) is Case and v[4].tag==0 and type(v[1]) is int: v=v[:4]+(sol(0,[0]*min(v[1],9)),)
        o=judge_full(v)
    m=M[kind].run(v); mine=(show(m[0]),)+m[1:]
    plan=[(m[1],m[2],mine)]
    if i%5==0: 
        for W,C in((m[1]-1,m[2]),(m[1],m[2]-1)):
            if C>=0: q=M[kind].run(v,W,C); plan.append((W,C,q))
    for W,C,want in plan:
        g=real(encode(kind,v,W,C,f"r{sys.argv[3]}-{i}-{runs}"),R.choice(["ordinary","linked-exact"])); runs+=1
        res=g[0]; vd={"solution.0(⟨⟩)":"solution","contradiction.0(⟨⟩)":"contradiction","truth.0(⟨⟩)":"refused","option.0(⟨⟩)":"refused"}.get(res,res)
        good=tuple(g)==tuple(want) and (vd==o or (want is not mine and vd.startswith("stop"))); T[kind,o,res]+=1
        if not good: bad.append((show(v)[:200],o,g,want))
print("real evaluator runs",runs,"disagreements",len(bad)); [print(k,c) for k,c in sorted(T.items())]; print(bad[:4])
