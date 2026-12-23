"""older.py FROM TO IMAGE_BASE IMAGE... : drawn programs under every older profile name, both observers: exit, record and message as bytes."""
import json, random, sys
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
H = Path(__file__).resolve().parent; sys.path[:0] = [str(H), str(H.parent / "own")]
import draw; from compare import call
images = sys.argv[3:]
def one(seed):
    r = random.Random(seed ^ 77); prog = draw.draw(seed); n, bad = Counter(), []
    for profile in ("a3b-pair", r.choice(["a3a-pair", "a2-pair", "b14-pair", "b8-pair", "b15-pair", "b6-pair"])):
        g = {"W": r.choice([600, r.randint(0, 300)]), "C": r.choice([900, r.randint(0, 60)])}
        if seed % 40 == 1: g["L"] = 7
        if seed % 40 == 2: del g["W"]
        sch = {"selection": ["main", r.choice(list(prog[3]["definitions"]["main"]["sites"])), 1], "after": r.choice(["before-quote", "hold", "commit"]), "cause": "c"} if seed % 3 == 0 else None
        doc = draw.document(prog, g, sch, profile)
        if seed % 40 == 3: doc["pool"]["B"] = "x"
        for ob in ("ordinary", "linked-exact"):
            out = [call(i, doc, ob) for i in images]
            tail = out[0][1].splitlines()[-1] if out[0][0] == 0 and out[0][1] else b"{}"
            z = json.loads(tail); p = z.get("projection", {})
            n[profile + ": " + ("exit %d" % out[0][0] if out[0][0] else "before entry" if z.get("kind") == "pre-entry" else next((k for k in ("result", "failure", "stop") if k in p), "?"))] += 1
            if any(o != out[0] for o in out): bad.append((seed, profile, ob))
    return n, bad
if __name__ == "__main__":
    n, bad = Counter(), []
    with ProcessPoolExecutor(2) as p:
        for a, b in p.map(one, range(int(sys.argv[1]), int(sys.argv[2])), chunksize=4): n += a; bad += b
    print("runs on each of", len(images), "images:", sum(n.values()), "· differ:", len(bad), bad[:3])
    for k, v in sorted(n.items()): print("  %-28s %d" % (k, v))
