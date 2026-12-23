"""cover.py : exact minimum set cover. rows: sets of columns; weight(column) breaks ties (fewest columns first, then least weight).
Reductions (rows that hold another row, columns that another column covers, forced columns), split into components, then branch and bound with a dual
bound (rows are given prices whose sum is a lower bound). `limit` bounds the nodes; then the answer is reported as not proved, with its lower bound."""
import sys
sys.setrecursionlimit(10000)
BIG = 10**9
def reduce(rows, w):
    """(forced, rest rows)"""
    forced = set(); rows = set(map(frozenset, rows))
    while True:
        changed = False
        rows = sorted(rows, key=len); keep = []; hits = {}
        for r in rows:                                    # a row that holds a kept row is met with it
            cand = set().union(*[hits.get(c, ()) for c in r]) if keep else ()
            if any(keep[i] <= r for i in cand): changed = True; continue
            for c in r: hits.setdefault(c, []).append(len(keep))
            keep.append(r)
        one = {next(iter(r)) for r in keep if len(r) == 1}
        if one: forced |= one; keep = [r for r in keep if not r & one]; changed = True
        cols = {}
        for i, r in enumerate(keep):
            for c in r: cols.setdefault(c, set()).add(i)
        gone = set(); order = sorted(cols, key=lambda c: (len(cols[c]), -w[c], c))
        for c in order:
            for d in set().union(*[keep[i] for i in list(cols[c])[:1]]) - {c} - gone:
                if cols[c] <= cols[d] and (w[d], d) < (w[c], c): gone.add(c); break
        if gone: keep = [frozenset(r - gone) for r in keep]; changed = True
        rows = set(keep)
        if not changed: return forced, rows
def lower(rows, w):
    left = {}; s = 0
    for r in sorted(rows, key=len):
        for c in r: left.setdefault(c, w[c])
        m = min(left[c] for c in r)
        if m > 0:
            s += m
            for c in r: left[c] -= m
    return s
def components(rows):
    rows = list(rows); at = {}; par = list(range(len(rows)))
    def f(i):
        while par[i] != i: par[i] = par[par[i]]; i = par[i]
        return i
    for i, r in enumerate(rows):
        for c in r:
            if c in at: par[f(i)] = f(at[c])
            at[c] = i
    g = {}
    for i, r in enumerate(rows): g.setdefault(f(i), []).append(r)
    return list(g.values())
def solve(rows, weight, limit=200000):
    """(chosen columns, proved, lower bound on the number)"""
    w = {c: BIG + weight(c) for r in rows for c in r}; nodes = [0]
    def total(x): return sum(w[c] for c in x)
    def greedy(rows):
        rows = list(rows); out = set()
        while rows:
            n = {}
            for r in rows:
                for c in r: n[c] = n.get(c, 0)+1
            b = max(n, key=lambda c: (n[c], -w[c], c)); out.add(b); rows = [r for r in rows if b not in r]
        return out
    def go(rows, bound):
        """the best cover of total under `bound`, or None"""
        forced, rows = reduce(rows, w); base = total(forced)
        if base >= bound: return None
        if not rows: return forced
        parts = components(rows)
        if len(parts) > 1:
            lows = [lower(p, w) for p in parts]; out = set(forced); spent = base; rest = sum(lows)
            for p, l in sorted(zip(parts, lows), key=lambda x: len(x[0])):
                rest -= l; b = go(p, bound - spent - rest)
                if b is None: return None
                out |= b; spent += total(b)
            return out
        if base + lower(rows, w) >= bound: return None
        nodes[0] += 1
        best = None; g = forced | greedy(rows)
        if total(g) < bound: best, bound = g, total(g)
        if nodes[0] > limit: return best
        r = min(rows, key=lambda r: (len(r), sorted(r))); n = {c: sum(c in q for q in rows) for c in r}; out = set()
        for c in sorted(r, key=lambda c: (-n[c], w[c], c)):
            b = go([q - out for q in rows if c not in q], bound - base - w[c])
            out.add(c)
            if b is not None: best = forced | b | {c}; bound = total(best)
            if any(not (q - out) for q in rows): break
        return best
    rows = [frozenset(r) for r in rows if r]
    best = go(rows, float("inf")) or set()
    forced, rest = reduce(rows, w); proved = nodes[0] <= limit
    low = len(best) if proved else len(forced) + -(-lower(rest, w)//(BIG+10**6))
    assert all(best & r for r in rows)
    return best, proved, low, nodes[0]
if __name__ == "__main__":             # a trial against counting through all subsets
    import random, itertools
    for t in range(400):
        rnd = random.Random(t); n = rnd.randint(3, 11); rows = [set(rnd.sample(range(n), rnd.randint(1, min(4, n)))) for _ in range(rnd.randint(2, 14))]; w = [rnd.randint(1, 9) for _ in range(n)]
        want = min((len(x), sum(w[c] for c in x)) for k in range(n+1) for x in itertools.combinations(range(n), k) if all(set(x) & r for r in rows))
        got, ok, low, _ = solve(rows, lambda c: w[c]); assert ok and (len(got), sum(w[c] for c in got)) == want, (t, want, got)
    print("400 random small cases agree with counting through all subsets")
