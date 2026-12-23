#!/usr/bin/env python3
"""Run every start of batch 8 with a division (G01-G34) through three builds of the reference evaluator and compare.

  python3 -B reference_cases.py OLD PRICE BOTH STARTS [OUTPUT.json]
OLD    a build of the evaluator's sources, division unchanged
PRICE  a scratch copy with one expression changed: the funded gamma is 6KB+2K+4B+1
BOTH   PRICE, and the digits are read in the schedule of DIVISION-PRICE.md, section 1
STARTS reference/ocaml/b8-program-starts.json
OUTPUT the changed starts, for both observers
The changed copies are scratch work, not the project's evaluator. Raises AssertionError at the first disagreement."""
import collections, json, subprocess, sys


def run(binary, start, observer):
    body = (json.dumps(start, separators=(",", ":"), ensure_ascii=False) + "\n").encode()
    p = subprocess.run([binary, start["fixture_key"], observer, "program-stdin", str(len(body))],
                       input=body, capture_output=True)
    assert p.returncode == 0, (start["start"], p.stderr[:300])
    return p.stdout


def reads(entries):
    c = collections.Counter(e["sweep"] for e in entries); return {k: c[k] for k in ("dividend", "compare", "subtract")}


def division(out):
    """The attempt at the division site, and the public projection."""
    lines = [json.loads(x) for x in out.splitlines()]
    event = [x for x in lines if x["kind"] == "private-event" and x["site"] == "d0.n0"]
    public = [x["projection"] for x in lines if x["kind"] == "public-projection"]
    if not event: return None
    e, pub = event[0], public[0]; paid = e["phase"] == "Commit"
    ending = "returned " + pub["result"] if "result" in pub else "stopped, " + next(" ".join(x) for x in pub["stop"].items())
    size = [f for f in e["fragments"] if f["phase"] == "SizePass"]; stage = [f for f in e["fragments"] if f["phase"] == "Stage"]
    row = dict(request=e["requested"], debit=e["latest_debit"] if paid else [0, 0], pair_after=e["settled"], ending=ending, phase=e["phase"])
    if "selected_debit" in pub:
        assert pub["selected_debit"] == row["debit"] and pub["available"] == row["pair_after"], "projection"
    formula = e["fragments"][0].get("b8_price", {})
    more = dict(gamma=formula.get("gamma"), phases=[f["phase"] for f in e["fragments"]],
                size_reads=reads(size[0]["digit_reads"]) if size else None,
                stage_reads=reads(stage[0]["emission_digit_reads"]) if stage and "emission_digit_reads" in stage[0] else None,
                order=[(r["sweep"], r["index"]) for r in size[0]["digit_reads"]] if size else None)
    return row, more


def bits(x): return max(1, x.bit_length())


def section1_reads(n, d):
    a, b = bits(n), bits(d); K = a - b + 1; q = n // d
    out = [("dividend", j) for j in range(a - 1, K - 1, -1)]
    for k in range(K - 1, -1, -1):
        out += [("dividend", k)] + [("compare", i) for i in range(b - 1, -1, -1)] + [("subtract", i) for i in range(b)] * (q >> k & 1)
    return out


def operands(s):
    sites = s["program"]["definitions"]["d0"]["sites"]; out = []
    for x in sites["n0"][2]:
        kind = sites[x]; name = s["admissions"].get(s["offered"][0]) if kind[0] == "local" else kind[1] if kind[0] == "literal" else None
        v = s["pool"].get(name) if isinstance(name, str) else None
        out.append(int(v[2][::-1], 2) if v else None)
    return out


def main():
    old, price, both, starts = sys.argv[1:5]
    chosen = [s for s in json.load(open(starts)) if any(x[:2] == ["prim", "divmod"] for x in s["program"]["definitions"]["d0"]["sites"].values())]
    assert [s["start"] for s in chosen] == ["G%02d" % i for i in range(1, 35)]
    changed = []; same = 0
    for s in chosen:
        n, d = operands(s); funded = n is not None and d and bits(n) >= bits(d)
        for observer in ("ordinary", "linked-exact"):
            o, p, b = (run(x, s, observer) for x in (old, price, both))
            if not funded:
                assert o == p == b, ("an unfunded start changed", s["start"]); same += 1; continue
            assert o != p and (p == b) == (bits(d) == 1), s["start"]    # with a divisor of width 1 both schedules read the same
            (ro, mo), (rp, mp), (rb, mb) = division(o), division(p), division(b)
            a, w = bits(n), bits(d); B, K = w + 1, a - w + 1; P = 8 * bits(2 * (a + w + 2)); q, r = divmod(n, d); c = 3 + bits(q) + bits(r)
            base = a + w + (a + 4) + B + P
            for row, m, gamma in ((ro, mo, 8 * a * B + 2 * (a + 4)), (rp, mp, 6 * K * B + 2 * K + 4 * B + 1), (rb, mb, 6 * K * B + 2 * K + 4 * B + 1)):
                assert m["gamma"] == gamma and row["request"] == [base + gamma, c], (s["start"], row, base + gamma, c)
            assert rp == rb and mo["phases"] == mp["phases"] == mb["phases"] and ro["ending"] == rp["ending"]
            assert mo["order"] == mp["order"] and [tuple(x) for x in mb["order"]] == section1_reads(n, d), ("reads", s["start"])
            paid = ro["phase"] == "Commit"; k = [s["grant"]["W"] - 3, s["grant"]["C"]]
            for row in (ro, rp):
                assert row["debit"] == (row["request"] if paid else [0, 0]) and row["pair_after"] == [k[0] - row["debit"][0], k[1] - row["debit"][1]]
            changed.append(dict(start=s["start"], observer=observer, dividend=str(n), divisor=str(d), widths=[a, w], grant=[s["grant"]["W"], s["grant"]["C"]],
                                pair_before_division=k, old=ro, new=rp, phases=mo["phases"],
                                digit_reads_of_size_pass=dict(old=mo["size_reads"], new_schedule=mb["size_reads"])))
            if observer == "linked-exact":
                print("%s  widths %d, %d  request %s -> %s  debit %s -> %s  pair %s -> %s  %s -> %s  %s\n     reads of the size pass %s -> %s" % (
                    s["start"], a, w, ro["request"], rp["request"], ro["debit"], rp["debit"], ro["pair_after"], rp["pair_after"], ro["phase"], rp["phase"], ro["ending"],
                    mo["size_reads"], mb["size_reads"]))
    print("%d starts, 2 observers: %d outputs equal in all three builds, byte for byte; %d changed" % (len(chosen), same, len(changed)))
    print("changed starts:", sorted({x["start"] for x in changed}))
    # the edge of the new price: one unit below it a refusal on work, at it a payment. New starts, not in the page.
    edges = 0
    for s in chosen:
        n, d = operands(s)
        if s["start"] not in ("G23", "G25", "G26", "G27"): continue
        w = next(x["new"]["request"] for x in changed if x["start"] == s["start"])
        for delta, phase in ((-1, "WorkCheck"), (0, "Commit")):
            t = dict(s, grant={"W": w[0] + 3 + delta, "C": w[1]})
            row, m = division(run(both, t, "linked-exact")); before, _ = division(run(old, t, "linked-exact"))
            assert row["phase"] == phase and before["phase"] == "WorkCheck", (t["start"], row, before)
            edges += 1; print("  edge: %s with W = %d: new %s, old %s" % (s["start"], w[0] + 3 + delta, row["phase"], before["phase"]))
    assert edges == 8
    if len(sys.argv) > 5:
        with open(sys.argv[5], "w", encoding="utf-8", newline="\n") as f:
            f.write(json.dumps(changed, indent=1, ensure_ascii=False) + "\n")
    print("ALL HOLD")


if __name__ == "__main__": main()
