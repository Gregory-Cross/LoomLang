"""c_native.py K/N: right texts only. The record that the checker promises, beside the compiled program (gcc, Linux) and the evaluator, byte for byte.
hand: the 101 starts of a1_hand.json; kinds: seven operations on every pair of eight operands, at a large grant and at each cut around the price."""
import json, sys, collections, time
from pathlib import Path
S=Path(__file__).resolve().parent; sys.dont_write_bytecode=True; sys.path.insert(0,str(S/"x/dot/checker"))
import both, a1_emit, checker
k,n=map(int,sys.argv[1].split("/")); rows={r["name"]:r["start"] for r in json.loads((both.TREE/"compiler/m2/development/a1_hand.json").read_bytes())}
OPS="mul divmod shl shr and or xor".split(); POOL=dict(zero=0,one=1,five=5,big=(1<<70)+12345,e=["tuple",[]],pair=["tuple",["five","big"]],none=["case","option",2,0,"e"],yes=["case","truth",2,1,"e"])
def kinds():
    for op in OPS:
        for x in POOL:
            for y in POOL:
                d=json.loads(json.dumps(rows["pass-on"])); d["pool"]=dict(POOL); d["admissions"]=dict(h=x); d["builtin_pool"]=["e","none"]
                d["program"]=dict(entry="d",definitions=dict(d=dict(parameters=["p"],root="r",sites=dict(r=["tuple",["m","c"]],m=["prim",op,["a","b"]],a=["local","d.p"],b=["literal",y],c=["local","d.p"]))))
                yield f"{op} {x} {y}",d
def look(d,native,o):
    text=a1_emit.emit(a1_emit.written(d),"production")[0]; ok,r=checker.examine(text,d,o); e=both.evaluated(d,o)
    if not ok: return "no: "+r.decode()[:90]
    if e[0]!=0 or e[1]!=r: return f"YES BUT evaluator exit {e[0]} differs"
    if native:
        c=both.compiled(both.image(d,"production"),d,o)
        if both.difference(e,c): return "YES BUT image: "+both.difference(e,c)[:200]
        return "yes = evaluator = image"
    return "yes = evaluator"
T=collections.Counter(); t0=time.time(); todo=[]
for name,d in rows.items(): todo.append(("hand "+name,d,True))
for name,d in kinds(): todo.append(("kinds "+name,d,True))
for q,(name,d,native) in enumerate(todo):
    if q%n!=k: continue
    for o in both.OBSERVERS:
        got=look(d,native,o); T[name.split()[0],o,got]+=1
        if "BUT" in got or got.startswith("no"): print(name,o,got,flush=True)
    if name.startswith("kinds"):
        op=name.split()[1]; ev=[json.loads(l) for l in both.evaluated(d,"ordinary")[1].splitlines()]
        spent=[0,0]; cuts=set()
        for l in ev:
            if l.get("attempted_debit"):
                w,c=l["attempted_debit"]
                for g in ((spent[0]+w-1,99999),(spent[0]+w,99999),(99999,spent[1]+c-1),(99999,spent[1]+c)):
                    if min(g)>=0: cuts.add(g)
                spent[0]+=w; spent[1]+=c
        for W,C in sorted(cuts):
            e=dict(d,grant=dict(W=W,C=C)); got=look(e,False,"ordinary"); T["cut","ordinary",got]+=1
            if "BUT" in got or got.startswith("no"): print(name,(W,C),got,flush=True)
print("##",round(time.time()-t0)); [print("##",v,*x) for x,v in sorted(T.items())]
