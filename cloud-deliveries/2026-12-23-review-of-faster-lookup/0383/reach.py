"""What the listed programs reach, by own.py alone (no evaluator run); and the author's number of purchases recomputed. usage: reach.py TO_SIZE"""
import sys, os, collections
sys.dont_write_bytecode = True; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import enum0383 as en, own
from build import document
en.CLOSED[:] = [("lit", "0"), ("lit", "1"), ("lit", "2"), ("unit",)]; en.memo.clear()
for n in range(1, int(sys.argv[1]) + 1):
    K = collections.Counter(); big = 0; buy = stops = 0
    for k, t in en.core(n):
        d = document(k, t); K["programs"] += 1; a3a = k in ("rule1", "rule2") or any(s[0] == "case_of" for f in d["program"]["definitions"].values() for s in f["sites"].values())
        buy += 2 + 2 * a3a
        try: rows = own.predict(d, "ordinary")
        except own.Refused: K["B14"] += 1; continue
        ev = [r for r in rows if r[0] == "event"]; what = set()
        for r in rows:
            if r[0] == "analysis-select": what.add("analysis takes " + r[9])
            if r[0] == "rule-selection": what.add("rule " + r[8] + (" %d" % r[12] if r[8] == "matched" else ""))
            if r[0] == "event" and r[16]: what.add("hit on " + ("a natural" if r[5] in ("add", "sub", "length") else "a compound"))
            if r[0] == "event" and r[5] == "get" and r[15] not in (None, "none") and r[17][1][0] in ("one", "two"): what.add("get of a second or later field")
            if r[0] == "event" and r[3] > 1: what.add("a second visit")
        for w in what: K[w] += 1
        w, c = ev[-1][11]; big = max(big, w)
        if n <= 2: buy += 2 * (w + 2) * (c + 2) + 6 * len(ev); stops += 6 * len(ev)
    print("size", n, dict(sorted(K.items())), "largest total work", big, "purchases without the controls", buy, "of them stops", stops)
