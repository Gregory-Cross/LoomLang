"""Eight files of a careless owner. For each: what the owner means, the owner's false claim, what bring.py says, what the checker answers. usage: eight.py CLONE NEW_FOLDER"""
import json, subprocess, sys
from pathlib import Path
R, out = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve(); out.mkdir()
def best(n, s, E):
    d = [None]*(n+1); d[s] = 0; back = {}
    for _ in range(n):
        for u, v, w in E:
            if d[u] is not None and (d[v] is None or d[u]+w < d[v]): d[v] = d[u]+w; back[v] = u
    return d, back
def file(n, s, t, E, extra=""): return f"p sp {n} {len(E)}\nn {s} s\nn {t} t\n" + "".join("a %d %d %d\n" % e for e in E) + extra
both = lambda E: [x for u, v, w in E for x in ((u,v,w),(v,u,w))]
T = [(1,2,4),(2,3,6),(3,4,5),(1,5,9),(5,4,2),(2,5,3),(3,6,7),(6,4,1)]          # the owner's roads: 1 to 4 costs 9 (1, 2, 5, 4)
C = []
def case(name, meant, n, s, t, E, note, extra="", true=None):
    d, back = best(n, s, E); p = [t]
    while p[0] != s: p.insert(0, back[p[0]])
    C.append((name, meant, file(n, s, t, E, extra), {"distance": d[t], "from_start": d[1:], "path": p}, true, note))
case("1-one-way", "roads for both ways; two of them typed one way only", 6, 1, 4, both([e for e in T if e not in ((2,5,3),(5,4,2))])+[(5,2,3),(4,5,2)], "", true=9)
case("2-missing", "one road forgotten, and the count of edges taken from the file", 6, 1, 4, both([e for e in T if e != (2,5,3)]), "", true=9)
case("3-digits", "a cost of 2 typed as 20", 6, 1, 4, both([(5,4,20) if e == (5,4,2) else e for e in T]), "", true=9)
case("4-swapped", "start and end exchanged on a map with one-way roads", 4, 4, 1, [(1,2,1),(2,3,1),(3,4,1),(4,1,9),(4,3,2),(3,1,3)], "", true=3)
case("5-units", "minutes for all roads but one, which is in hours (2 for 120)", 4, 1, 4, both([(1,2,30),(2,4,45),(1,3,2),(3,4,50)]), "", true=75)
case("6-names", "names given to the wrong numbers: Castle is 3, not 4", 4, 1, 4, both([(1,2,1),(2,3,1),(3,4,5),(1,4,3)]), "", "name 1 Harbour\nname 4 Castle\n", true=2)
E7 = both([(i, i+1, 3) for i in range(1, 40)]) + [(1, 40, 60)] ; E7 = [e for e in E7 if e != (20,21,3)] + [(20,21,30)]   # one slip in the middle of 78 edges
case("7-long", "a list of 79 edges with one slip, 30 for 3, that stands after the first forty", 40, 1, 40, E7, "", true=60)
case("8-loss", "a gain on a road (cost -4) typed without its sign", 4, 1, 4, [(1,2,5),(2,3,4),(3,4,6),(1,4,9)], "", true=7)
for name, meant, text, sol, true, _ in C:
    p, s, m = out/f"{name}.txt", out/f"{name}.json", out/f"{name}.made.json"; p.write_text(text); s.write_text(json.dumps(sol))
    a = subprocess.run([sys.executable, "examples/bring.py", "walk", str(p), str(s), str(m)], cwd=R, capture_output=True, text=True)
    b = subprocess.run([sys.executable, "examples/run.py", "09-shortest-walk", "--input", str(m)], cwd=R, capture_output=True, text=True) if m.exists() else None
    print(f"== {name}: {meant}. Claimed {sol['distance']}, true for the owner {true}\n{(a.stdout+a.stderr).strip()}\n--> {(b.stdout+b.stderr).strip() if b else ''}")
