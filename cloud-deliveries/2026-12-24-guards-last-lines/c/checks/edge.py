"""c_edge.py CHECKER_DIR: right texts whose start touches another limit of the runtime. Checker beside image and evaluator."""
import json,sys
from pathlib import Path
S=Path(__file__).resolve().parent; sys.path.insert(0,sys.argv[1]); sys.dont_write_bytecode=True; sys.set_int_max_str_digits(0)
import both,a1_emit,checker
rows={r["name"]:r["start"] for r in json.loads((both.TREE/"compiler/m2/development/a1_hand.json").read_bytes())}
def start(sites,root="r",pool=None,h="in",decl=(),grant=(10**9,10**9),defs=None,**more):
    d=json.loads(json.dumps(rows["pass-on"])); d["pool"]=dict({"in":3,"two":2,"e":["tuple",[]],"none":["case","option",2,0,"e"]},**(pool or {})); d["admissions"]=dict(h=h); d["builtin_pool"]=["e","none"]; d["declarations"]=[list(x) for x in decl]
    d["program"]=dict(entry="d",definitions=dict(dict(d=dict(parameters=["p"],root=root,sites=sites)),**(defs or {}))); d["grant"]=dict(W=grant[0],C=grant[1]); d["selection"]=["d","entry",1]; return dict(d,**more)
P=["local","d.p"]; I=dict(r=P)
def chain(n,last):
    s={"r":last}; 
    return s
deep={"k0":["tuple",[]]}
for i in range(1,3000): deep[f"k{i}"]=["tuple",[f"k{i-1}"]]
double={"k0":["tuple",[]]}
for i in range(1,30): double[f"k{i}"]=["tuple",[f"k{i-1}"]*2]
calls=lambda n:dict(defs={f"f{i}":dict(parameters=["q"],root="s",sites=dict(s=["tuple",["c"]],c=["call",f"f{i+1}",["a"]],a=["local",f"f{i}.q"]) if i<n else dict(s=["local",f"f{i}.q"])) for i in range(1,n+1)})
CASES=[("a case number of 2^64 in the pool",start(I,pool={"in":["case","c",2**70,2**64,"e"]},decl=[["c",2**70]])),
 ("a case number of 2^64-1 in the pool",start(I,pool={"in":["case","c",2**70,2**64-1,"e"]},decl=[["c",2**70]])),
 ("a case number of 2^63 in the program",start(dict(r=["case","c",2**63,"a"],a=P),decl=[["c",2**64-1]])),
 ("a count of 2^64 in the program",start(dict(r=["case","c",2,"a"],a=P),decl=[["c",2**64]])),
 ("a shared pool of 2^17 paths",start(I,pool={k:v for k,v in double.items() if int(k[1:])<=17},h="k17")),
 ("a deep pool",start(I,pool=deep,h="k2900")),
 ("63 frames",start(dict(r=["tuple",["c"]],c=["call","f1",["a"]],a=P),**calls(62))),("64 frames",start(dict(r=["tuple",["c"]],c=["call","f1",["a"]],a=P),**calls(63))),("65 frames",start(dict(r=["tuple",["c"]],c=["call","f1",["a"]],a=P),**calls(64))),
 ("a shift by 2^40, paid",start(dict(r=["prim","shl",["a","b"]],a=P,b=["literal","far"]),pool={"far":2**40},grant=(10**15,10**15))),
 ("a shift by 90,000, paid",start(dict(r=["prim","shl",["a","b"]],a=P,b=["literal","far"]),pool={"far":90000})),
 ("a shift by 150,000, paid",start(dict(r=["prim","shl",["a","b"]],a=P,b=["literal","far"]),pool={"far":150000})),
 ("shr by 2^80",start(dict(r=["prim","shr",["a","b"]],a=P,b=["literal","far"]),pool={"far":2**80})),
 ("a grant of 10^30",start(I,grant=(10**30,10**30))),("a grant of nothing",start(I,grant=(0,0))),
 ("divmod by zero, no zero in the pool",start(dict(r=["prim","divmod",["a","b"]],a=P,b=["prim","sub",["x","y"]],x=P,y=P))),
 ("a tuple of 90 places",start(dict({"r":["tuple",[f"a{i}" for i in range(90)]]},**{f"a{i}":P for i in range(90)}))),
 ("a tuple of 170 places",start(dict({"r":["tuple",[f"a{i}" for i in range(170)]]},**{f"a{i}":P for i in range(170)}))),
 ("a stop at an operation's hold",start(dict(r=["prim","xor",["a","b"]],a=P,b=P),context=dict(rows["pass-on"]["context"],schedule=dict(after="hold",cause="t",selection=["d","r",1])))),
 ("two handles",start(I,offered=["h"],admissions=dict(h="in",g="two")))]
only=sys.argv[2:]
for n,d in CASES:
    if only and not any(w in n for w in only): continue
    try: t=a1_emit.emit(a1_emit.written(d),"production")[0]
    except Exception as x: print(n,"| writer:",str(x)[:100]); continue
    for o in both.OBSERVERS:
        ok,r=checker.examine(t,d,o); e=both.evaluated(d,o,60); c=both.compiled(both.image(d,"production"),d,o,60)
        print(n,o[0],"| checker","yes" if ok else r.decode()[:110],"| image exit",c[0],len(c[1]),c[2][:80].strip().replace("\n"," / "),"evaluator",e[0],"| yes is right" if ok and r==c[1]==e[1] and c[0]==0 else "| WRONG YES" if ok else "| no")
