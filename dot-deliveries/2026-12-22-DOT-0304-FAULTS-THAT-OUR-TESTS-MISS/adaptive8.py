import json,hashlib
from pathlib import Path
p=Path(__file__).resolve().parent
d=json.loads((p/"new-docs/N54-let-second-field.json").read_bytes())
d["start"]="N57-branch-second-field";d["context"]["program"]="PN57";d["context"]["admission_map"]="MN57";d["declarations"]=[["a",1]];d["pool"]["a0"]=["case","a",1,0,"v0"]
d["program"]["definitions"]["d"]={"parameters":["p"],"root":"out","sites":{"out":["tuple",["first","an"]],"first":["literal","v1"],"an":["case_of","arg","a",[[0,"body"]],None],"arg":["literal","a0"],"body":["local","d.an.b0"]}}
raw=(json.dumps(d,ensure_ascii=False,separators=(",",":"))+"\n").encode();(p/"new-docs/N57-branch-second-field.json").write_bytes(raw)
e=dict(id="N57-branch-second-field",target_mutant="M156",sha256=hashlib.sha256(raw).hexdigest(),bytes=len(raw),outcome="return",result="⟨1,0⟩",paid=[9,3],paid_events=5,linked=[[5,3],[0,0]],ordinary=None,reason="E3-c selected analysis branch introduces binder, must release after body forwards into second tuple field. Entry, first/subject literals, local read 4 work; tuple (5,3); analysis unpriced.",expected_diagnostic=None)
(p/"ADAPTIVE-8-PREDICTIONS.json").write_text(json.dumps([e],indent=2,ensure_ascii=False)+"\n")
