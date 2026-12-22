import json
from matched_evaluator import evaluate
from pathlib import Path
data=json.loads(Path("DESK-RECORDS.json").read_bytes())
n=0
for k,v in data["own"].items():
    assert evaluate(v["start"]) == v["rows"],k
    n+=1
for k,v in data["frozen"].items():
    s=json.loads((Path("../inputs/compiler/m2/editions/E3/mixed")/(k+".json")).read_bytes())
    for o,rows in v.items():
        if rows is None:continue
        assert evaluate(s,o)==rows,(k,o)
        n+=1
print(n,"matched-feature derived emitter controls (NOT independent)")
