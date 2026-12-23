"""Writes KEEP.jsonl: starts of edition 3 that pay for wide naturals, each run under both observers. usage: keep.py REF"""
import sys, os, json, hashlib
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "shared"))
import ref
from shapes import *
P = lambda v: 2 ** v
K = []
def k(name, why, defs, arg=0, cut="", binary=()): K.append((name, why, defs, arg, cut, binary))
def op(o, x, y): return {"d": (["p"], (o, L(x), L(y)))}
k("add-carry-into-second-limb", "carry leaves digit 31, a new 32-bit limb", op("add", P(32) - 1, 1))
k("add-carry-through-three-limbs", "carry through three full limbs", op("add", P(96) - 1, 1))
k("add-equal-wide", "a=b=96, one possible result width, S={97}", op("add", P(96) - 1, P(96) - 1))
k("add-wide-no-carry", "widths 33 and 32, no carry, the result stays at 33 digits", op("add", P(32), P(31)))
k("add-wide-short-of-work", "W one short, the header leaves widths 96 and 97 open", op("add", P(96) - 1, 1), cut="W")
k("add-wide-short-of-construction", "C one short, the exact 97 is measured under the hold", op("add", P(96) - 1, 1), cut="C")
k("sub-borrow-through-zero-limbs", "borrow through two zero limbs, 97 digits become 96", op("sub", P(96), 1))
k("sub-three-limbs-to-one", "a=b+1 at 65 and 64 digits, result width 1", op("sub", P(64), P(64) - 1))
k("sub-equal-width-to-low-limb", "equal width 64, the result has one digit", op("sub", P(63) + 1, P(63)))
k("sub-wide-floor", "less than, 96 digits, result 0 pays 1", op("sub", P(96) - 1, P(96)))
k("sub-wide-short-of-construction", "C one short after the size pass across limbs", op("sub", P(96), 1), cut="C")
k("compare-last-digit-of-97", "equal width 97, the first difference is digit 0", op("compare", P(96), P(96) + 1))
k("compare-middle-limb", "equal width 65, the first difference is digit 32", op("compare", P(64) + P(32), P(64)))
k("compare-width-decides-at-limb", "32 against 33 digits, no digit is read", op("compare", P(32) - 1, P(32)))
k("compare-equal-wide", "all 96 pairs are read", {"d": (["p"], ("compare", l("p"), L(P(95))))}, P(95))
k("length-of-wide-natural", "wrong kind pays the width 97 plus 1", {"d": (["p"], ("len", L(P(96))))})
k("get-index-2^32", "an index cut to 32 digits would be 0 and inside", {"d": (["p"], ("get", L((7, 8)), L(P(32))))})
k("get-index-2^64", "an index cut to a machine word would be 0 and inside", {"d": (["p"], ("get", L((7, 8)), L(P(64))))})
k("tuple-of-wide-naturals", "fields of 97, 97 and 33 digits, one twice", {"d": (["p"], T(L(P(96)), L(P(32)), L(P(96))))})
k("case-of-wide-natural", "payload of 97 digits", {"d": (["p"], ("case", "option", 1, L(P(96))))})
k("binary-spelling-33", "a pool natural given by 33 binary digits is read across a limb", op("add", P(32), 1), binary=(P(32),))
k("width-loop-2^64", "width by doubling in edition 3: 65, with 128 sums over up to three limbs", width_loop, P(64))
k("list-walk-8", "the cons walk of LOW-AND-DENSITY.md with all of 0..7: 2+Σ(19+bits(i)) and 5k", walk_list, lst(list(range(8))))
k("table-walk-3", "a 3-digit mask walked by a table of 8 entries, same new list, cheaper than the list walk", table_walk(3), 7)
out = []
for name, why, defs, arg, cut, binary in K:
    m = Machine(defs); v = m.start("d", arg); row, w, c = m.events[-1]; W, C = m.w, m.c; end = "return"
    if cut == "W": W -= 1; end = "work"
    if cut == "C": C -= 1; end = "construction"
    paid = [m.w, m.c] if end == "return" else [m.w - w, m.c - c]
    top = defs["d"][1][0] in ("of", "call"); d = document(name, defs, "d", arg, (W, C), ["d", "entry", 1] if top else None, "a3b-pair", binary)
    for obs in ("ordinary", "linked-exact"):
        ex, o, err = ref.run(sys.argv[1], d, obs); rs = ref.records(o); p = rs[-1]["projection"]; ev = [r for r in rs if r.get("kind") == "private-event"]
        assert ex == 0, err
        assert [sum(r["event_debit"][i] for r in ev) for i in (0, 1)] == paid, name
        assert (str(p["result"]) == text(v)) if end == "return" else p["stop"]["axis"] == end, name
        assert end == "return" or (ev[-1]["site"], ev[-1]["visit"]) == ("d.s0", 1), name
    b = ref.raw(d)
    out.append(json.dumps({"name": name, "why": why, "exit": 0, "ending": end, "result": text(v) if end == "return" else None, "W": W, "C": C, "paid": paid,
                           "stop_place": None if end == "return" else ["d", "s0", 1], "sha256": hashlib.sha256(b).hexdigest(), "document": d}, ensure_ascii=False, separators=(",", ":")))
open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "KEEP.jsonl"), "w").write("\n".join(out) + "\n")
print(len(out), "starts kept, each agreed under both observers")
for o in out: o = json.loads(o); print("  %-32s %-12s W %5d C %4d paid %s %s" % (o["name"], o["ending"], o["W"], o["C"], o["paid"], (o["result"] or "")[:60]))
