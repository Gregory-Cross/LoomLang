"""search.py DELIVERY: looks for wrong certificates that the upper-bound program accepts, by going through ALL inputs up to
what the program can see: each unknown field is split when it is first looked at (natural 0..N or not a natural; tuple of
length 0..L or no tuple). verify is searched one node at a time: a call of verify on a child is answered by the result of
the search for the child's prefix (longer by one), so the answer covers all trees. The generator of the delivery is
imported (read first); lang.py is mine. sat[p] = some node with prefix p is accepted."""
import sys, json, itertools, copy
sys.path.insert(1, sys.argv[1])
from lang import run, Unk, Con, show
from upper import upper_graph
def paths(prog, make, N, L, entry, hook):
    """all runs over all choices; yields (answer, input)"""
    path = []
    while True:
        pos = [0]
        def ask(kind):
            i = pos[0]; pos[0] += 1; n = (N if kind == 'num' else L) + 2
            if i == len(path): path.append([0, n])
            c = path[i][0]
            return (c - 1 if c else 'nonnat') if kind == 'num' else (c - 1 if c else None)
        u = make(ask); yield run(prog, u, entry, hook)[0], u
        del path[pos[0]:]
        while path and path[-1][0] + 1 == path[-1][1]: path.pop()
        if not path: return
        path[-1][0] += 1
def fixed(p):
    def make(ask):
        n = Unk(ask); a = Unk(ask); b = Unk(ask); q = Unk(ask); q.st = tuple(p); n.st = (q, a, b); return n
    return make
def solve(kind, n, r, prog):
    """returns sat for all prefixes up to depth n+1, number of runs, and whether the root accepts anything"""
    N, L, sat, runs = n + 2, max(3, r, n) + 1, {}, 0
    def hook(f, a):
        if f != 'verify': return None
        p = show(a[0])[0]
        # a prefix that the checks left partly open can only occur in a planted program: then any completion counts
        if type(p) is not list: return Con('truth', 0)
        ok = any(v for q, v in sat.items() if len(q) == len(p) and all(x == '?' or x == y for x, y in zip(p, q)))
        return Con('truth', int(ok))
    for d in range(n + 1, 0, -1):
        for p in itertools.product(range(r), repeat=d):
            ok = False
            for a, u in paths(prog, fixed(p), N, L, 'verify', hook):
                runs += 1; ok |= a == 'truth.1'
                if ok: break
            sat[p] = ok
    ok = False
    for a, u in paths(prog, Unk, N, L, 'check', hook):
        runs += 1; ok |= a == 'truth.1'
        assert a in ('truth.0', 'truth.1')
    return sat, runs, ok
def bad(kind, p):               # a pattern of one colour in p; own test
    n = len(p); R = range(1, n + 1)
    return any(p[a - 1] == p[b - 1] == p[c - 1] for a in R for b in R for c in R if (a + b == c if kind == 'schur' else a < b < c and a + c == 2 * b))
def plant(prog, which):
    p = copy.deepcopy(prog); D = p['definitions']; cmp_ = lambda T, f: [s for s, k in T.items() if k[0] == 'prim' and k[1] == 'compare' and f(k[2])]
    if which == 'prefix not compared': D['prefixeq']['root'] = 'Y'; D['prefixeq']['sites']['Y'] = ['literal', 'yes']
    if which == 'new colour not compared':
        T = D['branchchild']['sites']; [s] = cmp_(T, lambda k: T[k[1]] == ['local', 'branchchild.c']); T[s][2][1] = T[s][2][0]
    if which == 'sum not checked':
        T = D['leaf']['sites']; [s] = cmp_(T, lambda k: T[k[0]][:2] == ['prim', 'add']); T[s][2][1] = T[s][2][0]
    if which == 'depth < n+1':
        T = D['verify']['sites']; [s] = [s for s, k in T.items() if k == ['literal', 'n4']]; T[s] = ['literal', 'n5']
    return p
if __name__ == '__main__':
    print('kind n r | runs | accepts some input | the statement (no such colouring of 1..n)')
    for kind, n, r in [('schur', 1, 1), ('schur', 2, 1), ('schur', 2, 2), ('schur', 3, 2), ('schur', 4, 2), ('schur', 5, 2), ('schur', 6, 2), ('schur', 4, 3), ('vdw', 2, 1), ('vdw', 3, 1), ('vdw', 4, 2), ('vdw', 5, 2), ('vdw', 6, 2)]:
        g = json.loads(json.dumps(upper_graph(kind, n, r))); sat, runs, ok = solve(kind, n, r, g)
        true = all(bad(kind, p) for p in itertools.product(range(r), repeat=n))
        # sat[p] must hold exactly when every extension of p to length n has a pattern
        exact = all(v == (bad(kind, p) or (len(p) <= n and all(bad(kind, p + q) for q in itertools.product(range(r), repeat=n - len(p))))) for p, v in sat.items())
        print(kind, n, r, '|', runs, '|', ok, '|', true, '| every prefix right:', exact); assert ok == true and exact
    g = json.loads(json.dumps(upper_graph('schur', 4, 2)))
    for w in ('prefix not compared', 'new colour not compared', 'sum not checked', 'depth < n+1'):
        sat, runs, ok = solve('schur', 4, 2, plant(g, w))
        wrong = sum(v and not bad('schur', p) and any(not bad('schur', p + q) for q in itertools.product(range(2), repeat=max(0, 4 - len(p)))) for p, v in sat.items() if len(p) <= 4)
        print('planted', w, '| schur 4 2 |', runs, '| root accepts:', ok, '| wrongly accepted prefixes:', wrong)
