"""Independent noncryptographic synthetic equality/lifetime fault controls.

Keys are mathematical syntax trees and routing is an explicitly supplied label,
not a hash function. No measurements of an installed table or program. No
faulted run invokes an implementation other than the short toy model below.
"""
import json
import sys
from dataclasses import dataclass
from pathlib import Path
from full_content import veq, shaped

N = lambda n: ("N", n)
T = lambda *fields: ("T", fields)
C = lambda name, ordinal, v: ("C", name, 2, ordinal, v)
S = lambda label, v, route="A": ("seed", label, v, route)
F = lambda label, v, route="A": ("form", label, v, route)
D = lambda label: ("release", label)
X = lambda label, v, route="A": ("after-hold-cut", label, v, route)
Z = ("canonical", "natural-zero")
NE = ("builtin", "empty-tuple")


def formed(i):
    return ("formed", i)


@dataclass
class Row:
    value: tuple
    name: tuple
    route: str
    holders: int = 0
    pinned: bool = False


def eq(a, b, fault):
    """Projection faults apply at one invented key-comparison seam only."""
    if fault == "kind" and {a[0], b[0]} == {"N", "T"}:
        n, t = (a, b) if a[0] == "N" else (b, a)
        return len(t[1]) == 1 and veq(n, t[1][0])
    if a[0] != b[0]:
        return False
    if a[0] == "N" and fault == "digit-width":
        return max(1, a[1].bit_length()) == max(1, b[1].bit_length())
    if a[0] == "N" and fault == "digit-low":
        return a[1] >> 1 == b[1] >> 1
    if a[0] == "T":
        left, right = a[1], b[1]
        if fault == "prefix-only":
            return all(veq(x, y) for x, y in zip(left, right))
        if fault == "lose-multiplicity":
            def unique(xs):
                ys = []
                for x in xs:
                    if not any(veq(x, y) for y in ys):
                        ys.append(x)
                return ys
            left, right = unique(left), unique(right)
        if fault == "swap-invariant":
            left, right = sorted(left, key=repr), sorted(right, key=repr)
        if fault == "forget-final":
            return len(left) == len(right) and all(veq(x, y) for x, y in zip(left[:-1], right[:-1]))
        if fault == "nonrecursive":
            return len(left) == len(right) and all(x[0] == y[0] for x, y in zip(left, right))
        return len(left) == len(right) and all(veq(x, y) for x, y in zip(left, right))
    if a[0] == "C":
        if fault == "case-declaration":
            return a[2:4] == b[2:4] and veq(a[4], b[4])
        if fault == "case-alternative":
            return a[1:3] == b[1:3] and veq(a[4], b[4])
        if fault == "case-payload":
            return a[1:4] == b[1:4]
    return veq(a, b)


def run(ops, fault="healthy"):
    rows = []
    holders = {}
    commits = []
    ordinal = 0
    terminal = None
    for op, label, *args in ops:
        if terminal is not None:
            raise ValueError("event after terminal")
        if op == "seed":
            if label == "natural-zero":
                name = Z
            elif label == "empty":
                name = NE
            else:
                name = ("pool", label)
            rows.append(Row(args[0], name, args[1], pinned=True))
            continue
        if op == "release":
            row = holders.pop(label)
            row.holders -= 1
            if row.holders == 0 and not row.pinned and fault == "forget-durable":
                rows.remove(row)
            continue
        value, route = args
        old = next((r for r in rows if (
            r.route == route if fault == "route-is-identity" else eq(value, r.value, fault))), None)
        live = old is not None and (old.holders > 0 or old.pinned)
        if op == "after-hold-cut":
            if old is None and fault == "publication-on-hold":
                ordinal += 1
                rows.append(Row(value, formed(ordinal), route))
            terminal = {"at": "full-hold", "prefix": len(commits), "released_once": True}
            continue
        if old is None:
            ordinal += 1
            row = Row(value, formed(ordinal), route)
            rows.append(row)
        else:
            row = old
            if fault == "ordinal-on-hit":
                ordinal += 1
        if not (fault == "borrowed-hit" and old is not None):
            row.holders += 1
            holders[label] = row
        name = ("pool", "natural-zero") if fault == "pooled-zero" and row.name == Z else row.name
        commits.append({"name": name, "value": shaped(row.value), "hit": old is not None,
                        "already_live": bool(live)})
    return {"rows": [(r.name, shaped(r.value), r.holders, r.pinned) for r in rows],
            "commits": commits, "miss_ordinal": ordinal, "terminal": terminal}


# Each arithmetic/content counterexample compares this independent, exact
# expected datum first, then the same datum against a one-seam variant.
# Entries: unique ID, one fault, trace, observable ref, healthy, changed.
def name(index):
    return ("commits", index, "name")


def pair(k1, k2, fst="A", snd="A"):
    return [F("x", k1, fst), F("y", k2, snd)]


cases = [
    ("I01", "digit-width", pair(N(4), N(6)), name(1), formed(2), formed(1)),
    ("I02", "digit-low", pair(N(4), N(5)), name(1), formed(2), formed(1)),
    ("I03", "kind", pair(N(4), T(N(4))), name(1), formed(2), formed(1)),
    ("I04", "prefix-only", pair(T(N(1)), T(N(1), N(2))), name(1), formed(2), formed(1)),
    ("I05", "swap-invariant", pair(T(N(1), N(2)), T(N(2), N(1))), name(1), formed(2), formed(1)),
    ("I06", "lose-multiplicity", pair(T(N(1)), T(N(1), N(1))), name(1), formed(2), formed(1)),
    ("I07", "forget-final", pair(T(N(1), N(2)), T(N(1), N(3))), name(1), formed(2), formed(1)),
    ("I08", "nonrecursive", pair(T(T(N(1))), T(T(N(2)))), name(1), formed(2), formed(1)),
    ("I09", "case-declaration", pair(C("a", 0, T()), C("b", 0, T())), name(1), formed(2), formed(1)),
    ("I10", "case-alternative", pair(C("a", 0, N(1)), C("a", 1, N(1))), name(1), formed(2), formed(1)),
    ("I11", "case-payload", pair(C("a", 0, N(1)), C("a", 0, N(2))), name(1), formed(2), formed(1)),
    ("I12", "route-is-identity", pair(T(N(1)), T(N(2))), name(1), formed(2), formed(1)),
    ("I13", "forget-durable", [F("x", T(N(1))), D("x"), F("y", T(N(1)))], name(1), formed(1), formed(2)),
    ("I14", "borrowed-hit", [F("x", T(N(1))), F("y", T(N(1))), D("x")], ("rows", 0, 2), 1, 0),
    ("I15", "publication-on-hold", [F("x", T(N(1))), X("y", T(N(2)))], ("miss_ordinal",), 1, 2),
    ("I16", "ordinal-on-hit", [F("x", T(N(1))), F("y", T(N(1))), F("z", T(N(2)))], name(2), formed(2), formed(3)),
    ("I17", "pooled-zero", [S("natural-zero", N(0)), F("r", N(0))], name(0), Z, ("pool", "natural-zero")),
]
absences = [
    ("A01", "route-is-identity", pair(T(N(1)), T(N(2)), "A", "B"), name(1), formed(2)),
    ("A02", "forget-durable", [F("x", T(N(1))), F("y", T(N(1)))], name(1), formed(1)),
    ("A03", "publication-on-hold", [F("x", T(N(1))), X("y", T(N(1)))], ("miss_ordinal",), 1),
]


def get(o, address):
    for k in address:
        o = o[k]
    return o


def main():
    results = []
    for ident, fault, ops, key, clean, wrong in cases:
        a, b = run(ops), run(ops, fault)
        assert clean != wrong and get(a, key) == clean and get(b, key) == wrong, (ident, a, b)
        if ident in {f"I{i:02}" for i in range(1,13)}:
            assert not a["commits"][-1]["hit"] and b["commits"][-1]["hit"]
            assert a["commits"][-1]["value"] != b["commits"][-1]["value"]
        if ident == "I13":
            assert a["commits"][-1]["hit"] and not a["commits"][-1]["already_live"]
        if ident == "I14":
            assert a["commits"] == b["commits"], "paid/name comparison alone insufficient"
        if ident == "I15":
            assert len(a["rows"]) == 1 and len(b["rows"]) == 2
            assert a["terminal"] == b["terminal"] and a["commits"] == b["commits"]
        results.append({"id":ident, "fault":fault, "trace":ops, "observable_path":key,
                        "exact_expected_healthy":clean, "exact_expected_changed":wrong,
                        "observed_healthy":a, "observed_changed":b})
    guards = []
    for ident, fault, ops, key, exp in absences:
        a, b = run(ops), run(ops, fault)
        assert get(a,key) == exp and a == b, (ident, a, b)
        guards.append({"id":ident, "fault":fault, "trace":ops, "observable_path":key,
                       "exact_expected":exp, "both_observed":a})
    out = {"boundary":"explicit routes and one-seam educational faults only; no real hash, allocator or measured native output",
           "expected_differences":results,"expected_absences":guards}
    if len(sys.argv) == 2:
        Path(sys.argv[1]).write_text(json.dumps(out, indent=2, sort_keys=True)+"\n",encoding="utf-8")
    print(f"Synthetic controls: {len(results)} independently specified one-fault differences; "
          f"{len(guards)} matched absence guards; all exact expectations agreed.")


if __name__ == "__main__":
    main()
