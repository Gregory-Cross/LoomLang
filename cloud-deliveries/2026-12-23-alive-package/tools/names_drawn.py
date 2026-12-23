"""python3 -B names_drawn.py FIRST COUNT : on drawn programs, is scope >= tail >= last at every single check, not only at the largest?"""
import sys
from draw import Draw, with_grant
from names import Names

worse, checks, ratios = 0, 0, []
for seed in range(int(sys.argv[1]), int(sys.argv[1]) + int(sys.argv[2])):
    doc = with_grant(Draw(seed).program(), 1500, 10**6, 10**6)
    a, b, c = [Names(doc, r).run() for r in ("scope", "tail", "last")]
    for x, y, z in zip(a.events, b.events, c.events):
        s, t, u = [e["values"] + e["calls"] + e["growth"] for e in (x, y, z)]
        checks += 1
        worse += not s >= t >= u
    ratios.append((a.largest / c.largest, b.largest / c.largest))
for k, n in enumerate(("scope", "tail")):
    r = sorted(x[k] for x in ratios)
    print(f"{n} against last: median {r[len(r) // 2]:.2f}, most {r[-1]:.1f}")
print(f"{len(ratios)} programs, {checks} events, {worse} where a looser rule asked more")
