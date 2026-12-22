"""Compare sealed summary data (not traces or executions of source programs)."""
import json
from pathlib import Path
import sys

D = Path(__file__).resolve().parent
B = Path(sys.argv[1]) / "dot-deliveries/2026-12-21-DOT-0185-CHEAPER-RANK"
MODES = {"exact": "", "W-short": "-W", "C-short": "-C"}
EXPECTED = {4: (2, 2365, (6430,743), 3128, 5), 6: (4, 36192, (74186,8688), 47417, 5),
            8: (8, 1384669, (2522590,370420), 1858633, 55)}
SHAPE = {4: [(2364,"s0018",1), (2355,"s0009",3)],
         6: [(36191,"s0018",1),(36182,"s0009",15)], 8: [(1384668,"I",1),(1384659,"9",105)]}

def read(p):
    return json.loads(p.read_bytes())

def pair(o):
    return o["W"], o["C"]

for t in (4,6,8):
    for our_mode, check_mode in MODES.items():
        a = read(D / f"H{t}-{our_mode}.json")
        b = read(D / "cross" / f"H{t}{check_mode}.json")
        private = a["author_private_prefix"]
        assert a["status"] == b["status"] and a["result"] == b["answer"]
        assert a["paid_steps"] == b["paid"] and private["records"] == b["private_records"]
        assert pair(a["debit"]) == tuple(b["debit"])
        assert pair(a["available"]) == tuple(b["available"])
        assert a["paid_by_kind"] == b["paid_by_kind"]
        assert a["frames"]["same_path_max_depth"][0] == b["frames"]
        for observer,z in a["observer"].items():
            assert z["records"] == private["records"] + 1
            assert sum(z["records_by_kind"].values()) == z["records"]
            assert sum(z["bytes_by_kind"].values()) == z["bytes"]
            # Cross interpreter's second envelope differs, but tracks the same source kinds.
            target = {k:v for k,v in b["logical_sizes"][observer]["records_by_kind"].items() if k!="projection"}
            # Generic independent envelope counts terminal refusals under a
            # separate kind. Prior-0185 encoding keeps the priced operation.
            if "refusal" in target:
                op = a["first_stop"]["op"]
                target[op] = target.get(op,0)+target.pop("refusal")
            assert private["records_by_kind"] == target
        v, w = a["values"], b["values"]
        assert v["historical_name_hits"] == [w["formation_hits"].get(k,0) for k in ("N","T","C")]
        assert v["distinct_created_excluding_pinned"] == [w["formation_misses"].get(k,0) for k in ("N","T","C")]
        assert v["no_free_peak_by_kind"] == [w["distinct_if_no_free_including_seed"][k] for k in ("N","T","C")]
        assert v["owner_graph_peak_by_kind"] == [w["live_source_slots_peak_objects"][k] for k in ("N","T","C")]
        assert v["owner_graph_peak_all"] == w["live_source_slots_peak_objects"]["all"]
        assert v["oracle_last_use_peak_compounds"] == w["offline_last_observed_touch_peak_compounds"]
        assert v["max_holders_any"]["count"] == w["maximum_holders_of_one_value"][0]
        assert v["max_holders_any"]["value"]["name"] == w["maximum_holders_of_one_value"][1]
        assert v["max_loaded_or_evaluated_natural"] == w["largest_reached_natural_including_catalogue"]
        assert v["most_tuple_fields"] == w["maximum_arity_of_tuple"]
        assert v["longest_printed_value_name"][:2] == w["largest_compact_logical_name"]
        for k,m,h,re in zip(v["formations_all"], v["distinct_created_excluding_pinned"],
                            v["hits_already_held"], v["hits_with_no_live_backing"], strict=True):
            assert k == m+h+re
        if our_mode == "exact":
            assert (a["result"], a["paid_steps"], pair(a["debit"]), private["records"],
                    a["frames"]["same_path_max_depth"][0]) == EXPECTED[t]
            dec = a["observer"]["linked-exact"]["deciles"]
            assert len(dec)==10 and all(o["records"] == ((i+1)*(private["records"]+1)+9)//10 for i,o in enumerate(dec))
            assert all(o["bytes"] < f["bytes"] for o,f in zip(dec,dec[1:]))
            assert dec[:-1] == a["observer"]["ordinary"]["deciles"][:-1]
        else:
            q, s = a["first_stop"], b["first_stop"]
            assert (q["site"],q["visit"],q["axis"],q["depth"],q["op"],q["activation"],tuple(q["quote"])) == (
                s["site"],s["visit"],s["axis"],s["depth"],s["operation"],s["activation"],tuple(s["request"]))
            assert pair(q["before"]) == tuple(s["before"])
            assert q["deficit"] == s["deficit"]
            assert (a["paid_steps"],q["site"][1],q["visit"]) == SHAPE[t][our_mode == "C-short"]
        # When present, exact same-schema private counts replay separately.
        lw_path = D / "cross" / f"H{t}{check_mode}-prior-wire.json"
        if lw_path.is_file() and lw_path.stat().st_size:
            ref = read(lw_path)["prior_0185_paper_encoding"]
            for field in ("bytes","records","bytes_by_kind","records_by_kind","sha256","last_private_record"):
                assert private[field] == ref[field], (t,our_mode,field)
            assert (private["longest"][0], private["longest"][1], private["longest"][2]["op"]) == tuple(ref["longest"])
            for point in a["observer"]["ordinary"]["deciles"] or []:
                if str(point["records"]) in (ref["tenth_bytes_by_record"] or {}):
                    assert point["bytes"] == ref["tenth_bytes_by_record"][str(point["records"])]
            wires = " + same-format private SHA, bytes, longest, last row and any deciles"
        else:
            wires = " (same-format byte replay not supplied for this case)"
        print(f"H{t} {our_mode}: independent logical counts, stop, size/holder metrics agree{wires}")
r=read(B / "preferred/RESULTS.json")
a=read(D / "H8-exact.json")
p=a["author_private_prefix"]
assert (p["bytes"],p["records"],p["sha256"]) == (r["compact_model_bytes"],r["modeled_records"],r["modeled_event_stream_sha256"])
assert p["bytes_by_kind"] == r["compact_model_bytes_by_kind"]
assert p["records_by_kind"] == r["records_by_kind"]
for x in r["author_cut_checks"]:
    a = read(D / f"H8-{x['axis']}-short.json")
    assert a["first_stop"] == x["stop"]
    assert a["paid_steps"] == x["paid_steps"]
print("H8 prior sealed totals, full event hash, histograms and both refusal objects agree.")
