"""Verify the delivered 0193 model against independent controls and old data.

Does not execute any legacy input .py file; all original records compared as
JSON data. The policy code under test is the new authored delivery/model.py.
"""
from argparse import ArgumentParser
from collections import Counter
from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
R1 = HERE.parent
HIST = "dot-deliveries/2026-12-21-DOT-0187-RANDOM-PROGRAMS/CORPUS.jsonl"
OBS = ("ordinary","linked-exact")


def load_model():
    sys.path.insert(0,str(R1))
    import model
    assert Path(model.__file__).resolve().parent == R1
    return model


def empty(x):
    return x.get("events",[]) == []


def compare(capcase, run, observer):
    exp = capcase["expected"]
    checks=[]
    def same(label,actual,expected):
        if actual != expected:
            checks.append([label,actual,expected])
    same("status",run["status"],exp["status"])
    if run["status"] != exp["status"]:
        return checks
    if run["status"] != "classified":
        if "reason" in exp:
            same("reason",run.get("reason"),exp["reason"])
        same("projection",run.get("projection"),None)
        same("events empty",empty(run),True)
        return checks
    same("paid",run.get("paid"),exp["paid"])
    same("available",run.get("final_available"),exp["final_available"])
    p={"public_actions":[],"later_readable_state":{},**exp["ordinary"]}
    if observer=="linked-exact":
        p.update(exp["linked_fields"])
    same("projection",run["projection"],p)
    e = run["events"][-1]
    if "paid_prefix_before" in exp:
        same("prior committed prefix",e["prefix_before"],exp["paid_prefix_before"])
    for key in ("row","requested","deficits","fragments"):
        if key in exp:
            same(key,e.get(key),exp[key])
    if "event_sites" in exp:
        same("events' site+visit", [v["site"] for v in run["events"]],exp["event_sites"])
    for key in ("origins","contributions"):
        if key in exp:
            same("quote_evidence."+key,e.get("quote_evidence",{}).get(key),exp[key])
    for key in exp.get("event_forbidden_members",[]):
        same(key+" absence",key in e,False)
    for key,want in exp.get("event",{}).items():
        same("event."+key,e.get(key),want)
    return checks


def shape_checks(model):
    deck=[json.loads(s) for s in (HERE/"FROZEN-CASES.jsonl").read_text(encoding="utf8").splitlines()]
    failures=[]
    inherited=Counter()
    open_token=Counter()
    statuses=Counter()
    selected=[]
    for case in deck:
        for observer in OBS:
            result=model.evaluate(deepcopy(case["doc"]),observer,caps=model.Caps(**case.get("caps",{})))
            row={"id":case["id"],"observer":observer}
            statuses[result["status"]]+=1
            dif=compare(case,result,observer)
            if dif:
                failures.append({**row,"differences":dif})
            if "inherited_check_hypothesis" in case:
                inherited["checked"]+=1
                if result.get("events") and result["events"][-1]["fragments"]==case["inherited_check_hypothesis"]:
                    inherited["matches"]+=1
            if "work_only_check_question" in case:
                open_token[result.get("events",[{}])[-1].get("fragments",["absent","absent"])[1]]+=1
            if observer=="linked-exact" and case["id"] in ("D0-pay","D0-short","D0-hold","C1-pay","GetInsideNonea","GetOutsideNonea","GetLasta"):
                selected.append({"id":case["id"],"projection":result.get("projection"),
                                 "last_event":result.get("events",[None])[-1]})
    return {"frozen_cases":len(deck),"observer_starts":len(deck)*len(OBS),"status_counts":dict(statuses),
            "failures":failures,"borrowed_get_and_length_check_counts":dict(inherited),
            "unbound_e3_binary_check_not_a_verdict":dict(open_token),"selected_examples":selected}


def small_bound_controls(model):
    # Post-discovery controls: per-label size and aggregate *root-path* visits
    # are different guard decisions. These contain no more than four references.
    from freeze_cases import document, A
    outcomes={}
    for fields,rooted,label,expected in (
        (3,False,"size-at-limit-unrooted","classified"),
        (4,False,"size-above-limit-unrooted","catalogue expanded-content budget"),
        (3,True,"root-path-budget-separate","study root-walk budget"),
    ):
        d=document(label,A,{"z":0,"t":["tuple",["z"]*fields]},
                   {"p":["literal","z"]},"p",grant=(2,0),offered="t" if rooted else "z")
        for i,pool in enumerate((d["pool"],dict(reversed(list(d["pool"].items())))),1):
            q=deepcopy(d)
            q["pool"]=pool
            r=model.evaluate(q,"ordinary",caps=model.Caps(pool=2,events=2))
            observed=r.get("reason",r["status"])
            assert observed==expected,(label,i,observed,expected)
            outcomes[f"{label}-{i}"]=observed
    return outcomes


def historical(model, inputs):
    path=inputs/HIST
    rows=[json.loads(x) for x in path.read_text(encoding="utf8").splitlines()]
    assert len(rows)==300
    dif=[]
    privacy=[]
    profile=Counter()
    wrong=Counter()
    reverted=Counter()
    vals=["status","outcome","report","cause","ground_count","paid","final_available","projection"]
    for item in rows:
        d=item["document"]
        descend=d["context"]["descriptors"]["profile"]
        profile[descend]+=1
        got={}
        for obs in OBS:
            baseline=item["expectations"][obs]
            r=model.evaluate(deepcopy(d),obs)
            got[obs]=r
            keys=set(vals) & (set(r)|set(baseline))
            delta=[i for i in sorted(keys) if r.get(i)!=baseline.get(i)]
            if delta:
                dif.append({"index":item["index"],"observer":obs,"fields":delta})
            vals_private=[r.get(k) for k in ("outcome","events","structure","analysis_subject_cuts","pending_positions","grounds")]
            # Independent byte calculation following 0187/study.py's JSON digest convention.
            raw=(json.dumps(vals_private,ensure_ascii=False,separators=(",",":"),sort_keys=True)+"\n").encode("utf8")
            digest=sha256(raw).hexdigest()
            if digest!=baseline["private_logical_sha256"]:
                privacy.append([item["index"],obs,descend])
                old_events=deepcopy(vals_private[1])
                switched=[]
                for event in old_events:
                    row=event.get("row")
                    is_repair=(descend=="b8-pair" and row in ("divmod.wrong-kind","compare.wrong-kind")) or (
                               descend in ("a3a-pair","a3b-pair") and row in ("get.wrong-kind","get.tuple-natural","length.wrong-kind"))
                    if is_repair and "WorkCheck" in event["fragments"]:
                        event["fragments"]=["PairCheck" if item=="WorkCheck" else item for item in event["fragments"]]
                        if event["phase"]=="WorkCheck":
                            event["phase"]="PairCheck"
                        switched.append(row)
                assert switched
                vals_private[1]=old_events
                rev=(json.dumps(vals_private,ensure_ascii=False,separators=(",",":"),sort_keys=True)+"\n").encode("utf8")
                assert sha256(rev).hexdigest()==baseline["private_logical_sha256"],(item["index"],obs,switched)
                reverted.update(switched)
        if descend=="b8-pair":
            for e in got["linked-exact"].get("events",[]):
                if e.get("row") in ("divmod.wrong-kind","compare.wrong-kind"):
                    wrong[e["phase"]]+=1
    return {"cases":len(rows),"observer_starts":len(rows)*len(OBS),"profiles":dict(profile),
            "public_or_accounting_differences":dif,"private_digest_differences_after_r1":len(privacy),
            "private_difference_profiles":dict(Counter(x[2] for x in privacy)),"old_digest_recovered_from_row_token_only":dict(reverted),
            "B8_wrong_kind_linked_phases":dict(wrong),"old_corpus_sha256":sha256(path.read_bytes()).hexdigest()}


def main():
    p=ArgumentParser()
    p.add_argument("inputs",type=Path)
    a=p.parse_args()
    m=load_model()
    small=shape_checks(m)
    hist=historical(m,a.inputs)
    bounds=small_bound_controls(m)
    out={"model_sha256":sha256((R1/"model.py").read_bytes()).hexdigest(),"frozen":small,"release":hist,"small_post_discovery_bounds":bounds}
    (HERE/"COMPARE-RESULTS.json").write_text(json.dumps(out,ensure_ascii=False,indent=2,sort_keys=True)+"\n",encoding="utf8",newline="\n")
    print("Independent model controls", json.dumps({k:x for k,x in small.items() if k!="selected_examples"},sort_keys=True))
    print("Independent historical comparison",json.dumps(hist,sort_keys=True))
    print("Small post-discovery bounds",json.dumps(bounds,sort_keys=True))
    if small["failures"] or hist["public_or_accounting_differences"]:
        raise SystemExit(1)


if __name__=="__main__":
    main()
