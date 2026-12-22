"""Second traversal of frozen desk inputs; opposite observer on each case.
Independent expected complement rule from E3 102; the selected schedule
is independent of observer. No target emulator/reader invoked.
"""
import json
from pathlib import Path
from desk_model import classify
p=Path(__file__).resolve().parent
data=json.loads((p/"DESK-CASES.json").read_text())
model=json.loads((p/"DESK-RESULTS.json").read_text())
old={x["id"]:x for x in model}
records=[]
def other(o): return "ordinary" if o=="linked-exact" else "linked-exact"
def compare(id,role,doc,obs,kind,cause=None,count=None):
    r=classify(doc,obs)
    assert r["kind"]==kind,(id,role,obs,r,kind)
    if cause is not None: assert r["ground"]["cause"]==cause
    if count is not None: assert r["count"]==count
    records.append(dict(id=id,role=role,observer=obs,actual=r,expected=kind))
for x in data["pairs"]:
    obs=other(x["observer"]); id=x["id"]
    compare(id,"good",x["good"],obs,"admitted")
    kind="admitted" if id in {"P18","P19","P20"} else x["expected_kind"]
    cause=x["expected_cause"] if kind=="pre-entry" else None
    compare(id,"fault",x["fault"],obs,kind,cause)
for x in data["controls"]:
    id=x["id"]; causes={"U01":"visit-zero","U02":"unknown-occurrence","U03":"structural-selection"}
    compare(id,"control",x["model"],other(x["observer"]),"pre-entry" if id in causes else "admitted",causes.get(id))
for x in data["overlaps"]:
    id=x["id"]; kind=x["expected_kind"]; count=x["expected_count"]; cause=None
    if id=="X02": kind="pre-entry"; count=None; cause="missing-required-grant"
    elif id=="X03": kind="multi"; count=2
    compare(id,"contrast",x["model"],other(x["observer"]),kind,cause,count)
(p/"OBSERVER-CROSSCHECK.json").write_text(json.dumps(records,ensure_ascii=False,indent=2)+"\n")
print(len(records),"complement-observer predictions matched")
