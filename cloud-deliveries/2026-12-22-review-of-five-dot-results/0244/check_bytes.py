"""Do a scan, a decision tree and the reference evaluator write the same matcher rows, byte for byte?
usage: check_bytes.py ref BINARY | python | plants      (each part finishes in a few minutes on 4 processors)
Every universe is finite and listed completely, or is a fixed number of random draws; nothing is cut short."""
import collections, hashlib, itertools, multiprocessing, random, sys
from common import *

A0, A1, B0, B1 = ("A", 0), ("A", 1), ("B", 0), ("B", 1)
POOL = {"one": 1, "e": (), "n": 5, "t": (None, "n"), "a": (A0, "e"), "b": (A1, "e"), "c": (A0, "n"), "d": (A1, "n"), "f": (B0, "e")}
for i, tag in (("0", A0), ("1", A1)):
    for l in "abcd":
        POOL[l + i] = (tag, l)
P1 = [((), "x")] + [((t,), x) for t in (A0, A1) for x in ("x", None)]
P2 = P1 + [((t, u), x) for t in (A0, A1) for u in (A0, A1) for x in ("x", None)]
V1 = [l for l in POOL if l != "one"]
V2 = ["n", "e", "a", "b", "c", "d"]
H2 = [(p, (q[0], q[1] and "y")) for p in P1 for q in P1]


def one_parameter(longest):
    for r in range(1, longest + 1):
        for rules in itertools.product([(p,) for p in P2], repeat=r):
            yield list(rules), [[v] for v in V1], POOL


def two_parameters(longest):
    for r in range(1, longest + 1):
        for rules in itertools.product(H2, repeat=r):
            yield list(rules), [list(v) for v in itertools.product(V2, repeat=2)], POOL


def large(seed, sets, vectors):
    """Up to 32 rules, 1 to 4 parameters, depth up to 4, values shared between positions (one label at several places)."""
    g = random.Random(seed)
    for _ in range(sets):
        k, r = g.randrange(1, 5), g.choice((3, 8, 16, 32))
        pool = {"one": 1, "e": (), "n": 5, "t": (None, "n")}
        inverse = {v: l for l, v in pool.items()}
        def put(v):
            if v not in inverse:
                inverse[v] = f"v{len(pool)}"; pool[inverse[v]] = v
            return inverse[v]
        def pat(p):
            tags = tuple(g.choice((A0, A0, A1, B0, B1)) for _ in range(g.choice((0, 0, 1, 1, 2, 3, 4))))
            return tags, (f"x{p}" if not tags or g.randrange(3) else None)
        rules = [tuple(pat(p) for p in range(k)) for _ in range(r)]
        vs = []
        for _ in range(vectors):
            h, a = g.choice(rules), []
            for p in range(k):
                l = g.choice(("e", "n", "t")) if h[p][1] else "e"
                if g.randrange(6) == 0: l = g.choice(list(pool)[1:])
                for t in reversed(h[p][0]): l = put((t if g.randrange(8) else g.choice((A0, A1, B0, B1)), l))
                a.append(l)
            if k > 1 and g.randrange(4) == 0: a[1] = a[0]
            vs.append(a)
        yield rules, vs, pool


def work(job):
    rules, vectors, pool, orders, plant, binary = job
    c, first = collections.Counter(), None
    trees = {o: Tree(rules, o, plant) for o in orders}
    digest = {s: hashlib.sha256() for s in ("scan", "ref", *orders)}
    for args in vectors:
        doc = document(rules, args, pool)
        s, scan_reads = scan_row(rules, args, pool, doc)
        digest["scan"].update(s)
        n = sum(fits(h, args, pool) for h in rules)
        c["pairs"] += 1; c["overlap"] += n > 1; c["overlap after a rejected head"] += n > 1 and s.count(b'"failing_position"') > 0; c["unmatched"] += n == 0; c["bytes"] += len(s)
        c["scan accesses"] += scan_reads
        head_reads = s.count(b'"pattern-header"') + s.count(b'"empty-payload-header"')
        c["scan header reads"] += head_reads
        low = None
        for o, t in trees.items():
            try:
                b, reads = t.row(args, pool, doc)
            except KeyError:                       # the leaf does not hold a fact that the record must name
                c[o + ": row cannot be written"] += 1; b, reads = b"", len(t.run(args, pool)[3])
                c[o + " header reads"] += reads
                continue
            digest[o].update(b)
            c[o + " header reads"] += reads
            if o == "needed": low = reads
            elif low is not None and reads < low and o != "winner": c["BELOW THE LEAST"] += 1
            if b != s:
                c[o + ": DIFFERENT"] += 1; first = first or (rules, args)
                c[o + ": different, overlapping"] += n > 1
        if binary:
            b = ref_row(binary, doc); digest["ref"].update(b)
            c["reference rows"] += 1; c["reference DIFFERENT"] += b != s
    for t in trees.values(): c["tree nodes " + t.order] += t.nodes
    return c, {k: d.digest() for k, d in digest.items()}, first


def run(name, jobs, orders, plant="", binary=None):
    total, all_, first = collections.Counter(), collections.defaultdict(hashlib.sha256), None
    with multiprocessing.Pool(4) as p:
        for c, d, f in p.imap(work, ((*j, orders, plant, binary) for j in jobs), chunksize=8):
            total.update(c); first = first or f
            for k, x in d.items(): all_[k].update(x)
    print("==", name, plant and "PLANT " + plant)
    print("  ", ", ".join(f"{k} {total[k]}" for k in sorted(total)))
    if not plant:
        print("   digest", {k: h.hexdigest()[:16] for k, h in all_.items() if k != "ref" or binary})
    if first: print("   first:", first if len(str(first)) < 200 else "(a rule list of %d heads)" % len(first[0]))
    sys.stdout.flush()


if __name__ == "__main__":
    both = ("needed", "popular")
    if sys.argv[1] == "ref":
        run("1 parameter, all lists of 1..3 of 13 heads, 16 values", one_parameter(3), both, binary=sys.argv[2])
        run("2 parameters, all lists of 1..2 of 25 heads, 36 vectors", two_parameters(2), both, binary=sys.argv[2])
        run("random, up to 32 rules", large(7, 300, 20), both, binary=sys.argv[2])
    elif sys.argv[1] == "python":
        run("1 parameter, all lists of 1..4 of 13 heads, 16 values", one_parameter(4), both)
        run("2 parameters, all lists of 1..3 of 25 heads, 36 vectors", two_parameters(3), both)
        run("random, up to 32 rules", large(8, 1000, 20), both)
        run("random, tree that stops at the winner", large(8, 1000, 20), ("needed", "winner"))
    else:
        for plant in ("tie", "discarded", "shared", "order", "truth", "physical"):
            run("random, up to 32 rules", large(9, 200, 20), both, plant)
            run("2 parameters, lists of 1..2", two_parameters(2), both, plant)
