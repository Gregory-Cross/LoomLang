"""Score six frozen-model variants on separate freshly copied predictions only."""
import argparse
import copy
import json
from pathlib import Path

from paired_model import ABS, Payloads, no_dup, run

FAULTS=("premature_read","signed_underflow","construction_first","omit_preparation_debit",
        "publish_staged","preceding_debit")

def first(a,b,path="$"):
    if type(a) is not type(b): return [path,a,b]
    if type(a) is list:
        for i,(x,y) in enumerate(zip(a,b)):
            r=first(x,y,f"{path}[{i}]")
            if r: return r
        if len(a)!=len(b): return [path+".length",len(a),len(b)]
    elif type(a) is dict:
        for k in list(a)+[k for k in b if k not in a]:
            if k not in a or k not in b: return [path+"."+k,a.get(k,ABS),b.get(k,ABS)]
            r=first(a[k],b[k],path+"."+k)
            if r: return r
    elif a!=b: return [path,a,b]
    return None

def private(r):
    return {k:r[k] for k in ("events","prefix","last_committed_event_debit","cumulative_committed","final_available","selected_commit_reached")}

def project(r,level):
    if level=="private": return private(r)
    if level=="ordinary": return r["ordinary"]
    return {"ordinary":r["ordinary"],"bought":r["bought"]}

def summarize(rows):
    mutants=[]; labels={}
    for fault in FAULTS:
        projections={k:{"changed_count":0,"unchanged_count":0,"not_applicable_count":0,"first_differing":None,"first_survivor":None} for k in ("private","ordinary","linked-exact")}
        local=[]
        for original in rows:
            before=copy.deepcopy(original)
            alt=run(copy.deepcopy(before["start"]),before["observer"],fault)
            assert len(alt["events"])<=3
            assert before==original
            row={"key":before["key"],"observer":before["observer"],"comparisons":{}}
            for lev,stats in projections.items():
                if lev!="private" and lev!=before["observer"]:
                    stats["not_applicable_count"]+=1
                    continue
                d=first(project(before,lev),project(alt,lev))
                row["comparisons"][lev]=d
                k="first_differing" if d else "first_survivor"
                stats[("changed" if d else "unchanged")+"_count"]+=1
                if stats[k] is None:
                    stats[k]={"key":before["key"],"observer":before["observer"],"value":d}
            local.append(row)
        labels[fault]=len(local)
        mutants.append({"fault":fault,"per_observation":projections,"rows":local})
    v=Payloads({"left":"5","right":"3"})
    assert v.headers==(3,2)
    try: v.read(0,"explicit work-refusal control")
    except PermissionError as e: guard=str(e)
    else: raise AssertionError("guard failed")
    try: json.loads('{"site": "x", "site":"y"}',object_pairs_hook=no_dup)
    except ValueError as e: duplicate=str(e)
    else: raise AssertionError("duplicate accepted")
    return {"schema":"paired-obtained-variant-controls-v1","guard_refused":guard,
            "duplicate_key_refused":duplicate,"predictions_per_fault":labels,"mutations":mutants}

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--predictions",type=Path,default=Path("out/PREDICTIONS.json"))
    p.add_argument("--output",type=Path,required=True)
    args=p.parse_args()
    rows=json.loads(args.predictions.read_bytes(),object_pairs_hook=no_dup)["predictions"]
    assert len(rows)==102
    c=summarize(rows)
    args.output.write_text(json.dumps(c,ensure_ascii=False,separators=(",",":"))+"\n",encoding="utf-8")
    print("Guard:",c["guard_refused"],"; duplicate input:",c["duplicate_key_refused"])
    for m in c["mutations"]:
        print(m["fault"],[(k,z["changed_count"],(z["first_differing"] or {}).get("key"),(z["first_differing"] or {}).get("value",[None])[0]) for k,z in m["per_observation"].items()])

if __name__=="__main__": main()
