import json,pathlib,copy,sys,hashlib
D=pathlib.Path(sys.argv[1])
def load(n):return json.loads((D/n).read_bytes())
def dump(n,x):
 b=(json.dumps(x,separators=(",",":"))+"\n").encode();(D/n).write_bytes(b)
 print(n,len(b),hashlib.sha256(b).hexdigest())
for mode in ("analysis","rules"):
 for side in ("before","after"):
  x=load(f"{mode}-{side}.json");x["context"]["descriptors"]["profile"]="a4-pair"
  dump(f"{mode}4-{side}.json",x)
x=load("rules-before.json")
x["program"]["definitions"]=dict(reversed(list(x["program"]["definitions"].items())))
dump("rules-reordered.json",x)
x=load("analysis-after.json")
x["declarations"]=[["bad.name",3]]
for v in x["pool"].values():
 if isinstance(v,list) and v[0]=="case": v[1]="bad.name"
for n in x["program"]["definitions"]["m"]["sites"].values():
 if n[0]=="case_of":n[2]="bad.name"
dump("invalid-name.json",x)
