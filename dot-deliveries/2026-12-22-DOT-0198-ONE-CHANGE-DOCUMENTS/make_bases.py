"""Two exact listed inputs and two separately identified desk shape controls."""
import copy,json
from pathlib import Path
from reader_frozen import read
D=Path(__file__).resolve().parent
I=D.parent/"inputs/compiler/m2/editions/E3"
for n in ("MixB","ZeroSeed"):
    (D/"bases"/(n+".json")).write_bytes((I/"mixed"/(n+".json")).read_bytes())
def put(name,d):
    d["start"]=name
    d["context"]["admission_map"]="M"+name
    d["context"]["program"]="P"+name
    (D/"bases"/(name+".json")).write_text(json.dumps(d,separators=(",",":"),ensure_ascii=False)+"\n",encoding="utf-8")
x=json.loads((I/"gaps/Gap21.json").read_bytes())
x["pool"]["v4"]=["natural",2,"01"]
x["declarations"]={"a":2}
x["context"]["schedule"]={"selection":["d","n2",1],"after":"hold","cause":"desk"}
s=x["program"]["definitions"]["d"]["sites"]
s["n2"]=["length","n3"];s["n3"]=["literal","v3"]
put("SelectorShapes",x)
x=json.loads((I/"mixed/MixB.json").read_bytes())
s=x["program"]["definitions"]["d"]["sites"]
s["n0"]=["case_of","n1","option",[[0,"n6"],[1,"n3"]],None]
s["n1"]=["call","f",["n2","n7"]]
s["n7"]=["literal","v1"]
s["n4"]=["local","d.n0.b1"]
f=x["program"]["definitions"]["f"]
f["parameters"]=["p","q"]
f["rules"]=[{"patterns":[["con","a",1,[]],["var","y"]],"body":"a0"},
            {"patterns":[["var","x"],["var","y"]],"body":"a1"}]
f["sites"]={"a0":["local","f.r0.y"],"a1":["local","f.r1.x"]}
put("RuleShapes",x)
for p in sorted((D/"bases").glob("*.json")):
    for o in ("ordinary","linked-exact"):
        r=read(p.read_bytes(),o);print(p.name,o,r);assert r["status"]=="RIGHT_START",r
