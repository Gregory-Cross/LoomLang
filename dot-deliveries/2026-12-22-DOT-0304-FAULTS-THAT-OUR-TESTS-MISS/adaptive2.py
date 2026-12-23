import json,hashlib
from pathlib import Path
p=Path(__file__).resolve().parent
d=json.loads((p/"new-docs/N31-selection-zero.json").read_bytes())
d["start"]="N48-structural-selection";d["context"]["program"]="PN48";d["context"]["admission_map"]="MN48";d["grant"]={"W":3,"C":0}
d["program"]["definitions"]["d"]={"parameters":["p"],"root":"out","sites":{"out":["let","arg","body"],"arg":["literal","v0"],"body":["local","d.out"]}}
d["selection"]=["d","out",1]
b=(json.dumps(d,ensure_ascii=False,separators=(",",":"))+"\n").encode()
(p/"new-docs/N48-structural-selection.json").write_bytes(b)
e=dict(id="N48-structural-selection",target_mutant="M015",sha256=hashlib.sha256(b).hexdigest(),bytes=len(b),outcome="pre-entry",result=None,paid=[0,0],paid_events=0,linked=None,ordinary=dict(outcome="return",result=0,paid=[3,0],paid_events=3),reason="E3-a linked selection of structural let is one admissibility ground, ordinary ignores it and entry+literal+local pay three unit events.",expected_diagnostic=None)
(p/"ADAPTIVE-2-PREDICTIONS.json").write_text(json.dumps([e],indent=2)+"\n")
