"""margin.py HERE FIRST N : with a runtime that tells the length of each line it prepares (H) and prints (P), the largest H-P of one event."""
import sys; sys.path.insert(0, sys.argv[1])
from look import *
import random_starts, random
from collections import Counter
worst = {}; n = Counter()
def longer(d, k, r):
    s = json.dumps(d, ensure_ascii=False)
    for a in ("n%d" % j for j in range(40)): s = s.replace('"%s"' % a, '"%s"' % (a + "x" * k)).replace('.%s"' % a, '.%s"' % (a + "x" * k)).replace(".%s.b" % a, ".%s.b" % (a + "x" * k))
    return json.loads(s)
ck = load(sys.argv[4])
def runit(d):
    raw = a1_emit.written(d)
    try: t = lab.text(raw)
    except Exception as e: n["no text"] += 1; return
    im, w = image(raw, t)
    if im is None: n["no image"] += 1; return
    for o in lab.OBSERVERS:
        g = lab.run(im, a1_emit.prepare(raw, o)[1], timeout=60); h = {}; n["runs", g[0]] += 1
        ok, rec = ck.examine(t, d, o)
        if ok: n["yes", rec == g[1]] += 1
        for l in g[2].decode(errors="replace").splitlines():
            x = l.split()
            if len(x) > 2 and x[0] == "H": h[x[1]] = int(x[2])
            elif len(x) == 5 and x[0] == "P" and x[1] in h:
                op = l and t.decode().split("node nodes[]={\n")[1].split("\n")[int(x[1])].split(",")[3]; diff = h.pop(x[1]) - int(x[2]); n["pairs"] += 1
                if diff > worst.get(op, (-10**9,))[0]: worst[op] = (diff, d["start"], o, int(x[2]))
for s in range(int(sys.argv[2]), int(sys.argv[2]) + int(sys.argv[3])):
    d = random_starts.make(s, ["add", "sub", "compare"], "a3b-pair" if s % 4 else "a3a-pair", big=s % 3 == 0); runit(longer(d, [0, 0, 1, 2000][s % 4], None))
print(dict(n)); print(*worst.items(), sep="\n")
