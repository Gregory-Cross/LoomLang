"""The size claims of PROOF.md and the smallest witnesses, on small cases listed completely."""
import itertools, sys
sys.path.insert(0, __file__.rsplit("/", 1)[0])
from recount import scan, nested

A, A_, B = ("A", 2, 0), ("A", 2, 1), ("B", 2, 0)
E, N = ("tuple", ()), ("nat", 0)
PLANT = sys.argv[1] if len(sys.argv) > 1 else ""


def vectors_of_failures():
    print("1. family of PROOF.md:25: r earlier heads on own pairs of positions, a last head of variables")
    for r in range(1, 5):
        heads = [[((A,), None) if q // 2 == i else ((), f"v{q}") for q in range(2 * r)] for i in range(r)] + [[((), f"v{q}") for q in range(2 * r)]]
        if PLANT == "family": heads[0] = heads[-1]
        seen, winners, n = set(), set(), 0
        for args in itertools.product([("case", A, E), ("case", B, E)], repeat=2 * r):
            w, _, f, _ = scan(heads, args)[0]
            n += 1
            if w == r:
                winners.add(w); seen.add(tuple(x[1][0] for x in f))
        print(f"   r={r}: {n} argument vectors, {len(seen)} vectors of failing positions with winner {r}; 2^r={2**r}", "OK" if len(seen) == 2 ** r else "FAULT")
    print("   half the parameters suffice if the cause counts: one position per head, causes other tag / no case")
    for r in range(1, 6):
        heads = [[((A,), None) if q == i else ((), f"v{q}") for q in range(r)] for i in range(r)] + [[((), f"v{q}") for q in range(r)]]
        seen = {tuple(x[1] for x in rec[2]) for args in itertools.product([("case", A, E), ("case", B, E), N], repeat=r)
                for rec in [scan(heads, args)[0]] if rec[0] == r}
        print(f"   r={r}: {len(seen)} different lists of failures", "OK" if len(seen) >= 2 ** r else "FAULT")


def predicates(heads):
    return {(p, d, t) for h in heads for p, (tags, x) in enumerate(h) for d, t in enumerate(tags + (() if x else ("empty",)))}


def binary_tree(heads, truth, leaves, i=0):
    """Nodes of the tree that asks yes/no tests in scan order, never twice, both answers always followed (also impossible ones)."""
    for j, h in enumerate(heads):
        ok = True
        for p, (tags, x) in enumerate(h):
            for d, t in enumerate(tags + (() if x else ("empty",))):
                q = (p, d, t)
                if q not in truth or PLANT == "twice" and len(truth) < 9 and j == 1 and (q, "again") not in truth:
                    key = q if q not in truth else (q, "again")
                    return 1 + binary_tree(heads, {**truth, key: True}, leaves) + binary_tree(heads, {**truth, key: False}, leaves)
                if not truth[q]:
                    ok = False; break
            if not ok: break
        if ok: break
    leaves.append(truth)
    return 1


P1 = [((), "x"), ((A,), "x"), ((A,), None), ((A_,), "x"), ((A_,), None), ((A, A), "x"), ((A, A_), None)]


def upper_bound():
    print("2. bound 2^(U+1)-1 for a tree of yes/no tests without repetition (U distinct tests)")
    worst, n = {}, 0
    for k, longest in ((1, 4), (2, 2)):
        heads = [tuple((t, x and f"x{p}") for p, (t, x) in enumerate(h)) for h in itertools.product(P1, repeat=k)]
        for r in range(1, longest + 1):
            for rules in itertools.product(heads, repeat=r):
                U, leaves = len(predicates(rules)), []
                size = binary_tree(rules, {}, leaves)
                n += 1
                if size > worst.get(U, (0,))[0]: worst[U] = (size, rules)
    print("  ", n, "rule lists;", "  ".join(f"U={u}: most {s} of {2**(u+1)-1}{'' if s <= 2**(u+1)-1 else ' FAULT'}" for u, (s, _) in sorted(worst.items())))


def simple(rec, cause=True):
    """The failures without any reference: rule, position, depth (and cause)."""
    return tuple((i, *(bad if cause else bad[:2])) for i, bad, _ in rec[2])


def witnesses():
    print("3. smallest pairs of argument vectors that the winner alone cannot tell apart (all cases of growing size)")
    values = [N, E, ("case", A, E), ("case", A_, E), ("case", B, E), ("case", A, N)]
    goals = [("no winner, other cause", True, False), ("a winner, other cause", True, True), ("no winner, other failing position", False, False),
             ("a winner, other failing position", False, True)]
    for name, cause, want in goals:
        found = None
        for k, r in sorted(itertools.product((1, 2), (1, 2)), key=lambda q: (q[0] + q[1], q[0])):
            heads = [tuple((t, x and f"x{p}") for p, (t, x) in enumerate(h)) for h in itertools.product(P1[:5], repeat=k)]
            for rules in sorted(itertools.product(heads, repeat=r), key=lambda l: sum(len(t) + (x is None) for h in l for t, x in h)):
                seen = {}
                for args in itertools.product(values, repeat=k):
                    rec = scan(rules, args)[0]
                    if (rec[0] is not None) != want: continue
                    other = seen.setdefault(rec[0], (args, simple(rec, cause)))
                    if other[1] != simple(rec, cause):
                        found = (k, r, rules, other[0], args); break
                if found: break
            if found: break
        print("  ", name, "->", f"{found[0]} parameter(s), {found[1]} rule(s):", " | ".join(str([nested(p) for p in h]) for h in found[2]), " args", found[3], "/", found[4])
    print("4. smallest pair with the same truth values of ALL tests asked (a leaf of the yes/no tree) and different records")
    for rules in ([(((A,), "x"),)],):
        for a, b in itertools.combinations([N, ("case", A_, E), ("case", B, E)], 2):
            ra, rb = scan(rules, [a])[0], scan(rules, [b])[0]
            print("   one rule", nested(rules[0][0]), ": the only test 'has tag A.0' is false for both", a, "and", b, "; causes", ra[2][0][1][2], "/", rb[2][0][1][2])


vectors_of_failures(); upper_bound(); witnesses()
