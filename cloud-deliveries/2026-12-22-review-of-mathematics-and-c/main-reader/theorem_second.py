"""Second implementation of the finite check behind 0298's theorem (every cycle type has a permutation with inv = maj).
Shares no code with 0298/support.py. The constants A, C, delta of a layer are MEASURED on t = identity of lengths 2, 3
and tested on random t, not taken from the formula. States are plain sets (x,h,z).
usage: python3 -I theorem_second.py [plant]     plant: the goal is asked for h = 0, z = 1"""
import random, sys
from itertools import permutations
plant = len(sys.argv) > 1; rnd = random.Random(5)
def st(w):
    n = len(w); ds = [j for j in range(1, n) if w[j-1] > w[j]]
    return sum(w[i] > w[j] for j in range(n) for i in range(j)) - sum(ds), len(ds)
def cyc(w):
    left = set(range(len(w))); out = []
    while left:
        s = min(left); c = [s]; left.discard(s); u = w[s]
        while u != s: c.append(u); left.discard(u); u = w[u]
        out.append(c)
    return out
def types(w): return sorted(map(len, cyc(w)))
def put(w, a, t, swap):
    N = len(t); big = [v if v < a else v+N for v in w]
    r = big[:a] + [v+a for v in t] + big[a:]
    if swap: v = a-1 if swap == 1 else a+N-1; r = [v+1 if y == v else v if y == v+1 else y for y in r]
    return r
def adjacent(w, a, swap): return w.index(a-1 if swap == 1 else a) in (a-1, a)
laws = {}; tests = 0
def outer(t): return any(0 in c and len(t)-1 in c for c in cyc(t))
for name in [(2,2), (3,), (3,3), (4,), (5,), (6,), (7,), "+4"]:
    L = 4 if name == "+4" else sum(name); K = set()
    for w in permutations(range(L)):
        if types(w) != ([4] if name == "+4" else list(name)): continue
        for a in range(L+1) if name in [(2,2), (3,), (3,3)] else range(1, L):
            for swap in (1, 2) if name == "+4" else (0,):
                if swap and adjacent(w, a, swap): continue
                m = {N: st(put(w, a, list(range(N)), swap)) for N in (2, 3)}
                A = m[3][0]-m[2][0]; C = m[2][0]-2*A; de = m[2][1]
                new = (a, A, C, de) not in K; K.add((a, A, C, de))
                for _ in range(20 if new else 1):       # every single (w,a) is tested at least once on a random t
                    N = rnd.randint(1, 10); t = rnd.sample(range(N), N)
                    while swap and (N < 2 or not outer(t)): N = rnd.randint(2, 10); t = rnd.sample(range(N), N)
                    D, d = st(t); r = put(w, a, t, swap); tests += 1
                    assert st(r) == (D + A*N - a*d + C, d + de)
                    if swap:
                        ex = types(t); k = next(len(c) for c in cyc(t) if 0 in c); ex.remove(k); ex.append(k+4); assert types(r) == sorted(ex)
                    else: assert types(r) == sorted(types(t) + list(name))
                    if name not in [(2,2), (3,), (3,3)]: assert outer(r)
    laws[name] = (L, K)
print("laws", {str(k): len(v[1]) for k, v in laws.items()}, "tests", tests, "wrong 0", flush=True)
ok = lambda s: abs(s[0]) <= 4 and abs(s[1]) <= 3 and abs(s[2]) <= 24
def step(S, name):
    L, K = laws[name]; out = set()
    for x, h, z in S:
        for a, A, C, de in K:
            g = h+2*A-a; q = (x+L-2*de, g, z+a*x+2*C-g*L)
            if ok(q): out.add(q)
    return frozenset(out)
def first(name):
    out = set()
    for w in permutations(range(sum(name))):
        if types(w) == list(name):
            D, d = st(w); N = len(w); out |= {q for h in range(-3, 4) for q in [(N-2*d, h, 2*D-h*N)] if ok(q)}
    return frozenset(out)
goal = lambda S: any(h == 0 and z == (1 if plant else 0) for _, h, z in S)
size = lambda n: laws[n][0]
steps = [n for n in laws if n != (3,)]
Z = [frozenset((x, h, z) for x in (-1,0,1) for h in (-1,0,1) for z in range(-6, 7) if (x-p) % 2 == 0 and (z-h*p) % 2 == 0) for p in (0, 1)]
while True:
    Y = list(Z)
    for n in steps:
        for p in (0, 1): q = (p+size(n)) % 2; Y[q] = Y[q] & step(Z[p], n)
    if Y == Z: break
    Z = Y
print("core", [len(z) for z in Z], "goals", [goal(z) for z in Z], flush=True)
# order: 2-cycles (phase 2), one single 3 at most, pairs of 3 (phase 3), then m >= 4 with growth (phase 4)
nxt = {2: [(2,2), (3,), (3,3)], 3: [(3,3)], 4: ["+4"]}; phase = lambda n, old: 4 if n == "+4" or n[0] > 3 else n[0]
todo = [(phase(n, 0), sum(n) % 2, first(n), n) for n in [(2,), (2,2), (3,), (3,3), (4,), (5,), (6,), (7,)]]; seen = set(); bad = 0
while todo and len(seen) < 3000:
    ph, p, S, how = todo.pop(); kids = nxt[ph] + [(4,), (5,), (6,), (7,)]
    if not goal(S): bad += 1; print("no goal after", how)
    if S >= Z[p] and goal(Z[p]): S = Z[p]; kids = [(3,)] if ph == 2 else []     # monotone steps: everything else stays above the core
    if (ph, S, p) in seen: continue
    seen.add((ph, S, p)); todo += [(phase(k, ph), (p+size(k)) % 2, step(S, k), (how, k)) for k in kids]
print("sets", len(seen), "open", len(todo), "without goal", bad, "COMPLETE" if not todo and not bad and all(map(goal, Z)) else "NOT COMPLETE")
