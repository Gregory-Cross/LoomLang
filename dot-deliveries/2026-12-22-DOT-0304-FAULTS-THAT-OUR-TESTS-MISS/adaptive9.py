import hashlib,json
from pathlib import Path
p=Path(__file__).resolve().parent
d=json.loads((p/"new-docs/N12-scheduled-definition.json").read_bytes())
d["start"]="N58-held-definition";d["context"]["program"]="PN58";d["context"]["admission_map"]="MN58"
d["context"]["schedule"]["after"]="hold"
raw=(json.dumps(d,ensure_ascii=False,separators=(",",":"))+"\n").encode();(p/"new-docs/N58-held-definition.json").write_bytes(raw)
e=dict(id="N58-held-definition",target_mutant="M168",sha256=hashlib.sha256(raw).hexdigest(),bytes=len(raw),outcome="host",result=None,paid=[4,0],paid_events=4,linked=[[1,0],[3,0]],ordinary=None,reason="E3-h scheduled f.again hold must not interrupt earlier d.again with same spelling; correct prefix 4, earlier d.again sample (1,0) and remaining (3,0).",expected_diagnostic=None)
(p/"ADAPTIVE-9-PREDICTIONS.json").write_text(json.dumps([e],indent=2)+"\n")
