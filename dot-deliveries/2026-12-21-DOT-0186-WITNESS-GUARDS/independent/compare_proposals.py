#!/usr/bin/env python3
"""Semantic, not byte, cross-check of frozen author's paper projections."""
from collections import Counter
from copy import deepcopy
from pathlib import Path
import json

from blind_guard_model import Machine

AUTHOR = Path(__file__).resolve().parent.parent
bare = {q["start"]:q for p in (AUTHOR /"proposed").glob("Q*.json")
        for q in (json.loads(p.read_text()),)}
logs = AUTHOR / "campaign/PAPER-PROJECTIONS.jsonl"
predefined = {
    "Q25a-omitted-control": next(i for i in bare if i.startswith("Q25-")),
    "Q30a-unavailable-control": next(i for i in bare if i.startswith("Q30-")),
}
for id, src in predefined.items():
    d = deepcopy(bare[src])
    d["start"] = d["context"]["program"] = id
    if id.startswith("Q25"):
        d["program"]["definitions"]["d0"]["sites"]["go"][3] = {}
    else:
        del d["grant"]["W"]
    bare[id] = d

class DocumentMachine(Machine):
    def qualified(self, name):
        d, n, visit = name
        if n == "entry":
            return d == self.program["entry"] and type(visit) is int and visit>=1
        return super().qualified(name)

def render(x):
    if isinstance(x,int):
        return x
    if x[0]=="case":
        return {"choice":x[1],"number":x[2],"payload":render(x[3])}
    assert x[0]=="tuple"
    return [render(y) for y in x[1]]

def normalize(p, obs, outcome):
    if outcome in ("NOT RUN","document-error"):
        return (outcome,)
    if outcome=="pre-entry":
        return (outcome,) # admission locus tested separately on the fixed starts
    pr = p["projection"]
    if outcome=="return":
        terminal=[render(pr["result"])]
    elif outcome=="failure":
        f=pr["failure"]
        terminal=[f["kind"],f["definition"],f.get("check"),[render(a) for a in f["args"]],f["held"]]
    else:
        assert outcome=="stop"
        terminal=[pr["stop"]]
    sample = ([pr["selected"]["debit"],pr["selected"]["available"]] if obs=="linked" else None)
    return outcome, terminal, sample

def normalize_own(x, obs):
    r=x["outcome"]
    if r in ("pre-entry","document-error","NOT RUN"):
        return (r,)
    if r.endswith("-stop"):
        settled=["result-check-allowance" if r=="result-allowance-stop" else r[:-5]]
        outcome="stop"
    elif r=="returned":
        settled=x["rendered"]
        outcome="return"
    else:
        kind={"unmatched":"unmatched","guard-rejection":"guard","result-rejection":"result"}[r]
        check=x.get("tag")
        if kind=="guard":
            role, index=check[:-1].split("(")
            check=[role,int(index)]
        settled=[kind,x["target"],check,x["rendered"],x["held"]]
        outcome="failure"
    sample=x["purchase"] if obs=="linked" else None
    return outcome,settled,sample

stats=Counter()
for row in map(json.loads,logs.read_text().splitlines()):
    key=row["case"]
    id=key["id"]
    obs="ordinary" if key["observer"]=="ordinary" else "linked"
    if id.startswith("Q17-"):
        # Nullary test is outside the independent model's allowed arity; no
        # attempt to infer exact reader diagnostics from its Python assertion.
        stats["unsupported nullary document"]+=1
        continue
    d=deepcopy(bare[id])
    d["grant"]={k:key[k] for k in ("W","C") if key[k] is not None}
    d["selection"]=key["pick"]
    try:
        own=DocumentMachine(d,obs).run()
    except Exception as e:
        print("ERR",key,type(e).__name__,e)
        stats["model error"]+=1
        continue
    got=normalize_own(own,obs)
    expected=normalize(row,obs,row["class"])
    if got!=expected:
        print("DIFF",key,got,expected)
        stats["disagreement"]+=1
    else:
        stats["agreed"]+=1
        stats["agreed: "+got[0]]+=1
print(json.dumps(dict(stats),sort_keys=True))
