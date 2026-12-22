"""Independently recount R1 separated seed and fixed coverage tables."""
from collections import Counter, defaultdict
from copy import deepcopy
import json
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
D=HERE.parent
sys.path.insert(0,str(D))
from generator import population, rare_controls
from model import evaluate

OBS=("ordinary","linked-exact")


def checked_counts(deck,reference):
    totals=Counter()
    purchases={}
    for r in deck:
        d=r["document"]
        profile=d["context"]["descriptors"]["profile"]
        totals[profile]+=1
        names={node[1] for f in d["program"]["definitions"].values()
               for node in f["sites"].values() if node[0]=="prim"}
        if profile=="b8-pair":
            assert names <= {"divmod","compare"} and d["admission_mode"]=="program-choice-roots" and "fixture_key" in d
        else:
            assert profile in ("a3a-pair","a3b-pair") and names <= {"add","sub","compare"}
            assert "admission_mode" not in d and "fixture_key" not in d
        for observer in OBS:
            key=profile+"/"+observer
            x=purchases.setdefault(key,{"states":Counter(),"reaches":Counter(),"decides":Counter(),"occurs":Counter(),"events":0})
            o=evaluate(deepcopy(d),observer,evidence=False)
            x["states"][o["status"]]+=1
            x["events"]+=len(o.get("events",[]))
            c=o.get("coverage",{})
            x["reaches"].update(k for k,n in c.get("reached",{}).items() if n>0)
            x["decides"].update(k for k,n in c.get("decided",{}).items() if n>0)
            x["occurs"].update(c.get("decided",{}))
    assert set(purchases)==set(reference)
    actual={}
    for key,x in purchases.items():
        p,obs=key.split("/")
        n=totals[p]
        ref=reference[key]
        assert n==ref["documents"]
        assert x["states"]==ref["states"] and x["events"]==ref["events"]
        for k,v in ref["rows"].items():
            assert v==[x["reaches"][k],x["decides"][k],x["occurs"][k]],(key,k,v)
        assert all(k in ref["rows"] for k in set(x["reaches"]) | set(x["decides"]) | set(x["occurs"]))
        strict=sorted(k for k,v in x["decides"].items() if v>0 and 100*v<n)
        sensitivity=sorted(k for k,v in x["decides"].items() if 0<v<3)
        assert strict==ref["below_one_percent_positive"]
        assert sensitivity==ref["positive_below_3"]
        actual[key]={"documents":n,"statuses":dict(x["states"]),"events":x["events"],
                     "strict_positive_below_1pct":strict,"positive_below_3":sensitivity,
                     "last_legal":x["decides"].get("get.last-legal-index",0),
                     "decisions":dict(x["decides"])}
    return actual


def main():
    report=json.loads((D/"R1-MODEL-MEASUREMENTS.json").read_text(encoding="utf8"))
    raw=(D/"R1-FIXED-DECK.jsonl").read_text(encoding="utf8")
    fixed=[json.loads(line) for line in raw.splitlines()]
    actual=list(rare_controls())
    assert len(fixed)==len(actual)==121
    assert len({r["index"] for r in fixed})==len(fixed)
    assert raw=="".join(json.dumps(r,ensure_ascii=False,separators=(",",":"))+"\n" for r in actual)
    f=checked_counts(fixed,report["fixed_deck"])
    all_rows=0
    panel={}
    for seed in (19320261221,19320261222,19320261223):
        deck=list(population(seed,balanced=True,call_frontier=True))
        assert len(deck)==300 and len({r["index"] for r in deck})==300
        all_rows+=len(deck)
        p=checked_counts(deck,report["panels"][str(seed)])
        for k,v in p.items():
            assert all(f[k]["decisions"].get(row,0)>0 for row in v["positive_below_3"]),(seed,k,v)
        panel[str(seed)]={profile[0]:profile[1]["documents"] for profile in p.items()}
        for key in sorted(p):
            p[key].pop("decisions")
        panel[str(seed)]={"denominators":panel[str(seed)],"profiles":p}
    write={"random_documents":all_rows,"random_observer_starts":2*all_rows,"fixed_documents":len(fixed),
           "fixed_observer_starts":2*len(fixed),"strict_checks":"all agree","independent_recount":panel}
    (HERE/"DECK-RECOUNT.json").write_text(json.dumps(write,ensure_ascii=False,indent=2,sort_keys=True)+"\n",
                                         encoding="utf8",newline="\n")
    print("Recomputed all reported states, reaches, distinguishing rows, occurrences and strict <1% rows")
    print("three seed panels",all_rows,"documents",2*all_rows,"observer starts;",
          len(fixed),"fixed documents",2*len(fixed),"observer starts; no measured positive <3 misses")
    print("Profiles separated; paper models only")
if __name__=="__main__":
    main()
