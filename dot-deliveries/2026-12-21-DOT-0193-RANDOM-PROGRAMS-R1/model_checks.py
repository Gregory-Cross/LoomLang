"""R1 source-model checks. Does not execute the original delivery or an image."""
import argparse
from collections import Counter, defaultdict
from copy import deepcopy
import hashlib
import itertools
import json
from pathlib import Path
import random
import sys

from generator import (A, B, B8, Build, I, L, OBSERVERS, Op, P, PROFILES,
                       R1_SEEDS, T, _ready_cut, make, population, rare_controls, runner_deck)
from model import ADMISSION, Caps, ROWS, evaluate


def write(p,value):
    p.write_text(json.dumps(value,ensure_ascii=False,sort_keys=True,indent=2)+"\n",encoding="utf-8",newline="\n")


def digest(x):
    return hashlib.sha256((json.dumps(x,ensure_ascii=False,separators=(",",":"),sort_keys=True)+"\n").encode("utf-8")).hexdigest()


def corrected_check(profile,row):
    """Independent back-mapping for the old evidence hash, not an oracle."""
    return ((profile == B8 and row in {"compare.wrong-kind","divmod.wrong-kind"})
            or (profile in (A,B) and row in {"get.tuple-natural","get.wrong-kind","length.wrong-kind"}))


def private(rec,profile,inherit=False):
    events=rec.get("events")
    if inherit and events:
        events=deepcopy(events)
        for event in events:
            if corrected_check(profile,event.get("row")) and "WorkCheck" in event["fragments"]:
                event["fragments"][event["fragments"].index("WorkCheck")]="PairCheck"
                if event["phase"]=="WorkCheck":
                    event["phase"]="PairCheck"
    return (rec.get("outcome"),events,rec.get("structure"),rec.get("analysis_subject_cuts"),
            rec.get("pending_positions"),rec.get("grounds"))


PUBLIC = ("status","outcome","report","cause","ground_count","paid","final_available","projection")


def assert_accounting(d,results):
    O,X=(results[o] for o in OBSERVERS)
    if O["status"]==X["status"]=="classified":
        assert O["paid"]==X["paid"]
        assert O["projection"]=={k:v for k,v in X["projection"].items() if k not in ("selected_debit","available")}
    for o,r in results.items():
        if r["status"] == "pre-entry":
            assert r["events"]==[] and r["projection"] is None
        elif r["status"] == "classified":
            committed=[e for e in r["events"] if "commit" in e]
            assert [e["commit"] for e in committed] == list(range(1,len(committed)+1))
            assert [sum(e["debit"][i] for e in committed) for i in (0,1)]==r["paid"]
            assert [r["paid"][i]+r["final_available"][i] for i in (0,1)]==[d["grant"][k] for k in ("W","C")]
            if o=="linked-exact":
                chosen=[e for e in committed if e["site"]==d["selection"]]
                p=r["projection"]
                assert len(chosen)<=1
                if chosen:
                    assert (p["selected_debit"],p["available"])==(chosen[0]["debit"],chosen[0]["available_after"])
                else:
                    assert (p["selected_debit"],p["available"])==([0,0],r["final_available"])


def old_replay(p):
    n=0
    clear=0
    counts=Counter()
    changes=[]
    docs=set()
    for line in p.read_text(encoding="utf-8").splitlines():
        q=json.loads(line)
        d=q["document"]
        profile=d["context"]["descriptors"]["profile"]
        r={o:evaluate(d,o) for o in OBSERVERS}
        assert_accounting(d,r)
        docs.add(d["start"])
        for o in OBSERVERS:
            n+=1
            orig=q["expectations"][o]
            res=r[o]
            assert {k:orig[k] for k in PUBLIC if k in orig} == {k:res[k] for k in PUBLIC if k in res}, (d["start"],o)
            assert orig["reached_events"] == len(res["events"]), (d["start"],o)
            raw=digest(private(res,profile))
            if raw != orig["private_logical_sha256"]:
                seen=[e["row"] for e in res["events"] if corrected_check(profile,e.get("row")) and "WorkCheck" in e["fragments"]]
                assert seen and digest(private(res,profile,inherit=True))==orig["private_logical_sha256"],(d["start"],o,seen)
                changed={"document":q["index"],"observer":o,"profile":profile,"rows":seen,
                         "current_sha256":raw,"original_sha256":orig["private_logical_sha256"]}
                changes.append(changed)
                counts.update(seen)
            else:
                clear+=1
    assert len(docs)==300 and n==600
    return {"documents":len(docs),"observer_predictions":n,"public_and_accounting_matches":n,
            "private_byte_digest_matches_unmodified":clear,
            "private_tag_changes_only":len(changes),"changed_documents":len({c["document"] for c in changes}),
            "changed_event_rows_per_purchase":dict(counts),"changed":changes}


def profile_coverage(rows):
    totals=Counter()
    states=defaultdict(Counter)
    reach=defaultdict(Counter)
    decided=defaultdict(Counter)
    occurrences=defaultdict(Counter)
    rare_hits=defaultdict(list)
    events=Counter()
    failures=defaultdict(list)
    for q in rows:
        d=q["document"]
        p=d["context"]["descriptors"]["profile"]
        totals[p]+=1
        rs={o:evaluate(d,o,evidence=False) for o in OBSERVERS}
        assert_accounting(d,rs)
        for o,r in rs.items():
            k=p+"/"+o
            states[k][r["status"]]+=1
            events[k]+=len(r.get("events",()))
            if r["status"].endswith("-unclassified"):
                failures[k].append([q["index"],r.get("reason")])
            rc=r.get("coverage",{})
            reach[k].update(z for z,h in rc.get("reached",{}).items() if h)
            decided[k].update(z for z,h in rc.get("decided",{}).items() if h)
            occurrences[k].update(rc.get("decided",{}))
            for z,h in rc.get("decided",{}).items():
                if z.startswith("get.") and h:
                    rare_hits[k].append([q["index"],q["stratum"],z])
    out={}
    rows_known=sorted(set(ROWS+ADMISSION).union(*(r.keys() for r in decided.values())))
    for p,n in sorted(totals.items()):
        for o in OBSERVERS:
            k=p+"/"+o
            out[k]={"documents":n,"states":dict(states[k]),"events":events[k],"unclassified":failures[k],
                    "below_one_percent_positive":[z for z in rows_known if 0<100*decided[k][z]<n],
                    "positive_below_3":[z for z in rows_known if 0<decided[k][z]<3],
                    "zero_deciding_rows":[z for z in rows_known if decided[k][z]==0],
                    "get_index_records":rare_hits[k],
                    "rows":{z:[reach[k][z],decided[k][z],occurrences[k][z]] for z in rows_known}}
    return out


def run_fragment_matrix():
    rng=random.Random(19350002)
    rows=[]
    def probe(doc,row,kind):
        profile=doc["context"]["descriptors"]["profile"]
        for cut in (False,True):
            d=deepcopy(doc)
            if cut:
                assert _ready_cut(d,row,Caps())
            observed=evaluate(d,"linked-exact")
            hit=[e for e in observed["events"] if e.get("row")==row]
            assert len(hit)==1,(row,profile)
            e,=hit
            assert e["fragments"][:2]==["Quote",kind],(profile,row,e)
            if cut:
                assert e["phase"]==kind and e["debit"]==[0,0] and "Commit" not in e["fragments"]
                assert "FullHold" not in e["fragments"] and "Stage" not in e["fragments"]
                if kind=="WorkCheck":
                    assert e["deficits"]==[1,0]
            else:
                assert e["phase"]=="Commit" and e["fragments"][-3:]==["FullHold","Stage","Commit"]
            rows.append({"profile":profile,"row":row,"cut_one_work":cut,
                         "stage":e["phase"],"fragments":e["fragments"],"debit":e["debit"],"deficits":e["deficits"]})
    for profile in (A,B):
        for label,row,kind in (
            ("get-in","get.tuple-natural","WorkCheck"),("get-out","get.tuple-natural","WorkCheck"),
            ("get-wrong","get.wrong-kind","WorkCheck"),("length-wrong","length.wrong-kind","WorkCheck"),
            ("length-good","length.tuple","PairCheck"),("let","tuple.form","PairCheck"),
            ("compare-equal-width","compare.same-width","PairCheck"),("case-nested","case.form","PairCheck"),
        ):
            d=make(label,rng,1)
            d["context"]["descriptors"]["profile"]=profile
            # Separate the nested case so this row is reached exactly once.
            if label=="case-nested":
                from generator import K
                d=Build(profile,1,1).finish(K("A",0,I))
            probe(d,row,kind)
        for row,expr in (("top.entry",I),("literal.read",L(3)),("local.read",I)):
            probe(Build(profile,1,1).finish(expr),row,"WorkCheck")
        probe(make("call-order",rng,1),"call.ordinary","WorkCheck")
    for op in ("compare","divmod"):
        g=Build(B8,1,0)
        d=g.finish(Op(op,P(g.reserved[0]),I))
        probe(d,op+".wrong-kind","WorkCheck")
    for label,row in (("b8-short","divmod.short"),("b8-zero","divmod.zero")):
        probe(make(label,rng,1),row,"PairCheck")
    for profile,shape,row in ((A,"add","add.natural"),(A,"sub","sub.natural"),(B8,"b8-funded","divmod.funded")):
        doc=make(shape,rng,1)
        doc["context"]["descriptors"]["profile"]=profile
        for cap in (None,"W","C"):
            d=deepcopy(doc)
            if cap:
                assert _ready_cut(d,row,Caps(),c_cut=cap=="C")
            e=[e for e in evaluate(d,"linked-exact")["events"] if e.get("row")==row][0]
            assert e["fragments"][:2]==["Quote","WorkCheck"]
            assert ("SizePass" in e["fragments"]) == (cap!="W")
            assert e["phase"]=={None:"Commit","W":"WorkCheck","C":"ConstructionCheck"}[cap]
            if cap=="C":
                assert e["fragments"][-1]=="ReleaseWork"
            rows.append({"profile":profile,"row":row,"cut_axis":cap,"stage":e["phase"],
                         "fragments":e["fragments"],"debit":e["debit"],"deficits":e["deficits"]})
    return rows


def depth_and_size():
    def doc(pool,entry):
        d=Build(A,1,1).finish(I)
        d["pool"]=dict(pool)
        d["admissions"]["H0"]=entry
        return d
    serial=[]
    # Execute every root-first, child-first, and mixed key order; both tuple
    # and choice wrappers exercise the memo. Repeated tuple slots affect path
    # count but must not increase structural height.
    for mid in (["tuple",["a","a"]],["case","A",2,0,"a"]):
        pool={"a":2,"b":mid,"c":["tuple",["b"]]}
        for k in itertools.permutations(pool):
            d=doc([(u,pool[u]) for u in k],"c")
            for cap in (2,3):
                r=evaluate(d,"ordinary",Caps(depth=cap))
                exp="classified" if cap==3 else "bounded-unclassified"
                assert r["status"]==exp,(k,cap,r)
                serial.append({"wrapper":mid[0],"order":k,"cap":cap,"status":r["status"]})
    # An unrooted cycle is still invalid. A depth bound does not replace cycle detection.
    for order in (("a","b","c"),("c","b","a")):
        pool={"a":7,"b":["tuple",["c"]],"c":["tuple",["b"]]}
        d=doc([(u,pool[u]) for u in order],"a")
        out=evaluate(d,"ordinary")
        assert out["status"]=="domain-unclassified" and "cycle" in out["reason"]
        serial.append({"unrooted_cycle_order":order,"status":out["status"],"reason":out["reason"]})
    # Expansions are checked even off root, before structural tuple hashing:
    # in this fixture 1 -> 4 -> 13 -> 40 unfolded nodes, limit = 8*4 = 32.
    pool={"a":7,"b":["tuple",["a"]*3],"c":["tuple",["b"]*3],"d":["tuple",["c"]*3]}
    for order in (tuple(pool),tuple(reversed(pool))):
        d=doc([(q,pool[q]) for q in order],"a")
        ev=evaluate(d,"ordinary",Caps(depth=8,events=4,pool=8))
        assert ev["status"]=="bounded-unclassified" and "expanded-content" in ev["reason"]
        serial.append({"unrooted_expansion_order":order,"limit":32,"size":40,"status":ev["status"],"reason":ev["reason"]})
    # Admission reports retain unshared paths even when values and subtree
    # height are cached. Two slots give two distinct path-predicate grounds.
    pool={"a":2,"b":["case","A",3,0,"a"],"c":["tuple",["b","b"]]}
    d=doc(pool.items(),"c")
    out=evaluate(d,"ordinary")
    assert out["status"]=="tool-model" and out["ground_count"]==2
    assert all(g["cause"]=="choice-descriptor-outside-program" and g["path"]==["c","b"] for g in out["grounds"])
    serial.append({"repeated_path_ground_count":2})

    d=Build(B8,1,0).finish(Op("compare",I,I))
    # With no source root for either constant, merely listing catalogue labels
    # cannot justify installing them. The option.none root suffices for both.
    roots=list(d["builtin_pool"])
    for rs,label,expected in (
            (roots,"both-reserved","classified"),
            (roots[1:],"nested-empty-only","classified"),
            (roots[:1],"missing-none","domain-unclassified"),
            ([],"neither-rooted","domain-unclassified")):
        variant=deepcopy(d);variant["builtin_pool"]=rs
        ev=evaluate(variant,"ordinary")
        assert ev["status"]==expected
        serial.append({"B8_roots":label,"status":ev["status"],"reason":ev.get("reason")})
    return serial


def slot_control(controls):
    series=[]
    for row in controls:
        label=row["stratum"]
        if ":get-3-" not in label:
            continue
        d=row["document"]
        old=evaluate(d,"ordinary")
        mutant=evaluate(d,"ordinary",mutant=21)
        assert old["paid"]==mutant["paid"]
        i=int(label[-1])
        target=i==2
        assert (old["projection"]!=mutant["projection"])==target
        if target:
            assert old["projection"]["result"]==4
        series.append({"label":label,"last":target,"reference":old["projection"]["result"],
                       "variant":mutant["projection"]["result"],"paid":old["paid"]})
    assert len(series)==8 and sum(p["last"] for p in series)==2
    return series


def main():
    p=argparse.ArgumentParser()
    p.add_argument("corpus",type=Path)
    p.add_argument("out",type=Path)
    args=p.parse_args()
    args.out.mkdir(exist_ok=True)
    old=old_replay(args.corpus)
    write(args.out/"R1-PRIOR-REPLAY.json",old)
    controls=list(rare_controls())
    assert len(controls)==121
    for profile in PROFILES:
        assert list(rare_controls(profile))==[x for x in controls if x["document"]["context"]["descriptors"]["profile"]==profile]
        a=list(runner_deck(193,32,profile))
        assert len(a)==32 and all(x["document"]["context"]["descriptors"]["profile"]==profile for x in a)
        assert a==list(runner_deck(193,32,profile))
    st={"fragment_controls":run_fragment_matrix(),"memo_controls":depth_and_size(),
        "last_legal_controls":slot_control(controls)}
    write(args.out/"R1-MODEL-CONTROLS.json",st)
    with (args.out/"R1-FIXED-DECK.jsonl").open("w",encoding="utf-8",newline="\n") as out:
        for c in controls:
            print(json.dumps(c,ensure_ascii=False,separators=(",",":")),file=out)
    panels={}
    for seed in R1_SEEDS:
        prog=list(population(seed,balanced=True,call_frontier=True))
        assert len(prog)==300
        panels[str(seed)]=profile_coverage(prog)
    fixed=profile_coverage(controls)
    initial=json.loads(Path(__file__).with_name("R1-FIXED-INITIAL.json").read_text())
    stable_hash=hashlib.sha256(json.dumps(panels,sort_keys=True,separators=(",",":")).encode()).hexdigest()
    assert stable_hash==initial["unchanged_seed_panel_sha256"]
    original_fixed=profile_coverage(controls[:initial["initial_fixed_documents"]])
    for k,v in original_fixed.items():
        h=initial["fixed_initial"][k]
        assert v["documents"]==h["fixed_documents"]
        assert v["zero_deciding_rows"]==h["zero_deciding_rows"]
        assert sorted({z for pane in panels.values() for z in pane[k]["positive_below_3"]
                       if z in v["zero_deciding_rows"]})==h["rare_positive_not_fixed"]
    misses={k:{z for pane in panels.values() for z in pane[k]["positive_below_3"] if fixed[k]["rows"].get(z,[0,0])[1]==0}
            for k in fixed}
    assert not any(misses.values()),misses
    write(args.out/"R1-MODEL-MEASUREMENTS.json",
          {"units":"rows are [documents reached, documents decided, occurrence decisions]",
           "python":sys.version.split()[0],"panels":panels,"fixed_deck":fixed})
    print(json.dumps({"python":sys.version.split()[0],"old":{k:v for k,v in old.items() if k!="changed"},
                     "fragment_controls":len(st["fragment_controls"]),"memo_controls":len(st["memo_controls"]),
                     "last_legal_controls":len(st["last_legal_controls"]), "fixed_controls":len(controls),
                     "seed_counts":{s:sum(r["documents"] for k,r in panel.items() if k.endswith("/ordinary"))
                                    for s,panel in panels.items()}},indent=2))
if __name__=="__main__":
    main()
