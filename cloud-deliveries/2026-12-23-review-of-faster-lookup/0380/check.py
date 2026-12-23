"""check.py REF SHARED N [fault]: N drawn documents. (1) the machine against the evaluator's records, with every last-position call replaced and
its continuation, bindings and creator thrown away; (2) the store claims between the arms; (3) a sweep of the store limit L. A fault must be caught in (1) or (2)."""
import sys, collections, random; sys.dont_write_bytecode = True
ref_, shared, N = sys.argv[1], sys.argv[2], int(sys.argv[3]); fault = sys.argv[4] if len(sys.argv) > 4 else None
sys.path[:0] = [shared, __file__.rsplit("/", 1)[0]]; import ref; from turns import *; from draw import cyc
c = collections.Counter(); low = {}; bad = 0
def note(k, i, x=None):
    c[k] += 1
    if x is not None and c[k] <= 2: print(k, i, x)
for i in range(N):
    d = cyc(i); x = ref.run(ref_, d)
    if x[0]: note("evaluator exit %d" % x[0], i, x[2][:150]); continue
    rec = ref.records(x[1])
    if rec[0]["kind"] == "pre-entry": note("pre-entry", i, rec[0]["report"]); continue
    want, end = ref_trace(rec); c["end: " + " ".join(map(str, end[:2] if end[0] == "stop" else end[:1]))] += 1
    try: m = Machine(d, "all", "last", fault=fault).run(); z = differ(m, want, end)
    except AssertionError as e: z = ("assert", e)
    if z: note("RECORDS DIFFER", i, z); continue
    c["records same"] += 1; c["events"] += m.E; c["replaced calls"] += m.turns["jump"]; c["of them to another definition"] += m.turns["cross"]; c["runs with 3 or more replaced calls to another definition"] += m.turns["cross"] >= 3
    if fault in ("initializer", "producer", "sequential"): continue
    ev = [k for k, y in enumerate(m.trace) if len(y) == 9]; pr = random.Random(i).choice(ev); y = m.trace[pr]; d2 = dict(d, selection=[y[0], y[1], y[2]])
    x2 = ref.run(ref_, d2, "linked-exact"); pj = ref.records(x2[1])[-1]["projection"]; paid = y[4].startswith("Commit"); upto = m.trace[:pr + 1] if paid else m.trace
    av = [d["grant"][q] - sum(u[5][n] for u in upto if len(u) == 9) for n, q in enumerate("WC")]
    if [pj["selected_debit"], pj["available"]] != [list(y[5]) if paid else [0, 0], av]: note("SAMPLE DIFFERS", i, (y, pj, av))
    else: c["linked sample same"] += 1; c["  selected visit above 1"] += y[2] > 1; c["  selected call replaced"] += y[7] is not None
    for hold in ("scope", "last"):
        for names in ("fresh", "shared"):
            M = {a: Machine(d, a, hold, names, fault=fault if a != "none" else None).run() for a in ("none", "scc", "all")}; D = M["none"]
            for a in ("scc", "all"):
                P = M[a]
                if P.trace != D.trace or P.end != D.end: note("ARMS DIFFER " + a, i, 1)
                for (v, r, g), (v0, r0, g0) in zip(P.occ, D.occ):
                    if v > v0 or r > r0 or v + r + g > v0 + r0 + g0: note("STORE LARGER " + a, i, (v, r, g, v0, r0, g0)); break
                c["pairs"] += 1; c["peak smaller"] += P.peak < D.peak; c["peak equal"] += P.peak == D.peak
            if any(x[2] > y[2] for x, y in zip(M["all"].occ, D.occ)): c["growth larger at an event (%s)" % names] += 1
            if M["all"].maxR > M["scc"].maxR: note("ALL ABOVE SCC", i, 1)
            for L in sorted({D.need - 1, (D.need + M["all"].need) // 2, M["all"].need, M["all"].need - 1}):
                q = Machine(d, "none", hold, names, L).run(); p = Machine(d, "all", hold, names, L).run(); p1 = Machine(d, "scc", hold, names, L).run()
                if len(p1.trace) < len(q.trace) or q.end != ("stop", "live") and p1.trace != q.trace: note("LIMIT: SCC ARM WRONG", i, L)
                if q.end != ("stop", "live"):
                    if (p.end, p.trace) != (q.end, q.trace): note("LIMIT: D PASSES, P DIFFERS", i, (L, q.end, p.end))
                    else: c["limit: same"] += 1
                else:
                    if len(p.trace) < len(q.trace): note("LIMIT: P STOPS EARLIER", i, L)
                    e = " ".join(map(str, p.end[:2] if p.end[0] == "stop" else p.end[:1])); c["limit: D stops for store, P ends: " + e] += 1
                    if p.end != q.end and (e not in low or D.E < low[e][0]): low[e] = (D.E, i, L, hold, names)
for k in sorted(c): print("%7d  %s" % (c[k], k))
print("smallest", low)
