"""Who asked for the storage that is refused when a compiled program of edition 4 writes its stop `memory guard`?
Run through a stand-in for the pinned compiler (on_linux2.py of the delivery edition-four-final), with LOOM_TREE the tree with the patches:
    on_linux2.py guards.py NEW_FOLDER
Each request for storage is refused once (n) and once with all later ones. For 16 kinds of event `n`, free and with a stop ordered at `commit`."""
import sys, json
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import os
sys.path.insert(0, os.environ["LOOM_TREE"] + "/compiler/m2/development")
import a1_offer, a4_ends, a4_storage as S
N = 2**64 + 5
CASES = {"mul": ["prim", "mul", ["a", "b"]], "divmod.funded": ["prim", "divmod", ["a", "b"]], "divmod.zero": ["prim", "divmod", ["a", "z"]], "divmod.short": ["prim", "divmod", ["b", "a"]],
 "add": ["prim", "add", ["a", "b"]], "sub": ["prim", "sub", ["a", "b"]], "shl": ["prim", "shl", ["b", "t"]], "shl.zero": ["prim", "shl", ["z", "t"]], "shr": ["prim", "shr", ["a", "t"]], "and": ["prim", "and", ["a", "b"]],
 "compare": ["prim", "compare", ["a", "b"]], "compare, equal": ["prim", "compare", ["a", "a"]], "tuple": ["tuple", ["a", "b"]], "case": ["case", "option", 1, "a"], "length": ["length", "u"], "get": ["get", "u", "z"], "wrong kind": ["prim", "mul", ["u", "a"]], "literal": ["literal", "y"]}
def doc(name, after):
    sites = dict(n=CASES[name]); lit = dict(b="y", z="nought", t="two", u="pair")
    for x in json.dumps(CASES[name]).replace('"', " ").split():
        if x in ("a", "b", "z", "t", "u"): sites[x] = ["local", "d.x"] if x == "a" else ["literal", lit[x]]
    d = a4_ends.start("g-" + name.replace(" ", "-").replace(",", ""), sites, "n", dict(x=N, y=2**33 + 1, nought=0, two=2)); d["pool"]["pair"] = ["tuple", ["x", "y"]]
    if after: d["context"]["schedule"] = dict(selection=["d", "n", 1], after=after, cause="why")
    return d
out = Path(sys.argv[1]); out.mkdir(); build, _ = a1_offer.workshop(out)
def one(job):
    name, after = job; d = doc(name, after); p = build(name + (after or ""), d, "production", S.COUNTING)
    _, text, err, last, _, _ = S.run(p, S.offer(d, "ordinary")); told = Counter(); bad = []; rows = 0
    for later in ("", "\t"):
        for n in range(1, last + 1):
            code, t, e, _, who, kept = S.run(p, S.offer(d, "ordinary", " " * n + later)); rows += 1
            own = [x for x in map(json.loads, t.split("\n")[:-1]) if x["kind"] == "private-event" and x["terminal"].get("stop", {}).get("cause") == "memory guard"]
            if code != 3 or kept: bad.append((n, code, kept))
            for x in own: told[("n" if x["occurrence"] == "n" else "earlier " + x["event"]) + ": refused " + who] += 1
    return "%s%s: %d runs, guard told %s, bad %s" % (name, ", stop ordered at " + after if after else "", rows, dict(sorted(told.items())), bad), bool(bad)
with ThreadPoolExecutor(4) as pool: rows = list(pool.map(one, [(c, a) for a in (None, "commit") for c in CASES]))
print("\n".join(r for r, _ in rows)); sys.exit(any(b for _, b in rows))
