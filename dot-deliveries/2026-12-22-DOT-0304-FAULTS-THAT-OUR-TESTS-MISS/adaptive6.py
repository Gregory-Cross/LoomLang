import copy,json,hashlib
from pathlib import Path
p=Path(__file__).resolve().parent
d=json.loads((p/"new-docs/N41-distinct-tuple.json").read_bytes())
rows=[]
def save(name,target,d,paid,count,why):
 d=copy.deepcopy(d);d["start"]=name;d["context"]["program"]="P"+name;d["context"]["admission_map"]="M"+name
 raw=(json.dumps(d,ensure_ascii=False,separators=(",",":"))+"\n").encode();(p/"new-docs"/(name+".json")).write_bytes(raw)
 rows.append(dict(id=name,target_mutant=target,sha256=hashlib.sha256(raw).hexdigest(),bytes=len(raw),outcome="return",result="⟨1,0⟩",paid=paid,paid_events=count,linked=[[5,3],[0,0]],ordinary=None,reason=why,expected_diagnostic=None))
l=copy.deepcopy(d);l["grant"]={"W":9,"C":3};l["program"]["definitions"]["d"]={"parameters":["p"],"root":"out","sites":{"out":["tuple",["first","let"]],"first":["literal","v1"],"let":["let","arg","body"],"arg":["literal","v0"],"body":["local","d.let"]}}
save("N54-let-second-field","M128",l,[9,3],5,"E3-c release let holder before outer tuple consumes paid ordered field refs; distinct first field makes misplaced holder observable.")
f=copy.deepcopy(d);f["grant"]={"W":10,"C":3}
f["program"]["definitions"]["d"]={"parameters":["p"],"root":"out","sites":{"out":["tuple",["first","call"]],"first":["literal","v1"],"call":["call","f",["arg"]],"arg":["literal","v0"]}}
f["program"]["definitions"]["f"]={"parameters":["p"],"rules":[{"patterns":[["var","x"]],"body":"out"}],"sites":{"out":["local","f.r0.x"]}}
f["context"]["descriptors"]["profile"]="a3b-pair"
save("N55-rule-second-field","M152",f,[10,3],6,"E3-c rule head variable holder released before transfer of returned value and before outer tuple's two field consumption. First literal1, call on literal0 returns0; entry, first/arg literals, call, local all unit; tuple (5,3).")
(p/"ADAPTIVE-6-PREDICTIONS.json").write_text(json.dumps(rows,indent=2,ensure_ascii=False)+"\n")
