#!/usr/bin/env python3
"""For each changed program an input on which the theorem's statement would be false, or a search that finds none.

    counter.py REPO EVALUATOR WORKDIR          EVALUATOR is the Rust one (loom-e3)

The unchanged program must refuse the same input; both are run."""
import importlib.util, itertools, json, subprocess, sys
from math import isqrt
from pathlib import Path
sys.dont_write_bytecode = True
repo, ev, work = Path(sys.argv[1]), sys.argv[2], Path(sys.argv[3]); work.mkdir(parents=True, exist_ok=True)
sys.path.insert(0, str(Path(__file__).resolve().parent)); import mutate
sp = importlib.util.spec_from_file_location("shelfrun", repo / "examples/run.py"); R = importlib.util.module_from_spec(sp); sp.loader.exec_module(R)

def go(doc, val):
    R.adapt = lambda k, x: (val, None)
    d, b, _ = R.make_start(doc, "x", {"data": 0, "grant": {"W": 10**7, "C": 10**7}})
    f = work / "s.json"; f.write_bytes(b)
    r = subprocess.run([ev, str(f)], capture_output=True, text=True)
    o = json.loads(r.stdout); return o.get("result", o.get("end"))

pr = lambda w: (max(0, w), max(0, -w))
def fin(n, s, t, E, S, T, P, path): return (n, s, t, tuple((u, v, pr(w)) for u, v, w in E), (0, tuple(S), tuple(T), tuple(map(pr, P)), tuple(path)))
pell = lambda d, x, y, a0, rs, mode=0: (d, x, y, mode, a0, tuple(rs))

def rows(d):
    a0 = isqrt(d); m, z, a, out = 0, 1, a0, []
    while True:
        m = a * z - m; z = (d - m * m) // z; a = (a0 + m) // z; out.append((m, z, a))
        if z == 1: return a0, out
def conv(a0, rs):
    p1, p, q1, q = 1, a0, 0, 1
    for _, _, a in rs[:-1]: p1, p, q1, q = p, a * p + p1, q, a * q + q1
    return (p, q) if len(rs) % 2 == 0 else (2 * p * p + 1, 2 * p * q)
def least(d, limit=20000):
    return next(((isqrt(d*y*y+1), y) for y in range(1, limit) if isqrt(d*y*y+1)**2 == d*y*y+1), None)

def model(d, a0, rs, skip):
    """The row checks, written from the program's text; `skip` leaves one out."""
    if not (a0 > 0 and a0 * a0 < d and (skip == "p2" or d < (a0+1)**2)): return False
    mp, zp, ap = 0, 1, a0
    for i, (m, z, a) in enumerate(rs):
        if m > a0 or z == 0 or a == 0 or m + mp != ap * zp: return False
        if d != m*m + zp*z and not (skip == "p5" and m < a0): return False
        if not a*z <= a0+m < (a+1)*z: return False
        last = i + 1 == len(rs)
        if last and (m, z, a) != (a0, 1, 2*a0): return False
        if not last and z <= 1 and not (skip == "p3" and m == a0): return False
        mp, zp, ap = m, z, a
    return True
def search(skip, D=40, L=4, Z=40):
    """Rows built one after the other: m is forced, a is forced by z, z runs."""
    def ext(d, a0, rs, mp, zp, ap):
        m = ap * zp - mp
        if m < 0 or m > a0 or len(rs) == L: return
        for z in ([(d - m*m) // zp] if not (skip == "p5" and m < a0) else range(1, Z)):
            if z <= 0: continue
            a = (a0 + m) // z
            if a == 0: continue
            r = rs + [(m, z, a)]
            if model(d, a0, r, skip):
                x, y = conv(a0, r); l = least(d)
                if l != (x, y): yield d, x, y, a0, r
            if z > 1: yield from ext(d, a0, r, m, z, a)
    n = 0
    for d in range(2, D):
        for a0 in range(1, isqrt(d) + 1):
            yield from ext(d, a0, [], 0, 1, a0)

a7, r7 = rows(7); p5 = next(search("p5"), None); p2 = next(search("p2"), None)
print("found by search: p2", p2, "p5", p5)
C = {
 "w1": (fin(2,1,2,[(1,2,2),(1,2,5)],[1,1],[1,1],[0,5],[2]), "shortest.0(⟨5,0⟩)", "says 5, but an edge of cost 2 leads from 1 to 2"),
 "w2": (fin(3,1,2,[(1,2,5),(1,3,0),(3,2,0)],[1]*3,[1,1,0],[0,5,0],[1]), "shortest.0(⟨5,0⟩)", "says 5, but 1-3-2 costs 0"),
 "w3": (fin(3,1,3,[(2,3,1)],[1,0,1],[1,1,1],[0,0,1],[1]), "shortest.0(⟨1,0⟩)", "says 1, but no walk leads from 1 to 3"),
 "w5": (fin(2,1,2,[(1,2,2),(1,2,1)],[1,1],[1,1],[1,2],[1]), "shortest.0(⟨2,0⟩)", "says 2, but an edge of cost 1 leads from 1 to 2"),
 "w6": ((1,1,1,((1,1,(1,0)),),(2,1,(),(1,),())), "unbounded.0(⟨⟩)", "says no lower limit, but the only edge costs +1"),
 "w7": ((2,1,2,((1,2,(1,0)),),(1,(1,1))), "no-path.0(⟨⟩)", "says no walk, but an edge leads from 1 to 2"),
 "p1": (pell(2,3,5,1,rows(2)[1]), "pell.0(⟨⟩)", "9 is not 2*25+1"),
 "p3": (pell(7,127,48,a7,r7+r7), "pell.0(⟨⟩)", "8 and 3 are smaller"),
 "p4": (pell(7,129,48,a7,r7), "pell.0(⟨⟩)", "129^2 is not 7*48^2+1"),
}
for k, f in (("p2", p2), ("p5", p5)):
    if f: C[k] = (pell(*f), "pell.0(⟨⟩)", f"least solution is {least(f[0])}")
bad = 0
for m in sorted(C):
    val, want, why = C[m]; prog = mutate.M[m][0]
    old = json.load(open(repo / "examples" / prog / "program.json")); _, new = mutate.changed(repo, m)
    a, b = go(new, val), go(old, val); ok = b != want and a == want; bad += not ok
    print(f"{m}: changed program {a}; unchanged {b}; {why}; statement false of the changed program: {ok}\n     input {val}")
# the changes that leave the statements true: what they do let through, and a search for a false yes
def doc(m): return mutate.changed(repo, m)[1]
w4 = fin(2,1,2,[(1,2,2),(1,1,0)],[1,1],[1,1],[0,2],[2,2,1])
print("w4: walk of 3 edges on 2 points, 0-loops first:", go(doc("w4"), w4), "| unchanged:", go(doc("same09"), w4), "| 2 is the distance")
print("p7: d=3, x^2-3y^2=-1 claimed with 2,1:", go(doc("p7"), pell(3,2,1,1,rows(3)[1],1)), "| unchanged:", go(doc("same10"), pell(3,2,1,1,rows(3)[1],1)))
print("p7: d=2, 1-2=-1 with 1,1:", go(doc("p7"), pell(2,1,1,1,rows(2)[1],1)), "| unchanged:", go(doc("same10"), pell(2,1,1,1,rows(2)[1],1)))
print("p2: no false yes for d < 40, up to 4 rows. By hand: the last row gives d = a0^2+z', the row before it z' <= a0+m <= 2*a0, so d < (a0+1)^2 follows")
n = 0
for d in range(2, 9):
    if isqrt(d)**2 == d: continue
    a0, rs = rows(d); x, y = conv(a0, rs)
    for a in range(0, 2*a0 + 3):
        r = rs[:-1] + [(rs[-1][0], rs[-1][1], a)]; n += 1
        u, v = go(doc("p6"), pell(d, x, y, a0, r)), go(doc("same10"), pell(d, x, y, a0, r))
        if u != v: print("p6 differs at", d, r, u, v); bad += 1
print(f"p6: {n} inputs with every last a from 0 to 2*a0+2: changed and unchanged program agree")
sys.exit(1 if bad else 0)
