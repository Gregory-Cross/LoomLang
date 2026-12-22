"""Reproduce evaluator desk comparisons against exactly 62+38 sealed offers."""
import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
from evaluator import evaluate, line


NONE = ["option", 0, []]
LESS = ["order", 0, []]
ZERO_RESULT = [["order", 1, []], 2]
# Expected payload groups read from the literal operands, selected bodies
# and E3-b actions, not from any older trace. Absent indices aren't in scope.
GAP_VALUES = {1: 8, 2: 6, 3: 1, 10: 2, 11: 0, 12: LESS, 14: LESS,
              21: 0, 22: 0, 33: 1, 38: 0, 45: [0], 46: [[]]}
MIXED = {
    "BareArg": ("Return", NONE, [4, 0], [[1, 0], [1, 0]]),
    "BareField": ("Return", [NONE], [5, 2], [[3, 2], [0, 0]]),
    "BarePayload": ("Return", ["a", 0, NONE], [5, 2], [[3, 2], [0, 0]]),
    "CallShort": ("WorkCheck", None, [2, 0], [[0, 0], [0, 0]]),
    "Direct": ("B14", None, None, None),
    "Entry": ("WorkCheck", None, [0, 0], [[0, 0], [0, 0]]),
    "Fail": ("Unmatched", None, [3, 0], [[1, 0], [0, 0]]),
    "G28": ("Return", ["a", 0, ["a", 1, 2]], [9, 4], [[3, 2], [11, 6]]),
    "G28C": ("ConstructionCheck", None, [6, 2], [[0, 0], [3, 1]]),
    "G28W": ("WorkCheck", None, [6, 2], [[0, 0], [2, 2]]),
    "G28WC": ("WorkCheck", None, [6, 2], [[0, 0], [2, 1]]),
    "Literal": ("WorkCheck", None, [1, 0], [[0, 0], [0, 0]]),
    "Local": ("WorkCheck", None, [1, 0], [[0, 0], [0, 0]]),
    "MixA": ("Return", LESS, [56, 4], [[28, 2], [0, 0]]),
    "MixB": ("Return", 8, [43, 6], [[32, 4], [0, 0]]),
    "NoAnalysis": ("PreEntry", None, None, None),
    "NoRules": ("PreEntry", None, None, None),
    "ThroughLet": ("B14", None, None, None),
    "ZeroNew": ("Return", ZERO_RESULT, [108, 9], [[6, 3], [0, 0]]),
    "ZeroSeed": ("Return", ZERO_RESULT, [108, 9], [[6, 3], [0, 0]]),
}


def check_special(stem, a):
    b = a["paid"]
    if stem in {"ZeroNew", "ZeroSeed"}:
        sub = [x for x in b if x["form"] == "sub"]
        wanted = ["formed", 1] if stem == "ZeroNew" else ["canonical", "natural-zero"]
        assert sub[0]["result_id"] == sub[1]["result_id"] == wanted
        assert not sub[0]["interned"] if stem == "ZeroNew" else sub[0]["interned"]
        assert sub[1]["interned"]
        assert a["result_id"] == ["formed", 4 if stem == "ZeroNew" else 3]
    if stem in {"Gap01", "Gap06", "Gap07", "Gap17", "Gap18", "Gap38", "Gap41", "Gap42"}:
        assert [x["visit"] for x in b if x["occurrence"] == "n1"] == [1, 2]
    if stem == "Gap11":
        assert b[-2]["assignments"] == [2, 3]
        assert b[-2]["current_operands"][0]["name"] == b[-2]["current_operands"][1]["name"]
    if stem in {"MixA", "Gap12", "Gap14"}:
        wanted = [1, 0] if stem == "MixA" else []
        assert b[-1]["compare_scanned_bit_positions"] == wanted
    if stem == "MixB":
        sel = [r for r in a["structural"] if r["kind"] == "analysis-select"][0]
        assert sel["route"] == "arm" and sel["written_position"] == 0
        assert sel["subject_origin"]["site"] == "d.n1"
    if stem in {"Gap21", "Gap22"}:
        assert b[-1]["slot_read"] == (2 if stem == "Gap21" else 0)
    if stem == "BareArg":
        arg = b[-2]["current_operands"][0]
        assert arg["origin"]["kind"] == "Q-CaseNone" and arg["supplier"] == 2
        assert b[-2]["assignments"] == [2]
    if stem in {"BareField", "BarePayload"}:
        assert b[-1]["current_operands"][0]["origin"]["kind"] == "Q-CaseNone"
        assert b[-1]["current_operands"][0]["contribution"] == 1
    if stem == "CallShort":
        assert a["terminal"]["assignments"] == [2]
        assert a["structural"][-1]["status"] == "unreached"
    if stem == "Fail":
        assert a["terminal"]["arguments"] == [0] and a["terminal"]["held"] == []
    if stem in {"G28C", "G28W", "G28WC"}:
        assert a["terminal"]["deficits"] == {"G28C": [0, 1], "G28W": [1, 0],
                                              "G28WC": [1, 1]}[stem]
        assert a["terminal"]["holds"] == []
    if stem in {"NoAnalysis", "NoRules"}:
        g, = a["grounds"]
        assert g["cause"] == "missing-operation-row" and g["operation"] == (
            "analysis" if stem == "NoAnalysis" else "rule-selection")
    if stem in {"Direct", "ThroughLet"}:
        assert a["model_exit"] == 2 and a["paid"] == []


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--inputs", type=Path, default=Path("../inputs/compiler/m2/editions/E3"))
    p.add_argument("--traces", type=Path)
    opt = p.parse_args()
    e = opt.inputs
    trials = json.loads((e / "byte-cases.json").read_bytes())
    stats = Counter()
    traces = []
    for v in trials["reports"]:
        name = v["offer"]["start"]
        a = evaluate(v["offer"], v["observer"])
        assert a["preentry_line"] == v["expected_line"], (name, a)
        assert a["model_exit"] == v["exit"]
        assert a["paid"] == [] and a["sample"] is None
        stats["exact report lines"] += 1
        traces.append({"class": "proposed-byte-report", "start": name, "observer": v["observer"], "model": a})
        if v["observer"] == "linked-exact":
            ctrl = evaluate(v["offer"], "ordinary")
            assert ctrl["phase"] == "Return" and ctrl["sample"] is None, (name, ctrl)
            stats["ordinary selection controls"] += 1
    for v in trials["interruptions"]:
        name = v["offer"]["start"]
        a = evaluate(v["offer"], v["observer"])
        t = a["terminal"]
        assert a["host_projection_line"] == v["expected_projection_line"], (name, a)
        assert t["stop"] == v["terminal_stop"]
        assert t["terminal_keys"] == v["terminal_keys"]
        assert t["released"] == v["full_hold_released"]
        assert sum(r["kind"] == "rule-selection" for r in a["structural"]) == v["rule_selection_lines"]
        assert t["outstanding_final"] == [0, 0] and not a["cuts"]
        if t["stop"]["after"] == "before-quote":
            assert t["requested"] is None and t["attempted_debit"] is None
            assert not (t["debit_attempted"] or t["logical_steps"] or t["holds"] or t["assignments"])
        stats["exact interrupted projection lines + stop fields"] += 1
        traces.append({"class": "proposed-byte-interruption", "start": name,
                       "observer": v["observer"], "model": a})
    names = sorted(list((e / "gaps").glob("*.json")) + list((e / "mixed").glob("*.json")))
    assert len(names) == 62
    for path in names:
        raw = path.read_bytes()
        offer = json.loads(raw)
        a = evaluate(raw)
        s = path.stem
        if path.parent.name == "mixed":
            expected = MIXED[s]
        else:
            g = int(s[3:])
            w, c = offer["grant"]["W"], offer["grant"]["C"]
            # E3-f: funded starts; all gap purchases spend the grant. With
            # one or two operand reads after entry, rest is the final charge.
            draft = [[w - (2 if g in {33, 34, 35, 36, 37, 45, 46} else 3), c], [0, 0]]
            if g in {10, 11}:
                draft = [[1, 0], [1, 0]]
            expected = "Return", GAP_VALUES.get(g, NONE), [w, c], draft
        observed = tuple(a.get(k) for k in ("phase", "value", "committed_pair", "sample"))
        assert observed == expected, (s, observed, expected)
        check_special(s, a)
        ordinary = evaluate(raw, "ordinary")
        assert ordinary["phase"] == a["phase"] and ordinary.get("sample") is None
        assert ordinary.get("paid") == a["paid"]
        assert ordinary.get("value") == a.get("value")
        stats["gap/mixed both observers"] += 1
        stats["gap/mixed outcome " + a["phase"]] += 1
        traces.append({"class": "source-derived-desk", "offer": path.parent.name + "/" + path.name,
                       "sha256": sha256(raw).hexdigest(), "start": s, "observer": "linked-exact", "model": a})
    print("E3 desk comparison only. No native, ordinary stream, or complete private stream comparison.")
    for k in sorted(stats):
        print(k, stats[k])
    if opt.traces:
        opt.traces.write_bytes("".join(line(t) for t in traces).encode("utf-8"))


if __name__ == "__main__":
    main()
