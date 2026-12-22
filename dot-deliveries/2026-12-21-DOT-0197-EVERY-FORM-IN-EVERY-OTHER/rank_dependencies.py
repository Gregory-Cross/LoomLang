"""Recompute rank and required forms from fixed admitted paper offers."""
from fractions import Fraction
from pathlib import Path
import json
from evaluator import evaluate
from pair_table import catalogue
from static_inventory import form

ROOT=Path(__file__).resolve().parent
keys={(p,a,r,b) for p,a,r,b,s,_ in catalogue() if s.startswith("allowed")}

def run():
    rows=[]
    for q in sorted((ROOT/"coverage").glob("*.offer.json")):
        assert q.stat().st_size<100_000
        o=json.loads(q.read_bytes());start=o["start"]
        p=o["context"]["descriptors"]["profile"]
        result=evaluate(o,"linked-exact")
        assert result["phase"]=="Return" and result["available"]==[0,0]
        paid=len(result["paid"])
        assert 0<paid<200
        pairs=set()
        for v in result["pairs"]:
            k=(p,v["outer"],v["role"],v["inner"])
            if k not in keys or (k[2].endswith("-later") and v["slot"]!=1):
                continue
            pairs.add(k)
        ds=o["program"]["definitions"]
        written=sorted({form(n,ds) for d in ds.values() for n in d["sites"].values()}
                       |({"rule"} if any("rules" in d for d in ds.values()) else set()))
        rows.append((start,p,paid,pairs,written,result["committed_pair"]))
    assert len(rows)==8
    out=[];seen=set()
    for rank in range(1,9):
        chosen=min(rows,key=lambda v:(-Fraction(len(v[3]-seen),v[2]),v[0]))
        rows.remove(chosen)
        name,p,paid,ps,written,total=chosen
        n=len(ps-seen);seen|=ps
        out.append({"rank":rank,"name":name,"profile":p,"paid_steps":paid,"grant":total,"new_pairs":n,
                    "new_per_paid":str(Fraction(n,paid)),"cumulative":len(seen),
                    "requires_written_forms":written})
    assert seen==keys
    return out

if __name__=="__main__":
    print(json.dumps(run(),sort_keys=True,indent=2))
