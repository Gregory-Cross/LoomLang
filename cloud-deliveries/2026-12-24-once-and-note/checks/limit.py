"""The longest record as a run-time number (ask.h): every length at which a line or a stop line begins or ceases to fit, two to each side, and 60 lengths between. With
"grow": the batch's name made longer byte by byte, so that every part of a line meets every place at which storage grows; at each length the first tree's bytes are due,
and at every 16th length each request is refused too. argv: LIST PART PARTS FIRST OTHER [grow]"""
import collections, json, os, pathlib, random, sys
sys.path.insert(0, os.environ["S"] + "/t"); from turn import *
kind, part, parts, one, two = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4], sys.argv[5]; grow = "grow" in sys.argv; total = collections.Counter(); bad = []; early = []
for i, l in enumerate(open(S/"starts"/(kind + ".tsv"))):
    name, path = l.rstrip("\n").split("\t")
    if i % parts != part: continue
    P = [S/"exe"/("%s-gcc-%s" % (t, kind))/str(i)/"program" for t in (one, two)]; raw = pathlib.Path(path).read_bytes()
    if grow:
        d = json.loads(raw)
        for k in range(0, 1100):
            d["batch"] = "B" * (k + 1); offer = a1_emit.prepare(json.dumps(d, ensure_ascii=False, separators=(",", ":")).encode(), "ordinary")[1]
            a, b = (run(p, offer) for p in P); total["names"] += 1; total["exit %d" % a[0]] += 1; total["length is a power of two"] += sum(len(x) + 1 in (1024, 2048, 4096, 8192) for x in a[1].split(b"\n")); total["length is a power of two and one"] += sum(len(x) in (1024, 2048, 4096, 8192) for x in a[1].split(b"\n"))
            if a[:4] != b[:4]: bad.append((name, k, a[0], b[0], b[2][:80]))
        continue
    offer = a1_emit.prepare(raw, "ordinary")[1]; w = run(P[0], offer, LIST=1); keys, _ = places(w[4]); at = {len(x) + 1 for x in w[1].split(b"\n")[:-1]}; full = w[1]
    stops = set()
    for n, k in enumerate(keys, 1):
        s = run(P[0], offer, N=n)[1]
        if not full.startswith(s): stops |= {len(x) + 1 for x in s.split(b"\n") if b"HostStop" in x}
    random.seed(i); some = {x + e for x in at | stops for e in (-2, -1, 0, 1, 2)}; some |= {random.randrange(1, max(some)) for _ in range(60)}; total["lines"] += len(at); total["stop lines"] += len(stops)
    if "every" in sys.argv: some = set(range(1, max(some) + 3))
    for L in sorted(x for x in some if x > 0):
        a, b = (run(p, offer, L=L) for p in P); total["limits"] += 1; total["exit %d" % a[0]] += 1
        if a[:4] != b[:4]: bad.append((name, L, a[0], b[0], a[2][:90], b[2][:90]))
    if "both" in sys.argv:      # a limit between a stop line and its paid line, and each request refused: which ends does each tree have at a place?
        for L in sorted({x + 1 for x in stops} | {x - 1 for x in at})[::3]:
            ends = []
            for p in P:
                q, _ = places(run(p, offer, L=L, LIST=1)[4]); g = {}
                for n, k in enumerate(q, 1): s = run(p, offer, L=L, N=n); g.setdefault(k, set()).add((s[0], s[1], s[2])); total["both, exit %d" % s[0]] += 1
                ends.append(g)
            for k in ends[0].keys() | ends[1].keys():
                x, y = ends[0].get(k, set()), ends[1].get(k, set()); total["both, places alike"] += x == y
                if x != y: total["both, an end less"] += bool(x - y); total["both, a new end"] += bool(y - x); early.append((name, L, k, [(e[0], len(e[1]), e[2]) for e in x - y], [(e[0], len(e[1]), e[2]) for e in y - x]))
print(json.dumps(dict(total)), "bad", len(bad))
for b in bad[:20]: print("  ", b)
for b in early[:6]: print("   limit and refusal together:", b)
