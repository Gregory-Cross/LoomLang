"""The four texts of lean/texts and their Lean terms. usage: real.py TREE EVALUATOR OUT"""
from image import *
x=lambda n:["local",n]
def shelf():
    d=json.loads((TREE/"examples/01-add-and-budget/program.json").read_bytes()); one=json.loads((TREE/"examples/01-add-and-budget/input-1.json").read_bytes())
    s=start({},"sum",**one["grant"],x=one["data"]); return dict(s,program=d["program"],declarations=d["declarations"],builtin_pool=d["builtin_pool"],pool=dict(d["pool"],input=one["data"]))
E3=TREE/"compiler/m2/editions/E3"
whole=start({"r":["let","m","w"],"m":["prim","add",["a","a"]],"a":x("main.x"),"w":["tuple",["g","n","c"]],"g":["get","t","i"],"t":["tuple",["u","v"]],
 "u":x("main.r"),"v":["literal","one"],"i":["literal","one"],"n":["length","e"],"e":["tuple",[]],"c":["case","mark",2,"z"],"z":x("main.r")},"r",pool={"one":1})
whole["declarations"]=[["mark",5]]; whole["selection"]=["main","entry",1]
real={"shelf":shelf(),"zero":json.loads((E3/"mixed/ZeroSeed.json").read_bytes()),"shared":json.loads((E3/"tests/documents/one-site-at-both-places-of-a-prim.json").read_bytes()),"whole":whole}
def term(s):
    q=json.dumps; p=s["program"]; d=p["entry"]; f=p["definitions"][d]; decl=s["declarations"]; decl=list(decl.items()) if isinstance(decl,dict) else decl
    ch={"option":2,"order":3,"truth":2,**{a:b for a,b in decl}}
    def args(l,sc): return "("+" ".join(f"(.cons {go(o,sc)}" for o in l)+" .nil"+")"*len(l)+")" if l else ".nil"
    def paths(o,arms,other,sc):
        end=f".els {go(other,sc)}" if other else ".nil"
        for i,(j,e) in reversed(list(enumerate(arms))): end=f".arm {j} {go(e,[f'{d}.{o}.b{i}']+sc)} "+(end if end==".nil" else f"({end})")
        return end if end==".nil" else f"({end})"
    def go(o,sc):
        k,*l=f["sites"][o]
        if k=="local": return f"(.loc {q(o)} {sc.index(l[0])})"
        if k=="literal": return f"(.lit {q(o)} {q(l[0])})"
        if k=="let": return f"(.letIn {q(o)} {go(l[0],sc)} {go(l[1],[d+'.'+o]+sc)})"
        if k=="prim": return f"(.op {q(o)} (.prim .{l[0]}) {args(l[1],sc)})"
        if k=="tuple": return f"(.op {q(o)} .tup {args(l[0],sc)})"
        if k=="case_of": return f"(.caseOf {q(o)} {go(l[0],sc)} ⟨{q(l[1])}, {ch[l[1]]}⟩ {paths(o,l[2],l[3],sc)})"
        if k=="case": return f"(.op {q(o)} (.cas ⟨{q(l[0])}, {ch[l[0]]}⟩ {l[1]}) {args(l[2:],sc)})"
        return f"(.op {q(o)} .{dict(get='get',length='len')[k]} {args(l,sc)})"
    return f"⟨[{', '.join(f'({q(a)}, {b})' for a,b in decl)}], {q(d)}, {q(f['parameters'][0])}, {go(f['root'],[d+'.'+f['parameters'][0]])}⟩"
def example(name):
    f=TREE/"examples"/name; d=json.loads((f/"program.json").read_bytes()); one=json.loads((f/"input-1.json").read_bytes()); e=d["program"]["entry"]
    s=start({},"r",**one["grant"]); s=dict(s,program=d["program"],declarations=d["declarations"],builtin_pool=d["builtin_pool"],selection=[e,"entry",1])
    x=one["data"]; pool=dict(d["pool"])
    if isinstance(x,list): pool.update({f"in{i}":v for i,v in enumerate(x)}); pool["input"]=["tuple",[f"in{i}" for i in range(len(x))]]
    else: pool["input"]=x
    return dict(s,pool=pool)
def frozen(start):
    import glob
    for g in glob.glob(str(E3/"**/*.json"),recursive=True)+glob.glob(str(TREE/"contrib/second-set/documents/*.json"))+glob.glob(str(TREE/"docs/start/**/*.json"),recursive=True):
        try: d=json.loads(Path(g).read_bytes())
        except ValueError: continue
        if isinstance(d,dict) and d.get("start")==start and "program" in d: print(start,"is",Path(g).relative_to(TREE)); return d
choice=lambda:{"larger":example("02-larger-number"),"double":example("06-check-a-double"),"pair":frozen("an-analysis-in-one-site-at-both-places-of-a-prim"),"branch":frozen("branch")}
def ways():
    s=start({"r":["let","a","t"],"a":["case_of","s","option",[[1,"p"],[0,"q"]],None],"s":["get","u","i"],"u":x("main.x"),"i":["literal","one"],
     "p":["let","y","z"],"y":x("main.a.b0"),"z":["prim","add",["z1","z2"]],"z1":x("main.p"),"z2":x("main.a.b0"),"q":["tuple",["q1"]],"q1":x("main.a.b1"),
     "t":["case_of","t1","mark",[[2,"t2"]],"t3"],"t1":x("main.r"),"t2":x("main.t.b0"),"t3":["case_of","v","order",[],"v2"],"v":x("main.r"),"v2":["tuple",["v3","v4","v5"]],
     "v3":["literal","one"],"v4":x("main.r"),"v5":x("main.x")},"r",pool={"one":1})
    s["declarations"]=[["mark",5]]; s["selection"]=["main","entry",1]; return s
if __name__=="__main__":
    O=Path(sys.argv[3])
    for n,s in ({"ways":ways()} if sys.argv[4:]==["ways"] else choice() if sys.argv[4:]==["choice"] else real).items():
        (O/f"{n}.c.txt").write_bytes(text(s).encode()); (O/f"{n}.json").write_bytes(raw(s)); print(n,term(s))
