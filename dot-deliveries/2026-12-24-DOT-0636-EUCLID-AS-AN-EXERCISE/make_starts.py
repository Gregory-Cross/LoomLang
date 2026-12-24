"""The actual resolved E3 Gcd.program in bound reference/lean/E3/LoomE3/Programs/Gcd.lean."""
import json,pathlib,sys
D=pathlib.Path(sys.argv[1]); D.mkdir(parents=True,exist_ok=True)
gcd={
 "call":["call","g",["g0","g1"]],
 "g0":["get","p0","i0"],"p0":["local","gcd.p"],"i0":["literal","zero"],
 "g1":["get","p1","i1"],"p1":["local","gcd.p"],"i1":["literal","one"]}
g={
 "t1":["case_of","c1","order",[[1,"b1"]],"t2"],
 "c1":["prim","compare",["a1","z1"]],"a1":["local","g.a"],"z1":["literal","zero"],"b1":["local","g.b"],
 "t2":["case_of","c2","order",[[1,"a2"]],"t3"],
 "c2":["prim","compare",["b2","z2"]],"b2":["local","g.b"],"z2":["literal","zero"],"a2":["local","g.a"],
 "t3":["case_of","c3","order",[[0,"r0"],[1,"a6"]],"r2"],
 "c3":["prim","compare",["a3","b3"]],"a3":["local","g.a"],"b3":["local","g.b"],
 "r0":["call","g",["a4","s0"]],"a4":["local","g.a"],
 "s0":["prim","sub",["b4","a5"]],"b4":["local","g.b"],"a5":["local","g.a"],
 "a6":["local","g.a"],
 "r2":["call","g",["s2","b8"]],"s2":["prim","sub",["a7","b7"]],
 "a7":["local","g.a"],"b7":["local","g.b"],"b8":["local","g.b"]}
program={"entry":"gcd","definitions":{"gcd":{"parameters":["p"],"root":"call","sites":gcd},"g":{"parameters":["a","b"],"root":"t1","sites":g}}}
def start(a,b,name,W,C):
    pool={"zero":0,"one":1}; names=[]
    for i,n in enumerate((a,b)):
        k=next((k for k,x in pool.items() if x==n),None)
        if k is None: k=f"n{i}";pool[k]=n
        names.append(k)
    pool["arg"]=["tuple",names]
    return {"batch":"proof","start":name,"context":{"admission":"A0","admission_map":"M0","build":"B0","descriptors":{"canonical":"K0","hash":"H0","profile":"a3b-pair"},"export":"b","program":"P0","schedule":"no-external-interruption","scope":"serial-root"},"pool":pool,"admissions":{"input":"arg"},"offered":["input"],"grant":{"W":W,"C":C},"declarations":[],"builtin_pool":[],"selection":["gcd","call",1],"program":program}
for a,b,name,W,C in [(15,6,"euclid",469,32),(1071,462,"euclid-large",100000,100000),(0,0,"euclid-zero",39,2),(5,0,"euclid-right-zero",65,4),(0,5,"euclid-left-zero",39,2),(6,15,"euclid-reverse",100000,100000),(15,6,"euclid-short",468,32),(15,6,"euclid-construction",469,31)]:
    (D/f"{name}.json").write_text(json.dumps(start(a,b,name,W,C),indent=1)+"\n")
