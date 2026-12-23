import json,hashlib
from pathlib import Path
p=Path(__file__).resolve().parent
d=json.loads((p/"new-docs/N01-preceding-get.json").read_bytes())
d["start"]="N51-get-boundary";d["context"]["program"]="PN51";d["context"]["admission_map"]="MN51";d["pool"]["t"]=["tuple",["v0"]]
raw=(json.dumps(d,ensure_ascii=False,separators=(",",":"))+"\n").encode();(p/"new-docs/N51-get-boundary.json").write_bytes(raw)
e=dict(id="N51-get-boundary",target_mutant="M119",sha256=hashlib.sha256(raw).hexdigest(),bytes=len(raw),outcome="return",result="option.0(⟨⟩)",paid=[6,0],paid_events=4,linked=[[3,0],[0,0]],ordinary=None,reason="E3-b get index equal to arity is outside; exact price 3 plus three prior unit events; pay and retain admitted none, never read missing slot.",expected_diagnostic=None)
(p/"ADAPTIVE-4-PREDICTIONS.json").write_text(json.dumps([e],indent=2,ensure_ascii=False)+"\n")
