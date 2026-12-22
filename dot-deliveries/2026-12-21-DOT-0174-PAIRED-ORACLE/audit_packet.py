"""Independent exported-ledger audit; no load/import of paired_model or tested implementation."""
import collections
import hashlib
import json
from pathlib import Path
import sys

ABS={"state":"absent"}
def add(a,b): return [u+v for u,v in zip(a,b)]
def chomp(x,y): return [u-v for u,v in zip(x,y)]
def read(root,name): return json.loads((root/name).read_bytes())
def width(n): return len(bin(n)[2:])

def main(root):
    for ln in (root/"PRECOMPARISON.sha256").read_text().splitlines():
        h,f=ln.split()
        assert hashlib.sha256((root/f).read_bytes()).hexdigest()==h
    rs=read(root,"PREDICTIONS.json")["predictions"]
    assert len(rs)==102
    keys=collections.Counter(r["key"] for r in rs)
    assert len(keys)==51 and set(keys.values())=={2}
    outcomes=collections.Counter(); total_events=disallowed=0
    for j,r in enumerate(rs):
        s=r["start"]; assert len(s["events"])<=3
        other=rs[j^1]
        assert other["start"]==s and other["events"]==r["events"] and other["ordinary"]==r["ordinary"]
        assert r["observer"]!=other["observer"]
        avail=list(s["grant"]); use=[0,0]; prefix=[]; visits=collections.Counter()
        for i,e in enumerate(r["events"]):
            orig=s["events"][i]
            visits[orig["site"]]+=1
            a,b=(width(int(orig[t])) for t in ("left","right"))
            m=max(a,b)
            op=orig["op"]; p=width(2*(a+b+2))
            R=m+1 if op=="Add" else a
            w=a+b+4*p+R+2*m+2
            assert e["pre_attempt"]==avail and e["prior_committed"]==use
            assert e["event"]["site"]==orig["site"] and e["event"]["visit"]==visits[orig["site"]]
            assert e["prefix_before"]==[p["event_index"] for p in prefix]
            assert e["headers"]==[a,b] and e["quote"]["work"]==w
            steps=e["transitions"]; names=[t["phase"] for t in steps]
            for t in steps:
                assert add(add(t["held"],t["available"]),t["committed"])==s["grant"]
                assert min(t["held"]+t["available"]+t["committed"])>=0
            if avail[0]<w:
                disallowed+=1
                assert names==["quote_headers","check_work","width_only_refusal"]
                assert e["stop"]=="work" and not e["size_pass_reached"] and not e["payload_reads"]
                if op=="Add":
                    possible={a+1} if a==b and a>1 else {m,m+1}
                else:
                    lo,hi=((1,1) if a<b else ((1,max(1,a-1)) if a==b else ((1,a) if a==b+1 else (a-1,a))))
                    possible=set(range(lo,hi+1))
                assert e["possible_widths_under_work_refusal"]==sorted(possible)
                D={max(0,k-avail[1]) for k in possible}
                assert e["deficit_image"]==sorted(D) and e["construction_deficit_lower_bound"]==min(D)
                assert e["deficit_status"]==("sufficient" if D=={0} else "short" if 0 not in D else "undetermined")
                assert e["bound_expression"]["effective_C"]==avail[1] and not e["bound_expression"]["evaluated"]
                assert e["debit"]==[0,0] and e["result_committed"]==ABS
            else:
                # This independent audit evaluates the obtained payload only on a funded work path.
                x,y=map(int,(orig["left"],orig["right"]))
                z=x+y if op=="Add" else max(0,x-y); c=width(z)
                assert e["measured_construction"]==c and [x[0] for x in e["payload_reads"]]==[0,1]
                assert names.index("hold_work")<names.index("size_pass")<names.index("check_construction")
                if avail[1]<c:
                    assert e["stop"]=="construction" and names[-1]=="release"
                    assert e["construction_deficit"]==c-avail[1]
                    assert e["result_committed"]==e["result_staged"]==ABS and e["debit"]==[0,0]
                elif orig["interrupt"]:
                    assert e["stop"]=="controlled_host_interruption"
                    assert e["result_staged"]==z and e["result_committed"]==ABS
                    assert e["interruption_reservation"]==[w,c] and e["debit"]==[0,0]
                    assert names[-3:]==["sample_interruption","discard_staging","release"]
                else:
                    assert e["stop"]==ABS and e["result_committed"]==z and e["debit"]==[w,c]
                    avail=chomp(avail,[w,c]); use=add(use,[w,c])
                    prefix.append({"event_index":i,"site":orig["site"],"result":z,"debit":[w,c]})
            assert e["remaining"]==avail and steps[-1]["held"]==[0,0]
        t=r["events"][-1]; total_events+=len(r["events"])
        assert r["cumulative_committed"]==use and r["final_available"]==avail and r["prefix"]==prefix
        if r["observer"]=="ordinary":
            assert r["bought"]==ABS
            outcomes[t["operation"],t["stop"] if isinstance(t["stop"],str) else "returned"]+=1
        else:
            assert r["bought"]["debit"]==t["debit"] and r["bought"]["remaining"]==avail
        assert r["ordinary"]["public_actions"]==r["ordinary"]["later_readable_state"]==[]
    x=read(root,"CROSSWALK_AND_FIELDS.json")
    assert len(x["paper_to_model"])==49 and len(x["model_to_paper"])==51
    assert len({a["model_key"] for a in x["paper_to_model"]})==49
    assert {q["paper"] for q in x["paper_to_model"]}==({f"Add-{i:02d}" for i in range(1,22)}|{f"S{i:02d}" for i in range(1,29)})
    assert {q["model_key"] for q in x["model_to_paper"] if q["paper"] is None}=={"add-obtained:zero-aliased-cut","add-obtained:zero-aliased-paid"}
    for item in x["paper_to_model"]:
        r=next(r for r in rs if r["key"]==item["model_key"] and r["observer"]=="ordinary")
        assert item["grant"]==r["start"]["grant"] and item["events"]==r["start"]["events"]
    assert all((f["paper"]==f["model"])==(f["status"]=="MATCH") for f in x["field_checks"])
    assert x["field_differences"]==[f for f in x["field_checks"] if f["status"]=="DIFFERENCE"]
    assert len(x["not_established"])==28
    B=read(root,"BASELINE_INVENTORY.json")
    assert len(B["entries"])==94 and sum(r["status"]=="OBTAINED_METADATA_ONLY" for r in B["entries"])==66
    assert B["obtained_receipt_witness_count"]==70
    assert len(B["model_outside_baseline"])==36
    assert all(f["match"] for f in B["source_fixture_checks"])
    assert all(all(r.get("checks",{}).values()) for r in B["entries"])
    assert all(b["offset_as_asserted"]==a["offset_as_asserted"]+a["byte_length_as_asserted"] for a,b in zip(B["entries"],B["entries"][1:]))
    controls=read(root,"CONTROL_RESULTS.json")
    assert len(controls["mutations"])==6
    for f in controls["mutations"]:
        assert len(f["rows"])==102
        for lev,stat in f["per_observation"].items():
            present=[r for r in f["rows"] if lev in r["comparisons"]]
            diffs=[r for r in present if r["comparisons"][lev] is not None]
            assert stat["changed_count"]==len(diffs)
            assert stat["unchanged_count"]==len(present)-len(diffs)
            assert stat["not_applicable_count"]==102-len(present)
            if diffs:
                d=diffs[0]
                assert stat["first_differing"]=={"key":d["key"],"observer":d["observer"],"value":d["comparisons"][lev]}
            else: assert stat["first_differing"] is None
    print(f"PASS: {len(keys)} joined source-labelled starts, {len(rs)} observable runs, {total_events} event ledgers, {disallowed} guarded permission cuts, {len(x['field_checks'])} scoped field comparisons, 94 historical entries, 612 variant predictions.")
    print(sorted(outcomes.items()))

if __name__=="__main__": main(Path(sys.argv[1]) if len(sys.argv)>1 else Path("."))
