import json,copy,hashlib
from pathlib import Path
p=Path(__file__).resolve().parent
d=json.loads((p/"new-docs/N31-selection-zero.json").read_bytes())
d["context"]["descriptors"]["profile"]="a3b-pair";d["declarations"]=[["a",1]]
d["grant"]={"W":27,"C":0}
d["program"]["definitions"]["d"]={"parameters":["p"],"root":"out","sites":{"out":["case_of","sub","a",[[0,"body"]],None],"sub":["prim","add",["l","r"]],"l":["literal","v0"],"r":["literal","v0"],"body":["literal","v0"]}}
d["selection"]=["d","sub",1]
rows=[]
def save(name,target,doc,outcome,grant,linked,why):
 doc=copy.deepcopy(doc);doc["start"]=name;doc["context"]["program"]="P"+name;doc["context"]["admission_map"]="M"+name
 b=(json.dumps(doc,ensure_ascii=False,separators=(",",":"))+"\n").encode()
 (p/"new-docs"/(name+".json")).write_bytes(b)
 rows.append(dict(id=name,target_mutant=target,sha256=hashlib.sha256(b).hexdigest(),bytes=len(b),outcome=outcome,result=None,paid=[3,0],paid_events=3,linked=linked,ordinary=None,reason=why,expected_diagnostic=None))
save("N49-held-subject-cut","M094",d,"construction",d["grant"],[[0,0],[24,0]],
     "Entry and two literals pay 3; fresh natural Add 0+0 requires (24,1). W funded, construction zero; release work before analysis subject-cut and final sample.")
h=copy.deepcopy(d);h["grant"]={"W":27,"C":1};h["declarations"]=[];h["program"]["definitions"]["d"]={"parameters":["p"],"root":"sub","sites":{"sub":["prim","add",["l","r"]],"l":["literal","v0"],"r":["literal","v0"]}}
h["context"]["schedule"]={"selection":["d","sub",1],"after":"hold","cause":"timer"}
save("N50-arithmetic-held-stop","M099",h,"host",h["grant"],[[0,0],[24,1]],
     "Entry/literals pay 3, Add quote (24,1) under full hold. Interruption at hold sends HostStop then Release, not Commit; zero additional debit.")
(p/"ADAPTIVE-3-PREDICTIONS.json").write_text(json.dumps(rows,indent=2)+"\n")
