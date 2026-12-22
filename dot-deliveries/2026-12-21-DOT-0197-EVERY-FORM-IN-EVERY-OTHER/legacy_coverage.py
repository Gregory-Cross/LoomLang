"""Intersect named frozen desk event evidence with the positional taxonomy."""
from collections import Counter
from pathlib import Path
import json
import sys
from pair_table import catalogue

ROOT=Path(__file__).resolve().parent
T={(p,o,s,i) for p,o,s,i,v,_ in catalogue() if v.startswith("allowed")}
def main():
    base=Path(sys.argv[1])/"compiler"/"m2"/"editions"/"E3"
    f=ROOT/"FROZEN-DESK.jsonl"
    assert f.stat().st_size<1_500_000
    lines=map(json.loads,f.read_bytes().splitlines())
    named=[]; all_reached=Counter(); full_reached=Counter()
    for row in lines:
        if row["class"]!="source-derived-desk":
            continue
        x=json.loads((base/row["offer"]).read_bytes());p=x["context"]["descriptors"]["profile"]
        result=row["model"]
        events={e["reach_index"] for e in result["reached"]}
        pairs=set()
        for v in result["pairs"]:
            k=(p,v["outer"],v["role"],v["inner"])
            if k not in T:continue
            if k[2].endswith("-later") and v["slot"]!=1:continue
            assert v["inner_reach_index"] in events
            pairs.add(k)
        named.append({"start":row["start"],"profile":p,"phase":result["phase"],
                      "reached_classes":[list(z[1:]) for z in sorted(pairs)]})
        all_reached.update(pairs)
        if result["phase"]=="Return":
            full_reached.update(pairs)
    assert len(named)==62
    print(json.dumps({"profiles":{p:{"named_inputs":sum(x["profile"]==p for x in named),
        "classes_reached_in_any_model_run":sum(k[0]==p for k in all_reached),
        "classes_reached_in_completed_return_run":sum(k[0]==p for k in full_reached)}
        for p in ("a3a-pair","a3b-pair")},"named":named},sort_keys=True,indent=2))
if __name__=="__main__":
    main()
