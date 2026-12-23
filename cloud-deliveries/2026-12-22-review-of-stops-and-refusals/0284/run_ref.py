"""Every edition 3 price the author relies on, on the reference evaluator. usage: run_ref.py REF [plant]
Fields compared per run: exit, ending, result text, selected debit, availability, sum of all event debits, and the event count."""
import sys, os, json
from collections import Counter
from multiprocessing import Pool
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "shared"))
import ref
from shapes import *
REF, PLANT = sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else None
def one(job):
    grp, start, defs, arg, cut, binary = job
    m = Machine(defs); v = m.start("d", arg); ow, oc = m.w, m.c; row, w, c = m.events[-1]
    if PLANT == "price" and row in ("add", "sub", "compare", "length", "get", "tuple", "case"): w += 1; ow += 1
    if PLANT == "result": v = v + 1 if isnat(v) else case("order", 0) if v != case("order", 0) else case("order", 1)
    last_root = defs["d"][1][0] not in ("of", "let", "call"); W, C = ow, oc; end = "return"
    if cut == "W": W -= 1; end = "work"
    if cut == "C": C -= 1; end = "construction"
    if cut == "WC": W -= 1; C -= 1; end = "work"
    d = document(start, defs, "d", arg, (W, C), None if last_root else ["d", "entry", 1], "a3b-pair", binary)
    ex, out, err = ref.run(REF, d, "linked-exact")
    if ex: return grp, cut, start, ["exit %d %s" % (ex, err[:200])], None
    rs = ref.records(out)
    if "projection" not in rs[-1]: return grp, cut, start, ["report %s" % json.dumps(rs[-1].get("report"))[:400]], None
    pr = rs[-1]["projection"]; ev = [r for r in rs if r.get("kind") == "private-event"]
    res = pr.get("result"); got_end = "return" if res is not None else pr["stop"]["axis"]; diff = []
    def chk(n, a, b):
        if a != b: diff.append("%s: expected %s, got %s" % (n, a, b))
    chk("ending", end, got_end)
    chk("sum", [ow, oc] if end == "return" else [ow - w, oc - c], [sum(r["event_debit"][i] for r in ev) for i in (0, 1)])
    if end == "return":
        chk("result", text(v), str(res)); chk("events", m.n, len(ev)); chk("available", [0, 0] if last_root else [W - 1, C], pr["available"])
        chk("selected debit", [w, c] if last_root else [1, 0], pr["selected_debit"])
    else:
        last = ev[-1]; chk("deficits", [int("W" in cut), int("C" in cut)] if not (last["requested"][1] is None or not isinstance(last["requested"][1], int)) else last["deficits"], last["deficits"]); chk("debit of the cut", [0, 0], last["event_debit"])
    return grp, cut, start, diff, max([0] + [n for r in ev for f in r["fragments"] for o in f.get("operand_headers", []) for n in [o.get("width", 0)]])
jobs = []
def add_job(grp, defs, arg=0, cuts=("",), binary=()): 
    for c in cuts: jobs.append((grp, "%s-%d%s" % (grp, len(jobs), c), defs, arg, c, binary))
for op in ("add", "sub", "compare"):
    for x in EDGE:
        for y in EDGE: add_job(op, {"d": (["p"], (op, L(x), L(y)))}, cuts=("", "W", "C", "WC"))
for j in (0, 1, 2, 3, 4, 7, 8, 15, 16, 17): add_job("length", {"d": (["p"], ("len", L(tuple([5] * j))))}, cuts=("", "W", "C", "WC"))
for x in EDGE:
    add_job("length.wrong-kind", {"d": (["p"], ("len", L(x)))}, cuts=("", "W"))
    add_job("get.wrong-kind", {"d": (["p"], ("get", L(x), L(1)))}, cuts=("", "W"))
    add_job("get", {"d": (["p"], ("get", L((7, 8, 9)), L(x)))}, cuts=("", "W"))
    add_job("tuple", {"d": (["p"], T(L(x), l("p"), L(x)))}, cuts=("", "W", "C", "WC"))
    add_job("case", {"d": (["p"], ("case", "option", 1, L(x)))}, cuts=("", "W", "C", "WC"))
    for op in ("add", "sub", "compare"): add_job(op + ".wrong-kind", {"d": (["p"], (op, L(x), L(())))}, cuts=("", "W"))
    add_job("binary spelling", {"d": (["p"], ("add", L(x), L(1)))}, binary=(x,) if x != 1 else ())
    add_job("input, let, call", {"d": (["p"], ("let", "z", l("p"), ("call", "f", [l("z")]))), "f": (["q"], ("sub", l("q"), L(1)))}, x, cuts=("", "W", "C"))
    add_job("width loop", width_loop, x)
# the edition 3 primitives of one step of the mask walk, for every mask
for x in range(256): add_job("walk step", {"d": (["p"], T(("compare", l("p"), L(0)), ("sub", l("p"), L(1)), ("add", l("p"), L(1))))}, x)
for x in range(256): add_job("list walk", walk_list, lst([i for i in range(8) if x >> i & 1]))
for n in (8, 16, 32, 64):
    for k in (1, 2, n // 2, n):
        for s in (range(k), range(n - k, n)): add_job("list walk, density rows", walk_list, lst(list(s)))
TW = table_walk(8)
for x in range(256): add_job("table walk", TW, x)
if __name__ == "__main__":
    if PLANT: jobs = [j for j in jobs if j[0] != "table walk"][::7]
    with Pool(2) as p: rs = p.map(one, jobs, 16)
    tot, bad, shown, deep = Counter(), Counter(), [], 0
    for g, c, s, diff, mx in rs:
        tot[(g, c or "exact")] += 1; deep = max(deep, mx or 0)
        if diff: bad[g] += 1; shown.append((s, diff))
    print("PLANT" if PLANT else "runs", PLANT or "", len(rs), "widest operand header", deep)
    for (g, c), n in sorted(tot.items()): print("%-26s %-6s %5d" % (g, c, n))
    print("runs with a difference:", len(shown), dict(bad))
    for s in shown[:12]: print(" ", s)
