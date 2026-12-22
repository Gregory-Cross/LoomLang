import runpy,json,copy
from pathlib import Path
m=runpy.run_path("delivery/evaluator_frozen.py")
run=m["run"]
base=json.loads(Path("inputs/compiler/m2/editions/E3/mixed/Local.json").read_text())
def doc(sites,pool=None,select=None):
    d=copy.deepcopy(base); d["grant"]={"W":1000,"C":1000}; f=d["program"]["definitions"]["d"];f["sites"]=sites;f["root"]="n0"
    if pool is not None: d["pool"]=pool
    if select is not None:d["selection"]=select
    return d
p={"e":["tuple",[]],"none":["case","option",2,0,"e"],"v0":1}
def out(r):return (r["terminal"].get("value"),r["paid"],r["sample"])
def val(r):return r["terminal"].get("value")
a=doc({"n0":["prim","add",["n1","n1"]],"n1":["local","d.p"]},p)
b=doc({"n0":["prim","add",["n1","n2"]],"n1":["local","d.p"],"n2":["local","d.p"]},p)
def crit1(x,y):return val(x)==val(y) and x["paid"]==y["paid"]
pc={"e":["tuple",[]],"none":["case","option",2,0,"e"],"one":1,"two":2,"v0":["tuple",["one","one"]]}
pd=copy.deepcopy(pc);pd["v0"]=["tuple",["one","two"]]
c=doc({"n0":["length","n1"],"n1":["local","d.p"]},pc);d=doc({"n0":["length","n1"],"n1":["local","d.p"]},pd)
pe=dict(p);pe["zero"]=0
e=doc({"n0":["prim","add",["n1","n2"]],"n1":["local","d.p"],"n2":["literal","zero"]},pe)
f=doc({"n0":["local","d.p"]},pe)
g=doc({"n0":["prim","compare",["n1","n1"]],"n1":["local","d.p"]},p); h=copy.deepcopy(g)
def crit4(x,y):return x["terminal"]["value"][2] + y["terminal"]["value"][2] == 2
i=doc({"n0":["local","d.p"]},p,["d","entry",1]);j=copy.deepcopy(i);j["selection"]=["d","n0",1]
def crit5(x,y):return x["sample"][0]==[1,0] and y["sample"][0]==[1,0] and x["sample"][1][0]-y["sample"][1][0]==1 and x["sample"][1][1]==y["sample"][1][1]
for label,x,y,mut,pred in [
  ("distinct written repeats",a,b,13,crit1),
  ("length independent of alias partition",c,d,11,crit1),
  ("add zero identity",e,f,7,lambda x,y:val(x)==val(y)),
  ("compare inversion on equal pair",g,h,9,crit4),
  ("selected entry/local availability difference",i,j,17,crit5),
]:
   ar=run(x);br=run(y);am=run(x,mut=mut);bm=run(y,mut=mut)
   assert pred(ar,br) and not pred(am,bm), label
   print(label,mut,"baseline",out(ar),out(br),"variant",out(am),out(bm))
print("5/5 independent paper metamorphic predictions separate the designated existing abstract model perturbation; 20 model runs")
