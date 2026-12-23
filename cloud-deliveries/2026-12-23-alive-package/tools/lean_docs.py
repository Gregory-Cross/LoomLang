"""python3 -B lean_docs.py write FILE N FOLDER_OF_STARTS | check FILE LEAN_OUTPUT : drawn programs of edition 3's operations and the shelf, my count against the Lean text's."""
import collections, glob, json, sys
import draw
from alive import Run

if sys.argv[1] == "write":
    draw.OPS = ["add", "sub", "compare"]
    prim = draw.Draw.prim
    draw.Draw.prim = lambda self, op, env, k: prim(self, op if op in draw.OPS else self.r.choice(["add", "sub"]), env, k)
    out, seed = [json.load(open(f, encoding="utf-8")) for f in sorted(glob.glob(sys.argv[4] + "/*.start.json"))], 0
    while len(out) < 26 + int(sys.argv[3]):
        seed += 1
        d = draw.with_grant(draw.Draw(seed).program(), (600, 90)[seed % 5 == 0], 10**6, 0)
        if any(n[0] == "prim" and n[1] not in draw.OPS for f in d["program"]["definitions"].values() for n in f["sites"].values()): continue
        del d["grant"]["L"]
        d["context"]["descriptors"]["profile"] = "a3b-pair"
        d["start"] = f"drawn-{seed}"
        out.append(d)
    long = [d["start"] for d in out if len(Run(d).run().events) > 2000]      # too slow for Lean's interpreter
    out = [d for d in out if d["start"] not in long]
    print("left out, NOT RUN:", len(long))
    open(sys.argv[2], "w", encoding="utf-8").write("".join(json.dumps(d, ensure_ascii=False, separators=(",", ":")) + "\n" for d in out))
else:
    t, bad = collections.Counter(), []
    lines = [sum(1 for _ in open(f, encoding="utf-8")) for f in sys.argv[2:4]]
    if lines[0] != lines[1]: sys.exit(f"{lines[0]} starts and {lines[1]} answers: an unfinished run says nothing")
    for d, line in zip(map(json.loads, open(sys.argv[2], encoding="utf-8")), open(sys.argv[3], encoding="utf-8")):
        line = line.rstrip("\n")
        if line.startswith("refused") or line == "grounds": t[line[:60]] += 1; continue
        a = Run(d).run()
        show = lambda e: f"{e['site']} {e['values']} {e['calls']} {e['growth']}"
        checks = [e for e in a.events if e["check"]]
        want = ";".join(map(show, checks))
        if a.largest:
            b = Run(d, a.largest - 1).run()
            want += f"|live {show(b.events[-1])} {b.paid[0]} {b.paid[1]}|{b.largest}"
        else: want += "|none|0"
        t["runs"] += 1; t["checks"] += len(checks)
        if want != line: bad.append((d["start"], line[:300], want[:300]))
    print(dict(t), "differences", len(bad), *bad[:2])
    sys.exit(bool(bad))
