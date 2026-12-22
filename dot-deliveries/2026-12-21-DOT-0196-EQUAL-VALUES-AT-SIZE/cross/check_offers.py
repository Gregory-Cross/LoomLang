"""Cross-check the separately generated eight full offers without sharing evaluator code."""
import argparse
import hashlib
import json
from pathlib import Path
from full_content import Oracle, read_offer, shaped, write_json


def normalize_name(v):
    return ["pool",*v[1:]] if v and v[0]=="catalogue-label" else v


def normalize_result(v):
    if type(v) is int:
        return {"nat":v}
    if "tuple" in v:
        return {"tuple":[normalize_result(x) for x in v["tuple"]]}
    return {"case":[v["choice"],v["count"],v["ordinal"],normalize_result(v["payload"])]}


def one(p, near):
    given_path=near/"logical-records"/p.name
    assert given_path.is_file() and given_path.stat().st_size<2_000_000
    giv=json.loads(given_path.read_bytes())
    runner=Oracle(read_offer(p))
    own=runner.run()
    by_name={name:value for value,name in runner.store.entries}
    recorded=[]
    for a,b in (("commits","committed_steps"),("event_count","reached_priced_events"),
        ("paid","paid"),("available","available_final"),("interned_count","logical_hits"),
        ("misses","logical_misses"),("logical_live_peak_including_pins","peak_modeled_distinct_live"),
        ("open_calls_peak","peak_definition_frames")):
        assert own[a]==giv[b], (p.name,a,own[a],giv[b])
        recorded.append(a)
    assert own["linked"]==[giv["linked_exact_sample"][k] for k in ("selected_debit","available")]
    assert len(own["events"])==len(giv["price_records"])
    checks=0; positions=0; held=0; contents=0
    for a,b in zip(own["events"],giv["price_records"]):
        for k0,k1 in (("site","site"),("kind","row"),("activation","activation"),("prior_commits","prefix_before"),
            ("requested","request"),("available_before","available_before"),("available_after","available_after"),
            ("event_debit","committed_debit")):
            assert a[k0]==b[k1],(p.name,a["site"],k0,a[k0],b[k1])
        assert a["occurrence"][2]==b["visit"]
        if "commit" in a["terminal"]:
            c=a["terminal"]["commit"]
            assert c["ordinal"]==b["paid_ordinal"] and b["terminal"]=="commit"
            assert c["name"]==normalize_name(b["result_name"]), (p.name,a["site"],c,b["result_name"])
            assert (c.get("interned")==b.get("interned")), (p.name,a["site"],c,b.get("interned"))
            if "interned" in c:
                value=by_name[tuple(c["name"])]
                assert shaped(value)==normalize_result(b["content"]), (p.name,a["site"],value,b["content"])
                if value[0]=="C":
                    assert [value[1],value[2]]==b["resolved_choice"] and value[3]==b["ordinal"]
                contents+=1
                if c["interned"]:
                    assert c["live_before"]==b["hit_had_live_value"]
                # length stages a scalar; its input is not an outgoing key slot.
                assert len(c["child_names"]) == b["construction_slots"], (
                    p.name,a["site"],len(c["child_names"]),b["construction_slots"])
        else:
            assert a["terminal"]==b["terminal"], (p.name,a["site"],a["terminal"],b["terminal"])
        assert [v["name"] for v in a["operands"]]==[normalize_name(v) for v in b["operand_names"]]
        if a["check"]:
            assert [a["check"]["kind"]]==b["passed_checks"]
            checks+=1
        if "stop" in a["terminal"]:
            assert a["released_full_hold"]==b["released_hold"]
            held+=1
        positions+=len(a["operands"])
    if own["outcome"]=="return":
        assert giv["phase"]=="return"
        assert own["terminal"]["value"]==normalize_result(giv["ordinary_projection_model"]["result_content"])
    else:
        assert giv["phase"]=="scheduled-hold" and own["terminal"]==giv["stop"]
    return {"offer":p.name,"source_sha256":hashlib.sha256(p.read_bytes()).hexdigest(),
            "paid":own["paid"],"steps":own["commits"],"reached":own["event_count"],
            "hits":own["interned_count"],"misses":own["misses"],
            "peak_distinct_live_under_pinned_graph_model":own["logical_live_peak_including_pins"],
            "peak_open_calls":own["open_calls_peak"],"terminal":own["outcome"],"linked":own["linked"],
            "metrics_compared":recorded,"individual_checks":checks,"ordered_operand_positions":positions,
            "formation_contents":contents,
            "exact_stop_fields_and_release":held}


def main():
    p=argparse.ArgumentParser()
    p.add_argument("near",type=Path)
    p.add_argument("--result",type=Path)
    a=p.parse_args()
    docs=sorted((a.near/"programs").glob("*.json"))
    assert len(docs)==8
    rows=[one(p,a.near) for p in docs]
    out={"offers":rows,"total_paid":sum(x["steps"] for x in rows),"total_reached":sum(x["reached"] for x in rows),
         "total_check_objects":sum(x["individual_checks"] for x in rows),
         "total_ordered_operand_positions":sum(x["ordered_operand_positions"] for x in rows),
         "total_formation_contents":sum(x["formation_contents"] for x in rows),
         "scope":"same source-subset logical fields and pinned-closure liveness; no native or complete private bytes"}
    if a.result:
        a.result.write_text(write_json(out),encoding="utf-8")
    print("Independent exact full-content cross-check:",len(rows),"offers,",out["total_reached"],"reached priced events,",
          out["total_paid"],"commits,",out["total_ordered_operand_positions"],"ordered operand positions,",
          out["total_formation_contents"],"exact formation results.")


if __name__=="__main__":
    main()
