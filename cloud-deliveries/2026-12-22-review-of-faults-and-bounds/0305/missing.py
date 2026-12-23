"""What the author's run left out: the numbers 4956 to 5999 (fully paid runs, and one stop or cut each of this file's own choice), then loops and chains of calls
like the author's 6000 to 6011, whose documents aren't rebuilt.   python3 -B missing.py REPO TOOLS REF NEW_FOLDER"""
import collections, concurrent.futures as cf, copy, json, random, sys
import own_programs as own
from documents import funded
from images import Side
from own_compare import events
def chain(k):
    f = {"f%d" % i: own.tree("t", ("m",), t=["tuple", ["c"]], c=["call", "f%d" % (i + 1), ["x"]], x=["local", "f%d.m" % i]) for i in range(1, k)}
    f["f%d" % k] = own.tree("x", ("m",), x=["local", "f%d.m" % k]); f["d"] = own.tree("c", c=["call", "f1", ["x"]], x=["local", "d.q0"]); return f
def main():
    side = Side(*sys.argv[1:5]); ends, bad = collections.Counter(), []
    def one(n):
        d = funded(n); ev, _ = events(side.ref, d); docs = [d] + (list(own.variants(d, ev, random.Random(n), 1)) if ev else [])
        try: image = side.build("m%d" % n, d)
        except ValueError as e: return [(n, "no image: " + str(e).split(" at ")[0], ev is None)]
        rows = [(n, *side.pair(image, x, o)[:2]) for x in docs for o in ("ordinary", "linked-exact")]; image.unlink(); return rows
    with cf.ThreadPoolExecutor(2) as pool:
        for rows in pool.map(one, range(4956, 6000)):
            for n, sort, same in rows: ends[sort, "equal" if same else "DIFFERENT"] += 1; bad += [] if same else [n]
    for k, c in sorted(ends.items()): print("%5d" % c, *k, sep="  ")
    print("different", bad[:5]); hand = dict(own.by_hand())
    for turns in (32, 63, 64, 65, 128, 257, 1024):
        d = copy.deepcopy(hand["loop-70"]); d["pool"]["many"] = turns; d["grant"] = {"W": 10**7, "C": 10**7}; image = side.build("turns%d" % turns, d)
        print("loop of", turns, "turns:", [(s, same, got[1]) for s, same, got, _ in (side.pair(image, d, o) for o in ("ordinary", "linked-exact"))])
    for k in (62, 63, 64, 65):
        f = chain(k); d = own.base("chain", {"entry": "d", "definitions": f}, {"one": 1}, "one", [], [], "a3a-pair", {"W": 10**7, "C": 10**7}); image = side.build("chain%d" % k, d)
        print("chain of", k, "calls:", [(s, same, got[1], got[2]) for s, same, got, _ in (side.pair(image, d, o) for o in ("ordinary", "linked-exact"))])
main()
