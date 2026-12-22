"""Independent 0195 controls. No inherited source or native code executes."""
from collections import Counter
import argparse
import json
from pathlib import Path
import random

from ordered import B14, attempt


# Hand-expanded from CASES-MATCH's pools, programs and start grants.
# N denotes an inspected non-match; U denotes WorkCheck's unreached selection.
E = ["tuple", []]
C01 = ["case", "ch0", 2, 1, 2]
C11 = ["case", "ch1", 2, 1, 2]
C00 = ["case", "ch0", 2, 0, E]
C10 = ["case", "ch1", 2, 0, 5]
LEGACY = {
    1: ("return", 5, "0", 2), 2: ("return", 5, "1", 5),
    3: ("return", 5, "0", 5), 4: ("return", 5, "1", C11),
    5: ("return", 5, "2", C00), 6: ("return", 5, "2", 2),
    7: ("return", 6, "0", 2), 8: ("return", 6, "1", C10),
    9: ("return", 6, "2", 5), 10: ("return", 5, "0", 5),
    11: ("return", 5, "1", 2), 12: ("unmatched", 3, "N", ("d1", [C01])),
    13: ("return", 5, "0", 2), 14: ("unmatched", 4, "N", ("d1", [C01, 5])),
    15: ("return", 6, "0", 5),
    16: ("unmatched", 3, "N", ("d1", [["case", "ch0", 2, 1, C11]])),
    17: ("return", 5, "0", 5), 18: ("unmatched", 3, "N", ("d1", [C00])),
    19: ("unmatched", 3, "N", ("d1", [2])),
    20: ("unmatched", 5, "0N", ("d2", [C01])),
    21: ("return", 7, "00", 2), 22: ("return", 8, "00", 5),
    23: ("unmatched", 3, "N", ("d1", [C01])),
    24: ("return", 8, "00", 5), 25: ("unmatched", 4, "N", ("d1", [C01])),
    26: ("return", 9, "001", 2), 27: ("return", 7, "01", C11),
    28: ("stop", 2, "U", ("d0", "n2", 1, 1)),
    29: ("stop", 1, "", ("d0", "n3", 1, 1)),
    30: ("stop", 2, "U", ("d0", "n2", 1, 1)),
    31: ("stop", 4, "2", ("d0", "n0", 1, 1)),
    32: ("stop", 5, "2", ("d0", "n0", 1, 1)),
    33: ("stop", 5, "00", ("d1", "n1", 2, 3)),
    34: ("stop", 1, "", ("d0", "n5", 1, 1)),
    35: ("stop", 2, "", ("d0", "n5", 1, 1)),
    36: ("stop", 4, "0U", ("d1", "n0", 1, 2)),
    37: ("preentry", None, "", ["empty-rule-definition", "definition", "d1"]),
    38: ("preentry", None, "", ["duplicate-pattern-variable", "head", "d1", 0, 2, 0]),
    39: ("preentry", None, "", ["undeclared-pattern-choice", "head", "d1", 0, 1, 0]),
    40: ("preentry", None, "", ["pattern-alternative-out-of-range", "head", "d1", 0, 1, 0]),
    41: ("preentry", None, "", ["rule-head-arity", "head", "d1", 0]),
    42: ("preentry", None, "", ["unadmitted-handle", "handle", "h0"]),
    43: ("preentry", None, "", ["missing-required-grant", "export", "b"]),
}


def expect_events(out, offer):
    """Cross-cutting trace obligations, independent of B14's evaluator."""
    paid = 0
    activation = 1
    commit_rows = {}
    visits = Counter()
    used_witnesses = set()
    first_refusal = False
    expected_matchers = 0
    for j, row in enumerate(out["events"]):
        if row["kind"] == "matcher":
            assert j and out["events"][j-1]["kind"] == "call"
            assert row["point"] == out["events"][j-1]["point"]
            expected_matchers -= 1
            if row["phase"] == "unreached":
                assert first_refusal and j + 1 == len(out["events"])
                assert "inspections" not in row and "first_rule" not in row
            else:
                assert not first_refusal
                assert row["call_commit"] == paid
                assert row["activation"] == activation
                assert row["arguments"] == [x[1:] for x in out["events"][j-1]["positions"]]
                if row["phase"] == "unmatched":
                    assert j + 1 == len(out["events"])
            continue
        assert not first_refusal
        loc = tuple(row["point"][:2])
        visits[loc] += 1
        assert row["point"][2] == visits[loc]
        assert 1 <= row["activation"] <= activation
        assert row["paid_prefix"] == paid
        assert row["before"] == [offer["grant"]["W"]-paid, 0]
        assert row["request"] == [1, 0]
        if row["kind"] == "call":
            f = offer["program"]["definitions"][row["callee"]]
            assert len(row["positions"]) == len(f["parameters"])
            expected_matchers += ("rules" in f)
            for i, (idx, ref, producer) in enumerate(row["positions"], 1):
                assert idx == i and producer in commit_rows and producer not in used_witnesses
                assert commit_rows[producer]["kind"] in ("local", "literal", "call")
                used_witnesses.add(producer)
        if row["before"][0]:
            paid += 1
            assert row["ordinal"] == paid and row["after"] == [offer["grant"]["W"]-paid, 0]
            assert row["fragments"] == ["Quote", "WorkCheck", "Hold", "Stage", "Commit"]
            assert row["debit"] == [1, 0]
            commit_rows[paid] = row
            if row["kind"] == "call":
                activation += 1
                assert row["new_activation"] == activation
        else:
            first_refusal = True
            assert row["before"] == row["after"] == [0, 0]
            assert row["fragments"] == ["Quote", "WorkCheck"]
            assert row["deficit"] == [1, 0] and "ordinal" not in row
    assert paid == out["paid"][0] and expected_matchers == 0


def matcher_digit(r):
    if r["phase"] == "unreached":
        return "U"
    return "N" if r["first_rule"] is None else str(r["first_rule"])


def legacy_panel(path):
    offers = {o["start"]: o for o in json.loads(path.read_text())}
    assert set(offers) == {f"G{i:02d}" for i in LEGACY}
    report = {}
    full = {}
    tallies = Counter()
    for s, o in sorted(offers.items()):
        k, pay, matches, answer = LEGACY[int(s[1:])]
        ordinary, linked = (B14(o, observer).run() for observer in ("ordinary", "linked-exact"))
        pair = {"ordinary": ordinary, "linked-exact": linked}
        for out in pair.values():
            if k == "preentry":
                assert out["preentry"] == [answer] and out["events"] == [] and out["projection"] is None, s
                continue
            terminal = out["outcome"]
            assert terminal["kind"] == k and out["paid"] == [pay, 0], (s, out)
            assert out["remaining"] == [o["grant"]["W"] - pay, 0], s
            matched = "".join(matcher_digit(r) for r in out["events"] if r["kind"] == "matcher")
            assert matched == matches, (s, matched, matches)
            if k == "return":
                assert terminal["value"] == answer
            elif k == "unmatched":
                assert (terminal["definition"], terminal["arguments"]) == answer and terminal["held"] == []
            else:
                assert (*terminal["point"], terminal["activation"]) == answer
            expect_events(out, o)
        assert ordinary["events"] == linked["events"], s
        if k != "preentry":
            assert "selected_debit" not in ordinary["projection"] and "available" not in ordinary["projection"]
            assert {a: v for a, v in linked["projection"].items()
                    if a not in ("selected_debit", "available")} == ordinary["projection"]
            # In the sealed B14 sheet d0.n0 is a final local read or is not
            # paid at all. Independently derive the selected/fallback sample.
            assert o["selection"] == ["d0", "n0", 1]
            assert linked["projection"]["available"] == [o["grant"]["W"]-pay, 0], s
            assert linked["projection"]["selected_debit"] == ([1, 0] if k == "return" else [0, 0]), s
        tallies[k] += 1
        report[s] = {"kind": k, "paid": pay, "matcher": matches, "answer": answer}
        full[s] = pair

    m = next(r for r in full["G08"]["ordinary"]["events"] if r["kind"] == "matcher")
    assert m["rejected"] == [{"rule": 0, "failure": [2, 0, "tag"], "discarded": [("x0", "v0")]}]
    assert m["bindings"] == [("x0", "v0"), ("x1", "v7")]
    assert [p["at"] for p in m["inspections"]] == [[0,1,0], [0,1,0], [0,2,0], [1,1,0], [1,1,0]]
    m = next(r for r in full["G16"]["ordinary"]["events"] if r["kind"] == "matcher")
    assert m["rejected"][0]["failure"] == [1, 1, "tag"]
    assert [o["op"] for o in m["inspections"]] == ["header", "slot0", "header"]
    for s, commitments in (("G22", [3, 5]), ("G24", [2, 4])):
        r = next(r for r in full[s]["ordinary"]["events"] if r["kind"] == "call" and r["callee"] == "d2")
        assert [o[2] for o in r["positions"]] == commitments, (s, r)
    for s in ("G23", "G25", "G34", "G35"):
        assert not any(r["kind"] == "call" and r["callee"] == "d2" for r in full[s]["ordinary"]["events"])
    for s in ("G28", "G30", "G36"):
        assert full[s]["ordinary"]["events"][-1]["phase"] == "unreached"
    rs = [r for r in full["G26"]["ordinary"]["events"]
          if r["kind"] == "call" and r["point"][:2] == ["d1", "n0"]]
    assert [(r["point"][2], r["activation"], r["new_activation"], r["positions"][0][2]) for r in rs] == [
        (1, 2, 3, 4), (2, 3, 4, 6)]
    return dict(tallies), report, full


def con(choice, alt, child=None):
    return ["con", choice, alt, [] if child is None else [child]]


def var(name):
    return ["var", name]


def denotational_selection(pool, counts, heads, args):
    """Different oracle: evaluate every head as a pure recursive relation.

    It never predicts what physically ran or emits traces. Failed rows have
    no binding at all here, and there is no order-dependent early traversal.
    """
    def relation(p, v):
        if p[0] == "var":
            return [(p[1], v)]
        val = pool[v]
        good_tag = isinstance(val, list) and val[:4] == ["case", p[1], counts[p[1]], p[2]]
        if not good_tag:
            return None
        if p[3]:
            return relation(p[3][0], val[4])
        return [] if pool[val[4]] == E else None

    solutions = []
    for i, row in enumerate(heads):
        parts = [relation(p, v) for p, v in zip(row, args)]
        if all(p is not None for p in parts):
            solutions.append((i, [b for p in parts for b in p]))
    return solutions[0] if solutions else (None, [])


def curated():
    counts = {"a": 2, "b": 2}
    pool = {"n": 2, "q": 5, "e": E, "a": ["case", "a", 2, 0, "n"],
            "b": ["case", "b", 2, 0, "n"], "null": ["case", "a", 2, 0, "e"],
            "inner": ["case", "a", 2, 1, "b"]}
    cases = [
        ("repeated-tag", ["a"], [[con("a", 0)], [con("a", 0, var("x"))]],
         1, [(0, 1, 0, "header"), (0, 1, 0, "slot0"),
             (1, 1, 0, "header"), (1, 1, 0, "slot0")],
         [[1, 0, "non-empty-payload"]], [("x", "n")]),
        ("dead-later-row", ["a"], [[var("x")], [con("a", 0, var("p"))]],
         0, [], [], [("x", "a")]),
        ("live-later-row-unreached", ["a", "b"],
         [[con("a", 0, var("x")), var("y")], [var("z"), con("b", 0, var("w"))]],
         0, [(0, 1, 0, "header"), (0, 1, 0, "slot0")], [], [("x", "n"), ("y", "b")]),
        ("declaration-not-ordinal", ["b"], [[con("a", 0, var("x"))], [var("y")]],
         1, [(0, 1, 0, "header")], [[1, 0, "tag"]], [("y", "b")]),
        ("fail-left-no-read-right", ["n", "b"], [[con("a", 0, var("x")),
           con("b", 0, var("y"))]],
         None, [(0, 1, 0, "header")], [[1, 0, "non-case"]], []),
        ("discard-earlier-binding", ["a", "b"], [[con("a", 0, var("x")), con("a", 0, var("y"))],
            [var("x"), var("z")]], 1, [(0, 1, 0, "header"), (0, 1, 0, "slot0"),
            (0, 2, 0, "header")], [[2, 0, "tag"]], [("x", "a"), ("z", "b")]),
        ("one-nested-path", ["inner"], [[con("a", 1, con("a", 0, var("x")))],
              [con("a", 1, con("b", 0, var("y")))]],
         1, [(0, 1, 0, "header"), (0, 1, 0, "slot0"), (0, 1, 1, "header"),
             (1, 1, 0, "header"), (1, 1, 0, "slot0"), (1, 1, 1, "header"), (1, 1, 1, "slot0")],
         [[1, 1, "tag"]], [("y", "n")]),
        ("nullary-matches-empty", ["null"], [[con("a", 0)], [var("x")]],
         0, [(0, 1, 0, "header"), (0, 1, 0, "slot0")], [], []),
        ("alias-retained-at-two-positions", ["a", "a"], [[var("x"), var("y")]],
         0, [], [], [("x", "a"), ("y", "a")]),
    ]
    results = {}
    for ident, args, heads, first, accesses, failures, bindings in cases:
        obs = attempt(pool, counts, heads, args)
        assert (obs["first_rule"], obs["bindings"]) == (first, bindings), ident
        assert [( *x["at"], x["op"]) for x in obs["inspections"]] == accesses, ident
        assert [x["failure"] for x in obs["rejected"]] == failures, ident
        assert obs["attempted"] == list(range(first+1 if first is not None else len(heads))), ident
        if ident == "discard-earlier-binding":
            assert obs["rejected"][0]["discarded"] == [("x", "n")]
        results[ident] = {"counts": counts, "pool": pool, "heads": heads,
                          "args": args, "expectation": obs}
    return results


def generated():
    rng = random.Random(19500)
    counts = {"a": 2, "b": 2, "c": 3}
    tags = list(counts)
    chosen_or_not = Counter()
    for case_n in range(768):
        pool = {"n": 2, "q": 5, "e": E, "t": ["tuple", ["q"]]}
        for j in range(12):
            name = rng.choice(tags)
            ref = rng.choice(list(pool))
            pool[f"u{j}"] = ["case", name, counts[name], rng.randrange(counts[name]), ref]
        arity = rng.randrange(1, 4)
        args = rng.choices(list(pool), k=arity)
        heads = []
        for row in range(rng.randrange(1, 7)):
            head = []
            for j in range(arity):
                name = f"p{j}"
                p = var(name) if rng.randrange(2) else None
                layers = rng.randrange(0 if p is not None else 1, 5)
                for _ in range(layers):
                    tag = rng.choice(tags)
                    p = con(tag, rng.randrange(counts[tag]), p)
                head.append(p)
            heads.append(head)
        expected = denotational_selection(pool, counts, heads, args)
        actual = attempt(pool, counts, heads, args)
        assert (actual["first_rule"], actual["bindings"]) == expected, case_n
        last = actual["first_rule"]
        tried = len(heads) if last is None else last+1
        assert actual["attempted"] == list(range(tried))
        assert len(actual["rejected"]) == tried - (last is not None)
        seq = [(tuple(o["at"]), 0 if o["op"] == "header" else 1) for o in actual["inspections"]]
        assert seq == sorted(set(seq))
        for h in actual["rejected"]:
            assert not any(o["at"][0] == h["rule"] and o["at"][1] > h["failure"][0]
                           for o in actual["inspections"])
        chosen_or_not["unmatched" if last is None else "selected"] += 1
    return dict(chosen_or_not)


def lower_bound():
    from itertools import product
    result = {}
    pool = {"n": 2, "a": ["case", "a", 2, 0, "n"]}
    counts = {"a": 2, "b": 2}
    for k in range(1, 8):
        rows = []
        for i in range(k):
            row = [var(f"p{j}") for j in range(k)]
            row[i] = con("a", 0, var(f"p{i}"))
            row.append(con("b", 0, var("sentinel")))
            rows.append(row)
        failures = set()
        for bits in product((False, True), repeat=k):
            args = ["a" if x else "n" for x in bits] + ["n"]
            found = attempt(pool, counts, rows, args)
            assert found["first_rule"] is None
            vector = tuple(o["failure"][0] for o in found["rejected"])
            assert vector == tuple(k+1 if x else i for i, x in enumerate(bits, 1))
            failures.add(vector)
        assert len(failures) == 2 ** k
        result[str(k)] = {"parameters": k+1, "constant-full-record-leaves": len(failures)}
    return result


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path)
    ap.add_argument("--inputs", type=Path, default=Path(__file__).resolve().parents[2]/"inputs")
    args = ap.parse_args()
    tallies, b14, full = legacy_panel(args.inputs/"reference/ocaml/b14-program-starts.json")
    small = curated()
    gen = generated()
    bound = lower_bound()
    tiny = {"B14-starts": len(b14), "B14-fresh-observer-replays": 2*len(b14),
            "B14-dispositions": tallies, "curated-matcher": list(small),
            "random-matcher": gen, "constant-record-tree": bound}
    print(json.dumps(tiny, sort_keys=True))
    if args.out:
        args.out.mkdir(parents=True, exist_ok=True)
        for name, obj in (("RESULTS.json", tiny), ("B14-SUMMARY.json", b14),
                          ("B14-TRACE.json", full), ("SEPARATORS.json", small)):
            (args.out/name).write_text(json.dumps(obj, sort_keys=True, separators=(",", ":"))+"\n")


if __name__ == "__main__":
    main()
