"""python3 -B program_faults.py SELFCHECK-start.json few_fours.out hidden_twos.out DEFINITIONS(comma) > program_faults_N.out
One-place faults planted in the author's program, run in my interpreter. Which are not noticed by the author's controls (all 5,487, rebuilt here
from their description, plus the baseline), and which of those accept a wrong table of mine?"""
import copy, sys, json, collections
from tables import *
doc = json.load(open(sys.argv[1]))
few = [tuple(tuple(map(int, r)) for r in l.split()[3].split("/")) for l in open(sys.argv[2]) if l.startswith("T ")]
twos = tuple(tuple(map(int, r)) for r in open(sys.argv[3]).read().splitlines()[1].split("/"))
def his_switches():
    found = {}
    for a, c in itertools.combinations(range(17), 2):
        for d, e in itertools.combinations([j for j in range(17) if j not in (a, c)], 2):
            for j, k in ((d, e), (e, d)):
                if P[a][j] and P[c][k] and not P[a][c] and not P[j][k]:
                    t = sym(P, [(a, j, 0), (c, k, 0), (a, c, 1), (j, k, 1)]); n = fours(t); found.setdefault((n[0] > 0, n[1] > 0), t)
    return found
def faults():
    D = doc["program"]["definitions"]
    for d in sys.argv[4].split(","):
        for o, x in D[d]["sites"].items():
            new = []
            if x[0] == "literal": new = [("n%d" % n, ["literal", "n%d" % n]) for n in (0, 1, 2, 3, 4, 7, 8, 9, 15, 16, 17) if "n%d" % n != x[1]]
            if x[0] == "local":
                lets = ["%s.%s" % (d, k) for k, v in D[d]["sites"].items() if v[0] == "let"]
                new = [(n, ["local", n]) for n in ["%s.%s" % (d, p) for p in D[d]["parameters"]] + lets if n != x[1]]
            if x[0] == "case_of":
                (t, b), e = x[3][0], x[4]
                new = [("always the then branch", x[:3] + [[[t, b]], b]), ("always the else branch", x[:3] + [[[t, e]], e]), ("branches exchanged", x[:3] + [[[t, e]], b])] + [("order.%d" % u, x[:3] + [[[u, b]], e]) for u in (0, 2)]
            if x[0] == "prim" and x[1] == "add": new = [("add -> left operand", D[d]["sites"][x[2][0]])]
            for w, y in new: yield d, o, w, y
        for r, q in enumerate(D[d].get("rules", [])):
            if q["patterns"][0][0] == "con":
                for u in {0, 1, 2} - {q["patterns"][0][2]}: yield d, "rule%d" % r, "order.%d" % u, u
def plant(d, o, y):
    n = copy.deepcopy(doc); D = n["program"]["definitions"][d]
    if o.startswith("rule"): D["rules"][int(o[4:])]["patterns"][0][2] = y
    else: D["sites"][o] = y
    return n
def main():
    rng = random.Random(1); A = list(author()); sw = his_switches(); right1 = rename(P, [1, 0] + list(range(2, 17)))
    theirs = [A[0][1], right1] + list(sw.values()); fam = {}
    for k, t in A[1:]: fam.setdefault(k, t)
    theirs += list(fam.values()); full = len(theirs); theirs += [t for _, t in A[1:]]; want = [1, 1] + [0] * (len(theirs) - 2)
    M = Model(doc); early = {"main", "degrees", "equal", "less", "is_equal", "is_less"}   # the only definitions that an early refusal calls (counted below)
    print("author's controls rebuilt:", len(theirs) - 1, "(%d of them twice)" % len(fam), " wrong answers of the unchanged program:", sum(M.run(t)[1] != w for t, w in zip(theirs, want)))
    reach = collections.Counter()
    for t in theirs[1:]:
        for f in ("validate_rows", "clique"):
            seen = [0]
            C = Model(doc, 400000); real = C.call
            def call(n, v, seen=seen, f=f, real=real): seen[0] |= n == f; return real(n, v)
            C.call = call; reach[f, C.run(t)[1]] += seen[0]
    print("of these reach", {"%s (answer %s)" % k: v for k, v in reach.items()}, "-> refused BY validate_rows:", reach["validate_rows", 0] - reach["clique", 0])
    N = named(); mine = [("hidden 2s", twos)] + list(N.items()) + [("few fours %s" % fours(t), rename(t, rng.sample(range(17), 17))) for t in few for _ in range(4)] + [mutant(rng) for _ in range(100)]; seen = 0; keep = []
    for k, t in mine: x = right(t); seen += x; keep += [(k, t)] if not x or seen <= 6 else []
    mine = keep
    mw = [right(t) for _, t in mine]; print("my tables:", len(mine), "right:", sum(mw), " wrong answers of the unchanged program:", sum(M.run(t)[1] != w for (_, t), w in zip(mine, mw)))
    tot = collections.Counter(); per = collections.Counter(); show = []
    for d, o, w, y in faults():
        if show: print(show.pop(), flush=True)
        tot["planted"] += 1; m = Model(plant(d, o, y))
        # outside `early` the other controls run the unchanged part only; inside, every 10th first, and all of them before a fault is counted as accepting
        if any(m.run(theirs[i])[1] != want[i] for i in itertools.chain(range(full), range(full, len(theirs) if d in early else 0, 10))): tot["noticed by the author's controls"] += 1; continue
        tot["not noticed by the author's"] += 1
        acc = next((k for (k, t), x in zip(mine, mw) if x == 0 and m.run(t)[1] == 1), None); oth = acc or next((k for (k, t), x in zip(mine, mw) if m.run(t)[1] != x), None)
        if acc and d in early and any(m.run(t)[1] for t in theirs[full:]): tot["not noticed by the author's"] -= 1; tot["noticed by the author's controls"] += 1; continue
        if acc: tot["  of these: accepts a wrong table of mine (false 1)"] += 1; per[d] += 1; show.append("FALSE 1 %s.%s %s, first with: %s" % (d, o, w, acc))
        elif oth: tot["  of these: other wrong answer"] += 1
        else: tot["  of these: silent on mine too"] += 1; show.append("SILENT %s.%s %s" % (d, o, w))
    for k, v in tot.items(): print(k, v)
    print("\n".join(show)); print("false 1 by definition:", dict(per))
main()
