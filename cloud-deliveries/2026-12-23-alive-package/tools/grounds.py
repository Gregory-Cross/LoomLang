"""What happens before the entry: L missing, L zero, L where it doesn't belong, L very large. python3 -B grounds.py EVALUATOR"""
import sys
from against import record
from write import program

defs = {"main": (("x",), ("t", "x"))}
def end(grant, profile="a4-live", observer="ordinary"):
    d = program(defs, 7, profile=profile)
    d["grant"] = grant
    code, rows, said = record(sys.argv[1], d, observer)
    if code: return f"exit {code}, {len(rows)} lines"
    return rows[-1]["report"]["cause"] if rows[-1]["kind"] == "pre-entry" else [rows[-1]["projection"].get("result", rows[-1]["projection"].get("stop")), rows[-1].get("largest_alive")]
W, C, L = {"W": 100}, {"C": 100}, {"L": 100}
WANT = [
    ({**W, **C, **L}, "a4-live", [1, 3]), ({**W, **C, "L": 0}, "a4-live", [{"axis": "live"}, 0]), ({**W, **C, "L": 2}, "a4-live", [{"axis": "live"}, 1]),
    ({**W, **C, "L": 10**40}, "a4-live", [1, 3]), ({"W": 0, "C": 0, "L": 0}, "a4-live", [{"axis": "work"}, 0]),
    *[(g, "a4-live", "missing-required-grant") for g in ({**W, **C}, {**W, **L}, {**C, **L}, {**L}, {**W}, {})],
    *[({**W, **C, **L}, p, "exit 2, 0 lines") for p in ("a4-pair", "a3b-pair", "a3a-pair")],
    ({**W, **C}, "a4-pair", ["⟨7⟩", None]), ({**W, **C, "L": None}, "a4-live", "exit 2, 0 lines"),
]
bad = 0
for grant, profile, want in WANT:
    for observer in ("ordinary", "linked-exact"):
        have = end(grant, profile, observer)
        bad += have != want
        if have != want or observer == "ordinary": print("ok " if have == want else "BAD", profile, grant, "->", have)
sys.exit(bool(bad))
