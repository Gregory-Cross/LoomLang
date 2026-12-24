import sys,json,re,textwrap
from pathlib import Path
S=Path(sys.argv[1]); D=S/"e4/reference/lean/E4-text/texts"
sys.dont_write_bytecode=True
sys.path[:0]=[str(S/"e4/compiler/m2/machine"),str(S/"e4/examples")]
import a1_emit
src=(S/"cloud-deliveries/2026-12-24-text-theorem-four/tools/calls4.py").read_text()
q=lambda s:json.dumps(s,ensure_ascii=False)
ns={"q":q,"json":json}; exec(src[src.index("def term(s):"):src.index("if __name__")],ns); term=ns["term"]
raw=lambda d:(json.dumps(d,separators=(",",":"),ensure_ascii=False)+"\n").encode()
def write(n,d):
    t=a1_emit.emit(raw(d),"production"); t=t[0] if isinstance(t,tuple) else t
    (D/f"{n}.c.txt").write_bytes(t if isinstance(t,bytes) else t.encode()); (D/f"{n}.json").write_bytes(raw(d))
for p in sorted((S/"e3/reference/lean/E3-text/texts").glob("*.json")):
    d=json.loads(p.read_bytes()); d["context"]["descriptors"]["profile"]="a4-pair"; write(p.stem,d)
import run as shelf
name="15-divisible-by-three"; row=next(r for r in json.loads((S/"e4/examples/catalogue.json").read_text()) if r["name"]==name)
f=S/"e4/examples"/name
d=shelf.make_start(json.loads((f/"program.json").read_bytes()),row["kind"],json.loads((f/"input-1.json").read_bytes()),"a4-pair")[0]
d=json.loads(d) if isinstance(d,(str,bytes)) else d
write("three",d)
new=json.loads(json.dumps(d)); 
def L(x): return ["local",x]
ops=["mul","divmod","shl","shr","and","or","xor"]; sites={}; tops=[]
for k,o in enumerate(ops):
    sites[f"a{k}"]=L("main.x"); sites[f"b{k}"]=["literal","three"]; sites[f"o{k}"]=["prim",o,[f"a{k}",f"b{k}"]]; tops.append(f"o{k}")
sites["t"]=["tuple",tops]
new["program"]={"entry":"main","definitions":{"main":{"parameters":["x"],"root":"t","sites":sites}}}
new["pool"]={"three":3,"input":22}; new["admissions"]={"h":"input"}; new["offered"]=["h"]; new["declarations"]=[]; new["builtin_pool"]=[]; new["grant"]={"W":5000,"C":500}; new["batch"]="T"; new["start"]="seven"
write("seven",new)
fix=lambda s:s.replace("(.prim .and)","(.prim .band)").replace("(.prim .or)","(.prim .bor)").replace("(.prim .xor)","(.prim .bxor)")
for n,x in (("Three",d),("Seven",new)): print(f"def {n}.source : Source :=\n  "+"\n    ".join(textwrap.wrap(fix(term(x)),140,break_long_words=False,break_on_hyphens=False)))
