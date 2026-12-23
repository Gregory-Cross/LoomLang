import copy,json,hashlib
from pathlib import Path
p=Path(__file__).resolve().parent
rows=[]
def save(name,target,d,result,paid,count,linked,why):
 d=copy.deepcopy(d);d["start"]=name;d["context"]["program"]="P"+name;d["context"]["admission_map"]="M"+name
 raw=(json.dumps(d,ensure_ascii=False,separators=(",",":"))+"\n").encode();(p/"new-docs"/(name+".json")).write_bytes(raw)
 rows.append(dict(id=name,target_mutant=target,sha256=hashlib.sha256(raw).hexdigest(),bytes=len(raw),outcome="return",result=result,paid=paid,paid_events=count,linked=linked,ordinary=None,reason=why,expected_diagnostic=None))
d=json.loads((p/"new-docs/N02-empty-content.json").read_bytes());d["pool"]["v1"]=1;d["pool"]["t"]=["tuple",["v0"]];d["pool"]["a0"]=["case","a",1,0,"t"]
d["program"]["definitions"]["f"]={"parameters":["p"],"rules":[{"patterns":[["con","a",0,[]]],"body":"yes"},{"patterns":[["var","x"]],"body":"no"}],"sites":{"yes":["literal","v1"],"no":["literal","v0"]}}
save("N52-nonempty-pattern","M143",d,0,[4,0],4,[[1,0],[1,0]],"E3-c empty-tuple pattern fails on one-slot payload; catchall returns zero. Mutant accepting any tuple chooses first body literal1.")
d=json.loads((p/"new-docs/N41-distinct-tuple.json").read_bytes());d["grant"]={"W":6,"C":2};d["pool"].pop("v1",None)
d["program"]["definitions"]["d"]={"parameters":["p"],"root":"out","sites":{"out":["tuple",["let"]],"let":["let","arg","body"],"arg":["literal","v0"],"body":["local","d.let"]}}
d["selection"]=["d","out",1]
save("N53-release-let-field","M128",d,"⟨0⟩",[6,2],4,[[3,2],[0,0]],"E3-c let initializer holder is released on forwarding the local body into a one-field outer tuple. Entry+literal+local unit, tuple (3,2).")
(p/"ADAPTIVE-5-PREDICTIONS.json").write_text(json.dumps(rows,indent=2,ensure_ascii=False)+"\n")
