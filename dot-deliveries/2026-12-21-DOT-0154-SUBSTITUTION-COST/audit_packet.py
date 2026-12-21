#!/usr/bin/env python3
"""Replay durable packet records without importing the author models."""
from collections import Counter
from pathlib import Path
import argparse
import json


def replay(path):
    packet = json.loads(path.read_bytes())
    layouts = {l["label"]: l for l in packet["layouts"]}
    assert len(layouts) == 36 and len(packet["pairs"]) == 108
    counts = Counter()
    mins = {}
    all_budgets = 0
    for pair in packet["pairs"]:
        case = layouts[pair["label"]]
        full = pair["traces"]
        totals = []
        expected_budgets = {0}
        for i, trace in enumerate(full):
            shape = {(d, tuple(p)): (lo, hi, tag, payload)
                     for d, p, lo, hi, tag, payload, arity in case["checked_nodes"][i]}
            assert trace[0] == ["entry", 0, None, None, 0, 0, 0, 1, 1]
            assert trace[-1][:4] == ["return", 0, [], 12] and trace[-1][4:] == [0]*5
            spent = 0
            for name, d, p, offset, a, r, t, w, amount in trace:
                assert amount == a+r+t+w and min(a,r,t,w) >= 0
                if p is not None:
                    start, end, tag, payload = shape[d, tuple(p)]
                    assert offset == start < end <= len(case["sources"][i])
                    assert name == "return" or (
                        tag == "Arithmetic" and name in ["wrong_kind."+payload, "arithmetic."+payload]
                    ) or (name, tag) in [("literal","Literal"),("variable","Local_slot"),
                                         ("tuple","Tuple"),("call","Call")]
                spent += amount
                if spent:
                    expected_budgets.update((spent-1, spent, spent+1))
            totals.append(spent)
        assert totals == pair["totals"] and totals[1]-totals[0] == pair["inline_minus_original"]
        assert pair["r"] == len(case["inline_argument_root_paths"])
        assert totals[1]-totals[0] == (pair["r"]-1)*pair["argument_payment"]-pair["r"]-1
        counts["inline_cheaper" if totals[1]<totals[0] else "inline_dearer" if totals[1]>totals[0] else "equal_totals"] += 1
        assert [t[0] for t in pair["budget_trials"]] == sorted(expected_budgets)
        for budget, arm_a, arm_b, classes in pair["budget_trials"]:
            all_budgets += 1
            paid, seen = [], []
            for trace, arm in ((full[0],arm_a),(full[1],arm_b)):
                balance = budget
                for j,event in enumerate(trace):
                    if event[-1] > balance:
                        assert arm == ["stop", j, budget-balance, balance, 0]
                        seen.append((event,budget-balance))
                        paid.append(trace[:j])
                        break
                    balance -= event[-1]
                else:
                    assert arm == ["return",None,budget-balance,balance,None]
                    seen.append((None,budget-balance))
                    paid.append(trace)
            mr = seen[0] != seen[1]
            slim = [(None if e is None else (e[0], *e[4:]), u) for e,u in seen]
            ml = slim[0] != slim[1]
            assert ("raw_different" in classes) == mr
            assert ("no_locations_different" in classes) == ml
            assert ("location_only" in classes) == (mr and not ml)
            assert ("location_only_before_call_paid" in classes) == (
                mr and not ml and "call" not in [event[0] for event in paid[0]]
            )
            assert ("completion_split" in classes) == (arm_a[0] != arm_b[0])
            assert ("paid_trace_different" in classes) == (paid[0] != paid[1])
            for c in classes:
                counts[c] += 1
                mins[c] = min(mins.get(c,budget),budget)
    assert counts == packet["counts"]
    assert mins == {c:r["budget"] for c,r in packet["minimum_witnesses"].items()}
    assert all_budgets == packet["observed"]["paired_budgets"]
    assert all(m["detected"] and m["expected"] != m["observed"] for m in packet["mutations"])
    print(f"PASS: 36 layout pairs, 108 inputs, {all_budgets} paired budget rows, "
          f"{len(mins)} nonempty classes, five rejecting controls. "
          "Packet-only check; no evaluator import or native run.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("packet", type=Path)
    replay(parser.parse_args().packet)
