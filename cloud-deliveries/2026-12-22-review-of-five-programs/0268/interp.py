"""Small independent interpreter of the site tree of an E3 start document (total natural arithmetic, tuples, cases, calls).
Written from EDITION.md E3-b, not from the author's model.py. Iterative over tail positions; prices every paid event.
run(doc) -> dict(result, W, C, paid, events, looks) ; looks = list of (u, v, value) read by definition 'edge'. None = option.0."""
import json, sys, collections
sys.setrecursionlimit(100000)
UNIT = (); NONE = ('case', 'option', 0, UNIT)
class Big(Exception): pass
def bits(x): return max(1, x.bit_length())
def h(x): return bits(x) if isinstance(x, int) else 1
def pool(doc):
    memo = {}
    def g(k):
        if k not in memo:
            v = doc['pool'][k]
            memo[k] = v if isinstance(v, int) else tuple(g(c) for c in v[1]) if v[0] == 'tuple' else ('case', v[1], v[3], g(v[4]))
        return memo[k]
    for k in doc['pool']: g(k)
    return memo
def istuple(x): return isinstance(x, tuple) and not (len(x) == 4 and x[0] == 'case')
def run(doc, table=None, limit=2000000):
    P = pool(doc); D = doc['program']['definitions']; ev = collections.Counter(); cost = [0, 0, 0]; looks = []
    def pay(name, w, c):
        ev[name] += 1; cost[0] += w; cost[1] += c; cost[2] += 1
        if cost[2] > limit: raise Big
    def go(d, s, env):
        while True:
            n = D[d]['sites'][s]; k = n[0]
            if k == 'local': pay('local', 1, 0); return env[n[1]]
            if k == 'literal': pay('literal', 1, 0); return P[n[1]]
            if k == 'let': env = {**env, d + '.' + s: go(d, n[1], env)}; s = n[2]; continue
            if k == 'case_of':
                v = go(d, n[1], env); hit = None
                if isinstance(v, tuple) and not istuple(v) and v[1] == n[2]:
                    for i, (tag, body) in enumerate(n[3]):
                        if tag == v[2]: hit = body; env = {**env, f'{d}.{s}.b{i}': v[3]}; break
                    if hit is None: hit = n[4]
                if hit is None: return NONE      # another choice or a non-case: none, the else is not entered
                s = hit; continue
            if k == 'call':
                a = [go(d, x, env) for x in n[2]]; pay('call', 1, 0); d = n[1]
                env = {d + '.' + p: x for p, x in zip(D[d]['parameters'], a)}; s = D[d]['root']; continue
            if k == 'tuple':
                a = tuple(go(d, x, env) for x in n[1]); pay('tuple', sum(map(h, a)) + len(a) + 1, len(a) + 1); return a
            if k == 'case': v = go(d, n[3], env); pay('case', h(v) + 2, 2); return ('case', n[1], n[2], v)
            if k == 'length':
                t = go(d, n[1], env)
                if istuple(t): pay('length', 1 + bits(len(t)), bits(len(t))); return len(t)
                pay('length', h(t) + 1, 0); return NONE
            if k == 'get':
                t = go(d, n[1], env); i = go(d, n[2], env)
                if istuple(t) and isinstance(i, int) and i < len(t):
                    pay('get', 2 + bits(i), 0)
                    if d == 'edge' and s == 's1': looks.append((env['edge.u'], i, t[i]))
                    return t[i]
                pay('get', h(t) + h(i) + 1, 0); return NONE
            if k == 'prim':
                x, y = (go(d, z, env) for z in n[2]); op = n[1]
                if not (isinstance(x, int) and isinstance(y, int)): pay(op, h(x) + h(y) + 1, 0); return NONE
                a, b = bits(x), bits(y); m = max(a, b); p = bits(2 * (a + b + 2))
                if op == 'add': pay(op, a + b + 3 * (m + 1) + 4 * p, bits(x + y)); return x + y
                if op == 'sub': z = max(0, x - y); pay(op, 2 * a + b + 4 * p + 2 * (m + 1), bits(z)); return z
                if op == 'compare': pay(op, a + b + 4 + 4 * p + (2 * m if a == b else 0), 2); return ('case', 'order', 0 if x < y else 1 if x == y else 2, UNIT)
            raise ValueError(n)
    g = P[doc['admissions'][doc['offered'][0]]] if table is None else table
    pay('entry', 1, 0); e = doc['program']['entry']
    try: r = go(e, D[e]['root'], {e + '.' + D[e]['parameters'][0]: g})
    except Big: r = 'CAPPED'
    except RecursionError: r = 'DEEP'
    return dict(result=r, W=cost[0], C=cost[1], paid=cost[2], events=ev, looks=looks)
def put(doc, table):
    """the same document with another input: a tuple of rows, each a tuple of naturals (or any natural in place of a row)"""
    d = json.loads(json.dumps(doc)); p = {k: v for k, v in d['pool'].items() if not k.startswith('row') and k != 'graph'}
    names = {json.dumps(v): k for k, v in p.items()}
    def name(x, want):
        v = x if isinstance(x, int) else ['tuple', [name(c, 'n%s' % c if isinstance(c, int) else want + '_%d' % i) for i, c in enumerate(x)]]
        s = json.dumps(v)
        if s not in names: names[s] = want; p[want] = v
        return names[s]
    if isinstance(table, int): root = name(table, 'n%d' % table)
    else:
        rows = [name(r, ('n%d' % r) if isinstance(r, int) else 'row%d' % i) for i, r in enumerate(table)]
        root = names.get(json.dumps(['tuple', rows]), 'graph'); p[root] = ['tuple', rows]
    d['pool'] = p; d['admissions'] = {'input': root}; return d
