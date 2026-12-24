"""Pairs of starts that differ and give the same record.   python3 -B twins.py EVALUATOR BASE.json   (BASE: the start of the example in E4-i)"""
import json,subprocess,copy,hashlib,sys
EV=sys.argv[1]
base=json.loads(open(sys.argv[2],encoding="utf8").read())
def run(d,obs="ordinary"):
    b=json.dumps(d,ensure_ascii=False,separators=(",",":")).encode()
    p=subprocess.run([EV,d["batch"]+"/"+d["start"],obs,"program-stdin",str(len(b))],input=b,capture_output=True)
    return p.returncode,p.stdout,p.stderr
def prog(sites,root="n",x=5,**pool):
    d=copy.deepcopy(base); d["pool"]={"x":x,**pool}; d["admissions"]={"h":"x"}; d["offered"]=["h"]; d["builtin_pool"]=[];d["declarations"]=[]
    d["grant"]={"W":400,"C":40}; d["program"]={"entry":"d","definitions":{"d":{"parameters":["p"],"root":root,"sites":sites}}}; d["selection"]=["d",root,1]; return d
def show(name,a,b):
    ra,rb=run(a),run(b); assert ra[0]==rb[0]==0,(ra[2],rb[2])
    print(name,"same record" if ra[1]==rb[1] else "different records",len(ra[1]))
cmp={"n":["prim","compare",["a","b"]],"a":["local","d.p"],"b":["literal","y"]}
show("compare p with 100, input 5 / 6:",prog(cmp,x=5,y=100),prog(cmp,x=6,y=100))
const={"n":["literal","y"]}
show("constant 7, input 5 / 3000000:",prog(const,x=5,y=7),prog(const,x=3000000,y=7))
def branch(op): return prog({"n":["case_of","c","order",[[0,"r"]],"e"],"c":["prim","compare",["a","b"]],"a":["local","d.p"],"b":["literal","y"],"r":["literal","y"],"e":["prim",op,["f","g"]],"f":["local","d.p"],"g":["literal","y"]},x=5,y=100)
show("branch not taken: add / mul:",branch("add"),branch("mul"))
k=prog(const,x=5,y=7); l=copy.deepcopy(k); l["program"]["definitions"]["never"]={"parameters":["q"],"root":"z","sites":{"z":["local","never.q"]}}
show("one more definition that nobody calls:",k,l)
show("control: compare, input 5 / 9:",prog(cmp,x=5,y=100),prog(cmp,x=9,y=100))
