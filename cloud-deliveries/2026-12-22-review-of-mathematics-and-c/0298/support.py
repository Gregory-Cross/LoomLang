"""Finite check behind the theorem "every partition of n>=1 is the cycle type of a permutation with inv = maj" (proof: REVIEW.md).
usage: python3 -B support.py [LARGEST_N_FOR_WITNESSES=14] [plant]     plant: growth forgets the change of inv by one
A layer (w, a) is a word w of 0..L-1 with a cut a. Put round a word t of length N>=1 it gives: the first a letters of w,
then t with a added, then the other letters of w; values >= a of w get N added. Let D = inv - maj, d = number of descents,
c = large values before the cut, e = descents of w after the cut, that at the cut included. For EVERY t:
  D' = D + (2c-e) N - a d + C,   d' = d + delta.
State (x, h, z) with x = N - 2d and 2D = h N + z. The layer sends it to
  x' = x + L - 2 delta,  h' = h + 2(2c-e) - a,  z' = z + a x + 2C - h' L.   Goal: h = z = 0."""
import sys
from itertools import permutations
import numpy as np
BX, BH, BZ = 4, 3, 24          # working box; the core is sought in the smaller box CORE
CORE = 1, 1, 6
def desc(w): return [k for k in range(1, len(w)) if w[k-1] > w[k]]
def inv(w): return sum(w[i] > w[j] for i in range(len(w)) for j in range(i+1, len(w)))
def D(w): return inv(w) - sum(desc(w))
def typ(p):
    seen = set(); out = []
    for s in range(len(p)):
        l = 0
        while s not in seen: seen.add(s); s = p[s]; l += 1
        if l: out.append(l)
    return tuple(sorted(out))
def words(t): return [p for p in permutations(range(sum(t))) if typ(p) == t]
def wrap(w, a, t):
    N = len(t); f = lambda v: v if v < a else v + N
    return tuple(map(f, w[:a])) + tuple(v + a for v in t) + tuple(map(f, w[a:]))
def layers(t, cuts, grow=False, plant=False):
    out = {}
    for w in words(t):
        L = len(w)
        for a in cuts:
            c = sum(v >= a for v in w[:a]); hi = [k for k in desc(w) if k > a]; lo = [k for k in desc(w) if k < a]
            left, right = a > 0 and w[a-1] >= a, a < L and w[a] < a       # descents at the two joints, for every t
            A = 2*c - right - len(hi); C = inv(w) - sum(lo) - a*left - a*right - sum(hi); de = len(lo) + len(hi) + left + right
            if not grow: out.setdefault((a, A, C, de), (w, a, None)); continue
            # growth: exchange the values v, v+1 of the layer and of the old word where their labels meet; positions not adjacent
            i = w.index(a-1)
            if i not in (a-1, a): out.setdefault((a, A, C + (0 if plant else 1 if i < a else -1), de), (w, a, "low"))
            i = w.index(a)
            if i not in (a-1, a): out.setdefault((a, A, C + (0 if plant else -1 if i < a else 1), de), (w, a, "high"))
    return out
def apply(layer, t):
    w, a, side = layer; p = list(wrap(w, a, t)); N = len(t)
    if side:
        v = a - 1 if side == "low" else a + N - 1
        i, j = p.index(v), p.index(v + 1); p[i], p[j] = p[j], p[i]
    return tuple(p)
def inbox(s): return abs(s[0]) <= BX and abs(s[1]) <= BH and abs(s[2]) <= BZ
def move(s, key, L):
    (x, h, z), (a, A, C, de) = s, key; g = h + 2*A - a
    return x + L - 2*de, g, z + a*x + 2*C - g*L
def step(S, moves, L):
    """image of a set of states (boolean array over the box); what leaves the box is dropped"""
    out = np.zeros_like(S)
    for key in moves:
        for x in range(-BX, BX+1):
            for h in range(-BH, BH+1):
                X, H, sh = move((x, h, 0), key, L)
                if abs(X) > BX or abs(H) > BH or abs(sh) > 2*BZ: continue
                lo, hi = max(0, -sh), min(2*BZ+1, 2*BZ+1-sh)
                out[X+BX, H+BH, lo+sh:hi+sh] |= S[x+BX, h+BH, lo:hi]
    return out
def start(t):
    out = {}
    for w in words(t):
        for h in range(-BH, BH+1):
            s = (len(w) - 2*len(desc(w)), h, 2*D(w) - h*len(w))
            if inbox(s): out.setdefault(s, w)
    return out
def array(states):
    A = np.zeros((2*BX+1, 2*BH+1, 2*BZ+1), bool)
    for x, h, z in states: A[x+BX, h+BH, z+BZ] = True
    return A
def ops(plant=False):
    o = {(2, 2): (layers((2, 2), range(5)), 4), (3,): (layers((3,), range(4)), 3), (3, 3): (layers((3, 3), range(7)), 6)}
    o.update({(r,): (layers((r,), range(1, r)), r) for r in (4, 5, 6, 7)}); o["+4"] = (layers((4,), range(1, 4), True, plant), 4)
    return o
goal = lambda S: bool(S[:, BH, BZ].any())
def allowed(phase, first=False):   # order of building: 2-cycles, then at most one single 3, then pairs of 3-cycles, then longer cycles
    return {2: [(2, 2), (3,)], 3: [], 4: ["+4"]}[phase] + ([(3, 3)] if phase < 4 else []) + [(4,), (5,), (6,), (7,)]
def after(o, phase): return 4 if o == "+4" else {2: 2, 3: 3}.get(o[0], 4)
def recipe(lam):
    twos, threes = lam.count(2), lam.count(3); r = []
    if twos: r += [(2,)*((twos-1) % 2 + 1)] + [(2, 2)]*((twos-1)//2)
    if threes % 2: r.append((3,))
    r += [(3, 3)]*(threes//2)
    for m in lam:
        if m > 3: r += [((m % 4) + 4,)] + ["+4"]*(m//4 - 1)
    return r
def witness(lam, o, cache={}):
    r = recipe(lam); ones = lam.count(1)
    if not r: return tuple(range(ones))
    key = tuple(r)
    for i in range(1, len(r)+1):
        if key[:i] not in cache: cache[key[:i]] = array(start(r[0])) if i == 1 else step(cache[key[:i-1]], *o[r[i-1]])
    if not goal(cache[key]): return None
    s = (int(np.nonzero(cache[key][:, BH, BZ])[0][0]) - BX, 0, 0); path = []
    for i in range(len(r)-1, 0, -1):
        P = cache[key[:i]]; m, L = o[r[i]]; back = None
        for k, lay in m.items():
            a, A, C, de = k; x = s[0] - L + 2*de; h = s[1] - 2*A + a; q = (x, h, s[2] - a*x - 2*C + s[1]*L)
            if inbox(q) and P[q[0]+BX, q[1]+BH, q[2]+BZ]: back = (q, lay); break
        s = back[0]; path.append(back[1])
    w = start(r[0])[s]
    for lay in reversed(path): w = apply(lay, w)
    return tuple(w) + tuple(range(len(w), len(w)+ones))
if __name__ == "__main__":
    top = int(sys.argv[1]) if len(sys.argv) > 1 else 14; plant = len(sys.argv) > 2; o = ops(plant)
    print("layers", {str(k): len(m) for k, (m, _) in o.items()}, flush=True)
    core = [k for k in o if k != (3,)]; size = lambda k: 4 if k == "+4" else sum(k)
    # x = N and z = h N modulo 2, so the core has an even and an odd part, Z[0] and Z[1]
    cl = [array((x, h, z) for x in range(-CORE[0], CORE[0]+1) for h in range(-CORE[1], CORE[1]+1) for z in range(-CORE[2], CORE[2]+1)
                if x % 2 == p and (z - h*p) % 2 == 0) for p in (0, 1)]
    Z = [c.copy() for c in cl]
    while True:   # every step but the single 3 maps Z[p] onto a set that contains Z[p + size]
        Y = [z.copy() for z in Z]
        for k in core:
            for p in (0, 1): Y[(p + size(k)) % 2] &= step(Z[p], *o[k])
        if all((a == b).all() for a, b in zip(Y, Z)): break
        Z = Y
    print("core:", [int(z.sum()) for z in Z], "states; goals x =", [[int(x)-BX for x in np.nonzero(z[:, BH, BZ])[0]] for z in Z], "| kept by every step:",
          all((step(Z[p], *o[k]) >= Z[(p+size(k)) % 2]).all() for k in core for p in (0, 1)), flush=True)
    # Steps are monotone: a reached set containing its core part is safe for ever; after 2-cycles only the single 3 must still be followed.
    todo = [(after(t, 0), sum(t) % 2, array(start(t)), (t,)) for t in ((2,), (2, 2), (3,), (3, 3), (4,), (5,), (6,), (7,))]
    seen = set(); bad = []; inside = deepest = 0
    while todo:
        ph, p, S, how = todo.pop(0); nxt = allowed(ph)
        if goal(Z[p]) and (S >= Z[p]).all():
            inside += 1; S = Z[p]; nxt = [(3,)] if ph == 2 else []
        if (ph, p, S.tobytes()) in seen: continue
        seen.add((ph, p, S.tobytes())); deepest = max(deepest, len(how))
        if not goal(S): bad.append(how)
        todo += [(after(k, ph), (p + size(k)) % 2, step(S, *o[k]), how + (k,)) for k in nxt]
        if len(seen) > 5000: print("CAPPED at 5000 sets"); break
    print("sets explored:", len(seen), "arrivals containing the core:", inside, "open:", len(todo), "longest build:", deepest, "| sets without goal:", len(bad), bad[:20], flush=True)
    if not todo and not bad and all(map(goal, Z)): print("CHECK COMPLETE")
    def parts(n, lo=1):
        if n == 0: yield ()
        for p in range(lo, n+1):
            for q in parts(n-p, p): yield (p,) + q
    good = lambda w, lam: w is not None and sorted(w) == list(range(sum(lam))) and typ(w) == lam and D(w) == 0
    lams = [l for n in range(1, top+1) for l in parts(n)]; res = [good(witness(l, o), l) for l in lams]
    print("witness words judged directly:", sum(res), "good of", len(res), "partitions of n <=", top, [l for l, g in zip(lams, res) if not g][:9])
    for l in ((3,)*17, (2,)*20 + (3,)*3, (61,), (2, 3, 5, 9, 14, 30), (7,)*9, (2, 2, 3, 3, 3) + (4,)*11): print("large", l[:8], "n", sum(l), good(witness(l, o), l))
    for l in ((3, 3), (2, 3), (5, 5), (3, 3, 3)): print(l, witness(l, o))
