"""Export the frozen 300-document corpus, replay it, and score synthetic variants."""
import argparse
from collections import Counter
import hashlib
import json
from math import sqrt
from pathlib import Path
import random
from generator import BALANCED,BALANCED_RECHECK,RELEASE,RELEASE_RECHECK,OBSERVERS,SEED,RECHECK,population,capped_population
from controls import htests,grant_matrix,extra_admission,shrink
from model import ADMISSION,ROWS,Caps,evaluate,MUTANTS,HEAVY

ARTIFACTS = ("CORPUS.jsonl","MEASUREMENTS.json","CONTROLS.json","SHRINKS.json")


def jsonbytes(value,sort=False):
    return (json.dumps(value,ensure_ascii=False,separators=(",",":"),sort_keys=sort)+"\n").encode("utf-8")


def digest(value):
    return hashlib.sha256(jsonbytes(value,True)).hexdigest()


def obs(r):
    keys=("status","outcome","report","cause","ground_count","paid","final_available","projection")
    return {**{k:r[k] for k in keys if k in r},
            "reached_events":len(r.get("events",[])),
            "private_logical_sha256":digest(private(r))}


def pub(r):
    return (r["status"],r.get("projection"),r.get("report"),r.get("ground_count"),r.get("cause"))


def sample(r):
    p=r.get("projection")
    return (p.get("selected_debit"),p.get("available")) if p else None


def private(r):
    return (r.get("outcome"),r.get("events"),r.get("structure"),
            r.get("analysis_subject_cuts"),r.get("pending_positions"),r.get("grounds"))


def check_invariants(doc,o,l):
    if l["status"]=="classified" and o["status"]=="classified":
        assert l["paid"]==o["paid"],doc["start"]
        assert {k:v for k,v in l["projection"].items() if k not in ("selected_debit","available")}==o["projection"],doc["start"]
        grant=doc["grant"]
        for r in (o,l):
            e=r["events"]
            expected=[sum(row["debit"][j] for row in e) for j in (0,1)]
            assert r["paid"]==expected
            assert all(r["paid"][i]+r["final_available"][i]==grant[k] for i,k in enumerate(("W","C")))
            assert all(min(row["debit"])>=0 for row in e)
            assert all(row["debit"]==[0,0] or "commit" in row for row in e)
            assert all(("commit" in row) or i==len(e)-1 for i,row in enumerate(e))
            assert [row["commit"] for row in e if "commit" in row]==list(range(1,sum("commit" in row for row in e)+1))
            for row in e:
                if "commit" in row:
                    assert "Commit" in row["fragments"] and "FullHold" in row["fragments"]
                if row["phase"]=="WorkCheck" and "construction_deficit_image" in row:
                    assert "SizePass" not in row["fragments"]
        selected=[e for e in l["events"] if e["site"]==doc["selection"] and "commit" in e]
        assert len(selected)<=1
        if selected:
            assert sample(l)==(selected[0]["debit"],selected[0]["available_after"])
        else:
            assert sample(l)==([0,0],l["final_available"])
    for result in o,l:
        if result["status"]=="pre-entry":
            assert result["paid"]==[0,0] and result["events"]==[] and result["projection"] is None


def wilson(hits,total):
    # Descriptive, conditional on independence; the frozen stratification is not iid.
    z=1.959963984540054
    p=hits/total
    v=1+z*z/total
    m=(p+z*z/(2*total))/v
    w=z*sqrt(p*(1-p)/total+z*z/(4*total*total))/v
    return [round(max(0,m-w),6),round(min(1,m+w),6)]


def first_stats(hits,n,seed):
    first=hits[0] if hits else None
    positions=[]
    for s in range(30):
        order=list(range(1,n+1))
        random.Random(seed+77+s).shuffle(order)
        present=set(hits)
        if hits:
            positions.append(next(i for i,x in enumerate(order,1) if x in present))
    p=sorted(positions)
    return {"first":first,"right_censored_after":None if first else n,
            "reordering_30_min_median_max":None if not p else [p[0],(p[14]+p[15])/2,p[-1]],
            "count":len(hits),"binomial_wilson95_descriptive":wilson(len(hits),n)}


def panel(seed,balanced=False, export=False,call_frontier=False):
    sd={o:Counter() for o in OBSERVERS}
    mode=Counter()
    rd={o:Counter() for o in OBSERVERS}
    de={o:Counter() for o in OBSERVERS}
    occurrences={o:Counter() for o in OBSERVERS}
    decisions={o:Counter() for o in OBSERVERS}
    ends={o:Counter() for o in OBSERVERS}
    records=[]
    hits={m:{k:[] for k in ("ordinary","linked_projection","sample","paid","private","either_projection_or_paid","any")} for m in MUTANTS}
    docs=list(population(seed,balanced=balanced,call_frontier=call_frontier))
    for row in docs:
        d,j=row["document"],row["index"]
        evaluations={o:evaluate(d,o) for o in OBSERVERS}
        check_invariants(d,*evaluations.values())
        mode[row["grant_mode"]]+=1
        for o,r in evaluations.items():
            assert r["status"] in ("classified","pre-entry"),(j,o,r)
            sd[o][r["status"]]+=1
            ends[o][r.get("outcome",{}).get("kind",r["status"])]+=1
            c=r["coverage"]
            rd[o].update(c["reached"].keys())
            de[o].update(c["decided"].keys())
            occurrences[o].update(c["reached"])
            decisions[o].update(c["decided"])
        if export:
            records.append({**row,"expectations":{o:obs(r) for o,r in evaluations.items()}})
        reference,linked=evaluations.values()
        if all(r["status"]!="classified" for r in evaluations.values()):
            continue
        for m in MUTANTS:
            e,b=evaluate(d,"ordinary",mutant=m),evaluate(d,"linked-exact",mutant=m)
            ch={"ordinary":pub(reference)!=pub(e),"linked_projection":pub(linked)!=pub(b),
                "sample":sample(linked)!=sample(b),
                "paid":any(x.get("paid")!=y.get("paid") for x,y in ((reference,e),(linked,b))),
                "private":any(private(x)!=private(y) for x,y in ((reference,e),(linked,b)))}
            ch["either_projection_or_paid"]=any(ch[k] for k in ("ordinary","linked_projection","paid"))
            ch["any"]=ch["either_projection_or_paid"] or ch["private"]
            for k,yes in ch.items():
                if yes:
                    hits[m][k].append(j)
    measured={str(m):{"name":name,"weight":2 if m in HEAVY else 1,
                     **{k:first_stats(indexes,len(docs),seed+100*m) for k,indexes in hits[m].items()}}
              for m,name in MUTANTS.items()}
    cov={o:{row:{"reached_documents":rd[o][row],"deciding_documents":de[o][row],
                 "reaches":occurrences[o][row],"decisions":decisions[o][row]}
            for row in ROWS+ADMISSION} for o in OBSERVERS}
    def detection(k):
        return sum(measured[str(m)]["weight"] for m in MUTANTS if hits[m][k])
    return {
        "seed":seed,"balanced":balanced,"documents":len(docs),"observer_status":sd,"outcomes":ends,
        "grant_modes":dict(mode),"coverage":cov,"variants":measured,
        "weighted_detection":{"all":sum(v["weight"] for v in measured.values()),
                              "ordinary":detection("ordinary"),"linked_projection":detection("linked_projection"),
                              "projection_or_paid":detection("either_projection_or_paid"),"any":detection("any")},
    },records


def produce():
    panels={}
    records=None
    for name,s,b in (("steering",SEED,False),("steering_replay",RECHECK,False),
                     ("release",RELEASE,True),("release_replay",RELEASE_RECHECK,True)):
        panels[name], r = panel(s,b,name=="release",name.startswith("release"))
        if name=="release":
            records=r
    assert records is not None and len(records)==300
    linked=panels["release"]["coverage"]["linked-exact"]
    first_short=[k for k,v in linked.items() if v["deciding_documents"]<2]
    expected_excluded=["live-operand-analysis"]
    assert first_short==expected_excluded,first_short
    assert set(panels["release"]["observer_status"]["linked-exact"].values())=={250,50}
    controls={"hand_anchors":htests(),"frontiers":grant_matrix(),"admission_only":extra_admission()}
    # Capped valid and one-fault modes must still supply 12 accepted study rows
    # below the normal profile envelope, rather than silently dropping trials.
    for m in ("valid","one-fault"):
        small = Caps(sites=2,depth=2,frames=1,pool=2,bits=1,events=2)
        x=list(capped_population(BALANCED,12,m,small))
        assert len(x)==12
        controls["custom_caps_"+m]=[{"shape":r["stratum"],"status":evaluate(r["document"],"linked-exact",small)["status"]} for r in x]
    return dict(zip(ARTIFACTS,(
        b"".join(jsonbytes(r) for r in records),
        jsonbytes({"panels":panels,"release_linked_below_2":first_short},True),
        jsonbytes(controls,True),jsonbytes(shrink(),True))))


def main():
    p=argparse.ArgumentParser(description=__doc__)
    s=p.add_subparsers(dest="command",required=True)
    run=s.add_parser("run")
    run.add_argument("--output",type=Path,default=Path("."))
    verify=s.add_parser("verify")
    verify.add_argument("--input",type=Path,default=Path("."))
    export=s.add_parser("export",help="write one M2-offer-shaped source document or its logical predictions to stdout")
    export.add_argument("index",type=int)
    export.add_argument("--corpus",type=Path,default=Path("CORPUS.jsonl"))
    export.add_argument("--answers",action="store_true")
    export.add_argument("--trace",choices=OBSERVERS)
    generate=s.add_parser("generate",help="custom seed and capped valid/one-ground study rows")
    generate.add_argument("--seed",type=int,default=BALANCED)
    generate.add_argument("--count",type=int,default=12)
    generate.add_argument("--mode",choices=("valid","one-fault"),default="valid")
    for name,num in vars(Caps()).items():
        generate.add_argument("--"+name,type=int,default=num)
    args=p.parse_args()
    if args.command=="generate":
        caps=Caps(**{k:getattr(args,k) for k in vars(Caps())})
        for row in capped_population(args.seed,args.count,args.mode,caps):
            print(jsonbytes({**row,"expectations":{o:obs(evaluate(row["document"],o,caps)) for o in OBSERVERS}}).decode(),end="")
        return
    if args.command=="export":
        if not 1<=args.index<=300:
            p.error("index must be from 1 to 300")
        with args.corpus.open(encoding="utf-8") as f:
            row=next(r for r in map(json.loads,f) if r["index"]==args.index)
        which=(evaluate(row["document"],args.trace) if args.trace else row["expectations"]
               if args.answers else row["document"])
        print(jsonbytes(which).decode(),end="")
        return
    data=produce()
    folder=args.output if args.command=="run" else args.input
    for name,raw in data.items():
        if args.command=="run":
            (folder/name).write_bytes(raw)
        else:
            assert (folder/name).read_bytes()==raw, "mismatch: "+name
        print(f'{name}: {len(raw)} bytes, sha256 {hashlib.sha256(raw).hexdigest()}')
    print("Verified deterministic results" if args.command=="verify" else "Produced results, source-level logical study only")

if __name__=="__main__":
    main()
