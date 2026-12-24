"""The smallest states that contradict a sentence as it is written: every order of up to N calls on the text `sum` that the sentences allow."""
import sys, itertools, collections, time
from concurrent.futures import ThreadPoolExecutor
from base import *; from model import *; from watch import *
C = ["option", "order", "truth"]
N = int(sys.argv[1]); b = Bench(TREE, WORK / "small")
d = json.loads((TEXTS / "sum.json").read_text())
rows = table(b.units(d)["program.c"].decode()); image = b.image(d)
offer = dict(frame=4, input=nat(5), pool=dict(two=nat(2)), grant=(1000, 1000), schedule=None)
def scripts(m, n):
    calls = [(c, i) for c in ("step", "release", "move", "clean") for i in range(4)] + [("give", 0), ("project", 0)]
    allowed = [(c, w) for c in calls if (w := supposed(rows, offer, m, *c)) and not (c[0] == "clean" and m.cells[c[1]] is None)]
    if not n or not allowed: yield []; return
    for c, w in allowed:
        after = m.but(**w[2])
        if c[0] == "clean": after = m.but(cells=m.put(c[1], None))
        for more in scripts(after, n - 1): yield [c] + more
def one(s):
    s = s + [("end", 0)]; code, out, err, live, states = b.run(image, d, s)
    wrong, tally = [], collections.Counter(); judge(rows, offer, C, s[:-1], out, states, False, tally, wrong)
    return tally, [x for x in wrong if x[0]!="(account)"][:1]
t = time.time(); every = list(scripts(Memory([None] * 4, None, (1000, 1000)), N)); print(len(every), "orders of", N, "calls")
with ThreadPoolExecutor(6) as e: got = list(e.map(one, every))
shortest = {}
for _, w in got:
    for x in w:
        if x[0] not in shortest or len(x[1]) < len(shortest[x[0]][1]): shortest[x[0]] = x
print("contradicted:", len([1 for _, w in got if w]), "of", len(got), "%.0f s" % (time.time() - t))
for k, x in shortest.items(): print(k, x[1], "answer", x[3:5])
kept = [(s, w) for s, (_, w) in zip(every, got) if all((c == ("step", 0)) == (i == 0) for i, c in enumerate(s) if c[0] == "step" and (i == 0 or c[1] == 0)) and s[0] == ("step", 0)]
print("of these with the entry first and once:", len(kept), "contradicted:", sum(bool(w) for _, w in kept))
# the list `written` with one row twice
n = json.loads((TEXTS / "nested.json").read_text()); rn = table(b.units(n)["program.c"].decode())
twice = b.image(n, change=lambda t: re.sub(r"written\[\]=\{(\d+),(\d+),0\}", r"written[]={\1,\1,0}", t))
lit = [i for i, r in enumerate(rn) if r["op"] == "LITERAL"]; print("literal rows", lit)
for i in lit:
    code, _, err, _, st = b.run(twice, n, [("step", 0), ("step", i), ("end", 0)]); print("  written twice: step", i, "answer", st[-1]["answer"], "fault", st[-1]["fault"])

code, _, err, _, st = b.run(image, d, [("release", 0), ("end", 0)]); print("release of an empty cell, then DONE -> exit", code, repr(err), "stop", st[-1]["stop"])
for name, before, call, after in (("add", [("step", 0), ("step", 1), ("step", 2)], ("step", 3), ("step", 0)), ("literal", [("step", 0)], ("step", 2), ("step", 1)), ("project", [("step", 0), ("move", 0)], ("project", 0), ("abandon", 0))):
    for n in range(1, 40):
        x, y = (b.run(image, d, before + [("lean", n), call] + z + [("end", 0)]) for z in ([], [after]))
        k = len(before) + 2; s, z = x[4][k], y[4][-1]
        print("  storage refused at request %2d of %-8s answer %d stop %d resource %s prefix %d -> DONE gives exit %d; one more call (%s %d) and DONE gives exit %d" % (n, name, s["answer"], s["stop"], s["resource"], s["prefix"], x[0], *after, y[0]))
        if s["answer"] == 1: break
