import rig, json, re, subprocess
from rig import lab, programs
import loops_kinds
# static tables: chain(5) and left-nested f in a recursion
for name, doc in (("chain", programs.chain(5)), ("const", loops_kinds.doc("const", 100)), ("dbl20", loops_kinds.dbl(20))):
    u, m = lab.a1_bundle.bundle(lab.raw(doc), "production", None, 0)
    t = u["program.c"].decode()
    print(name, [l[:160] for l in t.splitlines() if re.search(r"static .*\[\d+\]", l) and "=" not in l], subprocess.run(["size", str(lab.image(lab.raw(doc)))], capture_output=True, text=True).stdout.splitlines()[1])
# development: freed blocks stay until close
for n in (100, 1000, 4000):
    doc = loops_kinds.doc("const", n)
    r = rig.go(lab.image(lab.raw(doc), "development"), doc); print("development const", n, "exit", r["exit"], "rss", r["rss"], "heap", r["heap"], "blocks", r["live"]["blocks_allocated"])
# the guard's record, and the end with one W less
for w in (10**9, 4829, 4828):
    raw = lab.raw(programs.chain(63, work=w)); x = lab.run(lab.image(raw), lab.a1_emit.prepare(raw, "ordinary")[1])
    ls = x["out"].splitlines(); print("W", w, "exit", x["exit"], "lines", len(ls))
    for q in ls:
        if b"stack guard" in q or b"WorkCheck" in q:
            j = json.loads(q); term = j.get("terminal"); print("  ", j.get("kind"), j.get("activation"), "visit", j.get("visit"), "terminal", json.dumps(term)[:420])
