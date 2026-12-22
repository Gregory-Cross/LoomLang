"""Inventory named byte/legacy cases; this is not an evaluator."""
import collections
import hashlib
import json
from pathlib import Path
import sys

ROOT=Path(sys.argv[1])
E=ROOT/"compiler/m2/editions/E3/byte-cases.json"
raw=E.read_bytes()
assert len(raw)<100_000
bundle=json.loads(raw)

def unique(rows):
    out={}
    for k,v in rows:
        assert k not in out
        out[k]=v
    return out

def recode(line):
    assert line.endswith("\n") and line.count("\n")==1
    parsed=json.loads(line,object_pairs_hook=unique)
    canonical=json.dumps(parsed,ensure_ascii=False,sort_keys=True,separators=(",",":"))+"\n"
    assert canonical.encode()==line.encode()
    return parsed

offers=[]
for row in bundle["reports"]:
    a=recode(row["expected_line"])
    o=row["offer"]
    assert a["kind"]=="pre-entry" and a["start"]==o["start"] and a["observer"]==row["observer"]
    assert row["exit"]==0 and "projection" not in a
    offers.append(o["start"])

interrupt=[]
for row in bundle["interruptions"]:
    a=recode(row["expected_projection_line"])
    d=row["offer"]; p=a["projection"]; h=row["terminal_stop"]
    assert a["kind"]=="public-projection" and a["start"]==d["start"] and a["observer"]==row["observer"]
    assert h["phase"]=="HostStop" and p["stop"]["cause"]==h["cause"]
    assert p["public_actions"]==[] and p["later_readable_state"]=={} and "result" not in p
    interrupt.append((d["start"],h["after"]))
assert len(set(offers))==len(offers)==26 and len(interrupt)==12
legacy={}
for f in ("b6","b14"):
    p=ROOT/f"reference/ocaml/{f}-program-starts.json"
    assert p.stat().st_size<1_500_000
    rows=json.loads(p.read_bytes())
    counts=collections.Counter()
    starts=collections.Counter()
    for w in rows:
        nodes=[n for d in w["program"]["definitions"].values() for n in d["sites"].values()]
        counts.update(n[0] for n in nodes)
        starts.update({n[0] for n in nodes})
    legacy[f]=dict(rows=len(rows),distinct_batch_start=len({(w["batch"],w["start"]) for w in rows}),
        profiles=collections.Counter(w["context"]["descriptors"]["profile"] for w in rows),
        schedules=collections.Counter(str(w["context"]["schedule"]) for w in rows),
        written_nodes=counts,offers_with_written_node=starts,
        has_full_private_streams=False)
print(json.dumps(dict(source_sha256=hashlib.sha256(raw).hexdigest(),standing=bundle["status"],
   pre_entry_exact_wire_lines=len(offers),interruption_exact_projection_lines=len(interrupt),
   interruption_forms=collections.Counter(h for _,h in interrupt),full_private_wire_streams=0,legacy=legacy),
   indent=2,ensure_ascii=False,sort_keys=True))
