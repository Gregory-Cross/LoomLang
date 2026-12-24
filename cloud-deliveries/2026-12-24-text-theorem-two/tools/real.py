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
    def go(o,sc):
        k,*l=f["sites"][o]
        if k=="local": return f"(.loc {q(o)} {sc.index(l[0])})"
        if k=="literal": return f"(.lit {q(o)} {q(l[0])})"
        if k=="let": return f"(.letIn {q(o)} {go(l[0],sc)} {go(l[1],[d+'.'+o]+sc)})"
        if k=="prim": return f"(.op {q(o)} (.prim .{l[0]}) {args(l[1],sc)})"
        if k=="tuple": return f"(.op {q(o)} .tup {args(l[0],sc)})"
        if k=="case": return f"(.op {q(o)} (.cas ⟨{q(l[0])}, {ch[l[0]]}⟩ {l[1]}) {args(l[2:],sc)})"
        return f"(.op {q(o)} .{dict(get='get',length='len')[k]} {args(l,sc)})"
    return f"⟨[{', '.join(f'({q(a)}, {b})' for a,b in decl)}], {q(d)}, {q(f['parameters'][0])}, {go(f['root'],[d+'.'+f['parameters'][0]])}⟩"
if __name__=="__main__":
    O=Path(sys.argv[3])
    for n,s in real.items():
        (O/f"{n}.c.txt").write_bytes(text(s).encode()); (O/f"{n}.json").write_bytes(raw(s)); print(n,term(s))
