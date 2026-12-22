"""Independent replay/accounting for card 0187's fixed, bounded paper corpus."""
from collections import Counter
import hashlib
import json
import sys
from pathlib import Path

D = Path(__file__).resolve().parents[1] / "q0187" / "delivery"
sys.path.insert(0, str(D))
import generator
import model

OBS = ("ordinary", "linked-exact")

def stable(v):
    return (json.dumps(v, ensure_ascii=False, sort_keys=True, separators=(",",":")) + "\n").encode()

def bounds(doc):
    defs = doc["program"]["definitions"]
    def node_depth(sites, site, trail=()):
        assert site not in trail, (site,trail)
        op,*args = sites[site]
        if op in ("literal","local"):
            kids = []
        elif op in ("let","get"):
            kids = args
        elif op in ("call","prim"):
            kids = args[1]
        elif op == "tuple":
            kids = args[0]
        elif op in ("case","length"):
            kids = args[-1:]
        elif op == "case_of":
            kids = [args[0]] + [v[1] for v in args[2]] + ([] if args[3] is None else [args[3]])
        else:
            raise AssertionError(f"unrecognized corpus shape: {op}")
        return 1+max((node_depth(sites,s,trail+(site,)) for s in kids),default=0)
    pool = doc["pool"]
    def pool_entry_width(v):
        if type(v) is int:
            assert v >= 0
            return max(1,v.bit_length())
        if v[0] == "natural":
            assert len(v[2]) == v[1] and len(v[2]) > 0 and set(v[2]) <= {"0","1"}
            assert v[2][-1] == "1" or len(v[2]) == 1
            return v[1]
        return 0
    def pool_depth(k,trail=()):
        assert k not in trail
        v = pool[k]
        kids = [] if type(v) is int or v[0] == "natural" else [v[4]] if v[0] == "case" else v[1]
        return 1+max((pool_depth(v,trail+(k,)) for v in kids),default=0)
    return {
        "written_sites": sum(len(d["sites"]) for d in defs.values()),
        "written_depth": max(node_depth(d["sites"],s) for d in defs.values()
                             for s in ([d["root"]] if "root" in d else [r["body"] for r in d["rules"]])),
        "pool_entries": len(pool),
        "pool_depth": max((pool_depth(k) for k in pool),default=0),
        "pool_natural_bits": max(map(pool_entry_width,pool.values())),
    }

def baseline_controls(doc, o, l):
    for r in (o,l):
        assert r["status"] in {"classified","pre-entry"}, r
        if r["status"] == "pre-entry":
            assert not r["events"] and r["projection"] is None and r["paid"] == [0,0]
            continue
        paid = [0,0]
        count = 0
        observed_sites = set()
        for ev in r["events"]:
            site = tuple(ev["site"])
            assert site not in observed_sites, (site, ev)
            observed_sites.add(site)
            assert ev["available_before"] == [doc["grant"][n]-paid[i] for i,n in enumerate(("W","C"))]
            if ev.get("commit") is not None:
                count += 1
                assert count == ev["commit"]
                assert ev["debit"][0] >= 1
                paid = [paid[i]+ev["debit"][i] for i in range(2)]
                assert ev["available_after"] == [doc["grant"][n]-paid[i] for i,n in enumerate(("W","C"))]
            else:
                assert ev["debit"] == [0,0]
        assert paid == r["paid"] and [doc["grant"][n]-paid[i] for i,n in enumerate(("W","C"))] == r["final_available"]
    if o["status"] == l["status"] == "classified":
        p = l["projection"]
        assert {k:v for k,v in p.items() if k not in ("selected_debit","available")} == o["projection"]
        selected = [ev for ev in l["events"] if ev["site"] == doc["selection"] and ev.get("commit") is not None]
        assert len(selected) < 2
        expected = (selected[0]["debit"],selected[0]["available_after"]) if selected else ([0,0],l["final_available"])
        assert (p["selected_debit"],p["available"]) == expected

def public_key(r):
    return [r["status"], r["projection"], r.get("report")]

def private_key(r):
    return [r.get(k) for k in ("paid","outcome","events","structure","analysis_subject_cuts","pending_positions","grounds")]

def audit(seed, compare_artifact=False):
    balanced = seed in (generator.RELEASE,generator.RELEASE_RECHECK)
    docs = list(generator.population(seed,balanced=balanced,call_frontier=balanced))
    candidate = [json.loads(line) for line in (D/"CORPUS.jsonl").read_text().splitlines()] if compare_artifact else None
    if candidate is not None:
        assert len(candidate)==300
    assert len(docs) == 300 and [row["index"] for row in docs] == list(range(1,301))
    assert len({row["document"]["start"] for row in docs}) == 300
    assert sum("planted_expected" in row for row in docs) == (50 if balanced else 25)
    maxima = Counter()
    profiles = Counter()
    plants = Counter()
    altered_purchase = Counter()
    reaches, decisions = Counter(), Counter()
    mutation = {m:Counter() for m in range(1,21)}
    assert tuple(sorted(model.MUTANTS)) == tuple(mutation)
    pred = hashlib.sha256()
    for i,row in enumerate(docs,1):
        doc = row["document"]
        route = doc["context"]["descriptors"]["profile"]
        profiles[route] += 1
        for k,v in bounds(doc).items():
            maxima[k] = max(maxima[k], v)
        baseline = [model.evaluate(doc,o) for o in OBS]
        pred.update(stable({"index":i,"predictions":baseline}))
        baseline_controls(doc,*baseline)
        if candidate is not None:
            exported = candidate[i-1]
            assert {k:v for k,v in exported.items() if k!="expectations"} == row
            for reader,r in zip(OBS,baseline):
                actual=exported["expectations"][reader]
                fields=("status","outcome","report","cause","ground_count","paid","final_available","projection")
                expected = {k:r[k] for k in fields if k in r}
                expected["reached_events"] = len(r.get("events",[]))
                trace = [r.get(k) for k in ("outcome","events","structure","analysis_subject_cuts","pending_positions","grounds")]
                expected["private_logical_sha256"] = hashlib.sha256(stable(trace)).hexdigest()
                assert actual == expected, (i,reader)
        for r in baseline:
            cap = (len(r["events"]) + r["coverage"]["reached"].get("let",0)
                    + r["coverage"]["reached"].get("choice.analysis",0))
            maxima["runtime_reached_sites"] = max(maxima["runtime_reached_sites"],cap)
            for ev in r["events"]:
                maxima["runtime_logical_frames"] = max(maxima["runtime_logical_frames"],ev["logical_depth"])
        if "planted_expected" in row:
            cause = row["planted_expected"]
            plants[cause] += 1
            assert baseline[1]["report"]["cause"] == cause
            if cause in ("visit-zero","unknown-occurrence","structural-selection"):
                assert baseline[0]["status"] == "classified"
                altered_purchase["linked_only"] += 1
            else:
                assert baseline[0]["report"]["cause"] == cause
                altered_purchase["both"] += 1
        else:
            assert all(r["status"] == "classified" for r in baseline)
        reaches.update(set().union(*(r["coverage"]["reached"] for r in baseline)))
        decisions.update(set().union(*(r["coverage"]["decided"] for r in baseline)))
        for m in mutation:
            new = [model.evaluate(doc,o,mutant=m) for o in OBS]
            stats = mutation[m]
            if any(r["status"] not in ("classified","pre-entry") for r in new):
                stats["unclassified"] += 1
            ordinary = public_key(baseline[0]) != public_key(new[0])
            exact = public_key(baseline[1]) != public_key(new[1])
            paid = any(a.get("paid") != b.get("paid") for a,b in zip(baseline,new))
            private = any(private_key(a) != private_key(b) for a,b in zip(baseline,new))
            if ordinary: stats["ordinary"] += 1
            if exact: stats["linked"] += 1
            if paid: stats["paid"] += 1
            if private and not paid and not ordinary and not exact: stats["private_only"] += 1
            if ordinary or exact or private:
                stats["detected"] += 1
                if not stats["first"]:
                    stats["first"] = i
    assert maxima["written_sites"] <= 64 and maxima["written_depth"] <= 12
    assert maxima["pool_entries"] <= 16 and maxima["pool_depth"] <= 12 and maxima["pool_natural_bits"] <= 8
    assert maxima["runtime_logical_frames"] <= 12 and maxima["runtime_reached_sites"] <= 256
    m=json.loads((D/"MEASUREMENTS.json").read_text())["panels"]
    target=next(p for p in m.values() if p["seed"]==seed)
    for key,stats in mutation.items():
        assert stats["detected"] == target["variants"][str(key)]["any"]["count"], (seed,key,stats,target["variants"][str(key)])
        assert stats["first"] == target["variants"][str(key)]["any"]["first"], (seed,key,stats,target["variants"][str(key)])
    return {"document_count":len(docs),"maxima":maxima,"profiles":profiles,"plants":plants,
            "plant_purchases":altered_purchase,"document_sha256":hashlib.sha256(stable(docs)).hexdigest(),
            "independent_prediction_recipe_sha256":pred.hexdigest(),
            "misses_among_named_targets_in_model":{
                name:{"reached":reaches[name],"deciding":decisions[name]}
                for name in (*model.ROWS,*model.ADMISSION) if decisions[name] < 2},
            "mutation":mutation}

def audit_small_caps():
    bounds_seen=[]
    cap = model.Caps(sites=2, depth=2, frames=1, pool=2, bits=1, events=2)
    for mode in ("valid","one-fault"):
        docs=list(generator.capped_population(generator.RELEASE,12,mode,cap))
        assert len(docs)==12
        for row in docs:
            d=row["document"]
            b=bounds(d)
            assert b["written_sites"]<=2 and b["written_depth"]<=2
            assert b["pool_entries"]<=2 and b["pool_depth"]<=2 and b["pool_natural_bits"]<=1
            l=model.evaluate(d,"linked-exact",cap)
            assert l["status"]==("classified" if mode=="valid" else "pre-entry")
            bounds_seen.append(l["status"])
    return Counter(bounds_seen)

def audit_shrinks():
    delivered=json.loads((D/"SHRINKS.json").read_text())
    assert [row["mutant"] for row in delivered] == [5, 9, 20]
    out={}
    for row in delivered:
        scores=[]
        shape=[]
        m=row["mutant"]
        for stage in row["stages"]:
            d=stage["document"]
            size=bounds(d)["written_sites"]
            assert size==stage["written_sites"] and (not shape or size<shape[-1])
            shape.append(size)
            both=[]
            for v in (0,m):
                o,l = [model.evaluate(d,w,mutant=v) for w in OBS]
                both.append(l)
                scores.append([public_key(o),public_key(l),l["paid"]])
            a,b=both
            if m==5:
                assert a["outcome"]["axis"]==b["outcome"]["axis"]=="work"
                assert a["projection"]["selected_debit"]==[1,0] and b["projection"]["selected_debit"]==[0,0]
                assert a["events"][-1]["row"]=="local.read" and b["events"][-1]["row"]=="case.form"
            elif m==9:
                assert a["events"][-1]["requested"]==[3,2] and b["events"][-1]["requested"]==[7,2]
                assert a["projection"]["result"] == b["projection"]["result"] and a["paid"][0]+4==b["paid"][0]
            else:
                assert a["projection"]==b["projection"] and a["paid"]==b["paid"]
                observed=[[s[1][1] for s in r["structure"] if s[0]=="analysis.outside"] for r in both]
                assert observed==[[["tag"]],[["payload","tag"]]]
        assert all(scores[i:i+2]==scores[:2] for i in range(0,len(scores),2))
        assert a==row["final_reference"] and b==row["final_variant"]
        out[m]={"sizes":shape,"same_original_observations_throughout":True}
    return out

if __name__ == "__main__":
    result={str(s):audit(s,s==generator.RELEASE) for s in
            (generator.SEED,generator.RECHECK,generator.RELEASE,generator.RELEASE_RECHECK)}
    result["hand_shrinks"] = audit_shrinks()
    result["small_caps"] = audit_small_caps()
    print(json.dumps(result,sort_keys=True,indent=2))
