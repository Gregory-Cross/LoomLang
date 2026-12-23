import json,hashlib
from pathlib import Path
p=Path(__file__).resolve().parent
d=json.loads((p/"new-docs/N31-selection-zero.json").read_bytes())
d["start"]="N56-outside-choice";d["context"]["program"]="PN56";d["context"]["admission_map"]="MN56"
d["declarations"]=[["a",1],["b",1]];d["pool"]["b0"]=["case","b",1,0,"e"];d["pool"]["v1"]=1;d["admissions"]["h0"]="b0"
d["grant"]={"W":3,"C":0};d["program"]["definitions"]["d"]={"parameters":["p"],"root":"out","sites":{"out":["case_of","sub","a",[[0,"body"]],None],"sub":["local","d.p"],"body":["literal","v1"]}}
d["selection"]=["d","sub",1]
raw=(json.dumps(d,ensure_ascii=False,separators=(",",":"))+"\n").encode();(p/"new-docs/N56-outside-choice.json").write_bytes(raw)
e=dict(id="N56-outside-choice",target_mutant="M154",sha256=hashlib.sha256(raw).hexdigest(),bytes=len(raw),outcome="return",result="option.0(⟨⟩)",paid=[2,0],paid_events=2,linked=[[1,0],[1,0]],ordinary=None,reason="E3-c b.0 has the same ordinal as mapped a.0 but wrong choice. Outside analysis returns admitted none without entering arm; entry and subject local alone paid.",expected_diagnostic=None)
(p/"ADAPTIVE-7-PREDICTIONS.json").write_text(json.dumps([e],indent=2,ensure_ascii=False)+"\n")
