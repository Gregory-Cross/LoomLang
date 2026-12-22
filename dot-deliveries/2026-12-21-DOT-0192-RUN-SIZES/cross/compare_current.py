"""Post-freeze blind-cross comparison. Do not compare proposed wire suffixes."""
from pathlib import Path
import json

p=Path(__file__).resolve().parent

def load(path):
    return json.loads(path.read_bytes())

def pair(d):
    return [d["W"],d["C"]]

for n in (4,6,8):
    for name, suffix in (("exact",""),("W-short","-W"),("C-short","-C")):
        label=f"H{n}{suffix}"
        a=load(p.parent/f"H{n}-{name}.json")
        x=load(p/(label+"-prior-wire.json"))
        q=x["prior_0185_paper_encoding"]
        r=a["author_private_prefix"]
        for k in ("bytes","bytes_by_kind","last_private_record","records","records_by_kind","sha256"):
            assert q[k]==r[k],(label,k)
        assert q["longest"][:2]==r["longest"][:2],label
        assert q["longest"][2]==r["longest"][2]["op"],label
        assert x["answer"]==a["result"] and x["status"]==a["status"],label
        assert x["debit"]==pair(a["debit"]) and x["available"]==pair(a["available"]),label
        assert x["paid"]==a["paid_steps"] and x["paid_by_kind"]==a["paid_by_kind"],label
        assert x["selected_commit_sample"]==[a["selected_sample"]["selected_debit"],pair(a["selected_sample"]["available"])],label
        assert x["call_suppliers_assigned"]==a["call_witness_assignments"],label
        assert x["activations"]==a["frames"]["activations"],label
        assert a["frames"]["same_path_max_depth"]==[x["frames"],*[
            x["unbounded_counterfactual_frames_at_def_activation"][k][0] for k in ("let-only","off")
        ]],label
        v=x["values"]
        m=a["values"]
        assert m["distinct_created_excluding_pinned"]==[v["formation_misses"].get(k,0) for k in ("N","T","C")]
        assert m["historical_name_hits"]==[v["formation_hits"].get(k,0) for k in ("N","T","C")]
        assert m["no_free_peak_by_kind"]==[v["distinct_if_no_free_including_seed"][k] for k in ("N","T","C")]
        assert m["owner_graph_peak_compounds"]==v["live_source_slots_peak_objects"]["compound"]
        assert m["oracle_last_use_peak_compounds"]==v["offline_last_observed_touch_peak_compounds"]
        assert m["max_holders_any"]["count"]==v["maximum_holders_of_one_value"][0]
        assert m["most_tuple_fields"]==v["maximum_arity_of_tuple"]
        print(label,"matches independent freeze: private bytes/hash/count/last/longest, semantics, all three frame policies, compound liveness")
print("Installed E3 bytes and the proposed observer suffix are not checked by this equality.")
