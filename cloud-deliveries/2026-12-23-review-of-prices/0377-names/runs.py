"""Runs with values: own interpreter of L-b, L-c and L-f without stops. A name is read only through a holder, so a mark that
is too early stops the run. python runs.py random | panel <panel.jsonl of the archive>"""
import sys, random, json, collections, time
from names import *
from gen import rprog
sys.setrecursionlimit(8000)
class Stop(Exception): pass
class Jump(Exception): pass
bits = lambda n: max(1, n.bit_length())
class V:                                   # one value; cost 0: of the document
    __slots__ = ('v', 'c')
    def __init__(s, v, c=0): s.v = v; s.c = c
EMPTY = V(('t', ())); NONE = V(('c', 'option', 0, EMPTY))
class Run:
    def __init__(s, g, x, pool, marks, cap=1500):
        s.D = g['definitions']; s.g = g; s.pool = pool; s.M = marks; s.cap = cap; s.H = {}; s.k = 0; s.R = []; s.W = s.C = s.peak = 0
        s.log = []; s.jumps = 0; s.opened = 0; s.early = 0; s.why = collections.Counter(); s.x = x
    def hold(s, v): s.k += 1; s.H[s.k] = v; return s.k
    def alive(s):
        seen = {}; todo = list(s.H.values())
        while todo:
            v = todo.pop()
            if id(v) in seen: continue
            seen[id(v)] = v.c
            if v.v[0] == 't': todo += v.v[1]
            elif v.v[0] == 'c': todo.append(v.v[3])
        return sum(seen.values())
    def event(s, row, w, c, g):
        if len(s.log) >= s.cap: raise Stop('cap')
        a = s.alive(); s.log.append((row, w, c, a, sum(s.R), g)); s.W += w; s.C += c
        if g: s.peak = max(s.peak, a + sum(s.R) + g)
    def end(s, d, path, mo, env):
        for n in s.M.get((d, path, mo), ()) if s.M is not None else ():
            h = env[n]
            if h not in s.H: s.why['ended twice'] += 1; continue
            del s.H[h]; s.early += 1
    def room(s, d):
        z = s.D[d]; S = z['sites']
        def r(e):
            a = S[e]; t = a[0]
            if t in ('local', 'literal'): return 1
            if t == 'let': return max(r(a[1]), 1 + r(a[2]))
            if t == 'case_of': return max([r(a[1])] + [1 + r(b) for _, b in a[3]] + ([r(a[4])] if a[4] is not None else []))
            return max([1] + [i + r(c) for i, c in enumerate(kids(a))])
        return 1 + len(z['parameters']) + (r(z['root']) if 'root' in z else max(sum(len(pvars(p)) for p in q['patterns']) + r(q['body']) for q in z['rules']))
    def run(s):
        try:
            h = s.hold(s.x); e = s.g['entry']; s.event('entry', 1, 0, s.room(e)); s.R.append(s.room(e)); r = s.act(e, [h]); s.end_ok = len(s.H) == 1
            return 'return', s.show(s.H[r])
        except Stop as x: return str(x), None
    def show(s, v): return v.v[1] if v.v[0] == 'n' else [s.show(x) for x in v.v[1]] if v.v[0] == 't' else ['case', v.v[1], v.v[2], s.show(v.v[3])]
    def match(s, p, v):
        if p[0] == 'var': return [(p[1], v)]
        if v.v[0] != 'c' or v.v[1:3] != (p[1], p[2]): return None
        if not p[3]: return [] if v.v[3].v == ('t', ()) else None
        return s.match(p[3][0], v.v[3])
    def act(s, d, args):
        s.opened += 1
        while True:
            z = s.D[d]; env = {d + '.' + p: h for p, h in zip(z['parameters'], args)}; own = list(args); path = ('root',)
            if 'root' in z: root = z['root']; vis = env
            else:
                for i, q in enumerate(z['rules']):
                    ms = [s.match(p, s.H[h]) for p, h in zip(q['patterns'], args)]
                    if None not in ms: break
                else: raise Stop('no rule')
                vis = {'%s.r%d.%s' % (d, i, n): s.hold(v) for m in ms for n, v in m}; own += vis.values(); root = q['body']; path = ('rule', i)
            s.end(d, path, 'start', {**env, **vis})
            try: out = s.ev(d, root, path, vis, True)
            except Jump as j:
                for h in own: s.H.pop(h, None)
                args = j.args[0]; continue
            for h in own: s.H.pop(h, None)
            s.R.pop(); return out
    def ev(s, d, e, path, env, tail=False):
        a = s.D[d]['sites'][e]; t = a[0]
        if t in ('local', 'literal'):
            v = s.H[env[a[1]]] if t == 'local' else s.pool[a[1]]          # KeyError here: a read of an ended name
            s.event(t, 1, 0, 0); h = s.hold(v)
            if t == 'local': s.end(d, path, 'read', env)
            return h
        if t == 'let':
            h = s.ev(d, a[1], path + (0,), env); e2 = {**env, d + '.' + e: h}; s.end(d, path, 'let', e2)
            try: return s.ev(d, a[2], path + (1,), e2, tail)
            finally: s.H.pop(h, None)
        if t == 'case_of':
            h = s.ev(d, a[1], path + (0,), env); v = s.H[h].v
            if v[0] == 'c' and v[1] == a[2]:
                for i, (j, b) in enumerate(a[3]):
                    if j == v[2]:
                        q = s.hold(v[3]); del s.H[h]; p = path + (i + 1,); e2 = {**env, '%s.%s.b%d' % (d, e, i): q}; s.end(d, p, 'sel', e2); s.why['branch'] += 1
                        try: return s.ev(d, b, p, e2, tail)
                        finally: s.H.pop(q, None)
                del s.H[h]; p = path + (len(a[3]) + 1,); s.end(d, p, 'else', env); s.why['else'] += 1; return s.ev(d, a[4], p, env, tail)
            del s.H[h]; h = s.hold(NONE); s.end(d, path, 'outside', env); s.why['outside'] += 1; return h
        hs = [s.ev(d, c, path + (i,), env) for i, c in enumerate(kids(a))]; vs = [s.H[h] for h in hs]
        if t == 'call':
            jump = tail and a[1] == d; s.event('jump' if jump else 'call', 1, 0, 0 if jump else s.room(a[1]))
            if jump: s.jumps += 1; raise Jump(hs)
            s.R.append(s.room(a[1])); return s.act(a[1], hs)
        w1 = [bits(v.v[1]) if v.v[0] == 'n' else 1 for v in vs]; w = 1 + sum(w1); c = 0; out = NONE; k = [v.v[0] for v in vs]
        if t == 'tuple': c = 1 + len(vs); w = c + sum(w1); out = V(('t', tuple(vs)), c)
        elif t == 'case': c = 2; w = w1[0] + 2; out = V(('c', a[1], a[2], vs[0]), 2)
        elif t == 'length' and k == ['t']: n = len(vs[0].v[1]); c = bits(n); w = 1 + c; out = V(('n', n), c)
        elif t == 'get' and k == ['t', 'n']: i = vs[1].v[1]; w = 2 + bits(i); out = vs[0].v[1][i] if i < len(vs[0].v[1]) else NONE
        elif t == 'prim' and k == ['n', 'n']:
            x, y = vs[0].v[1], vs[1].v[1]; p, q = w1; m = max(p, q); pt = bits(2 * (p + q + 2))
            if a[1] == 'compare': w = p + q + 4 + 4 * pt + (2 * m if p == q else 0); c = 2; out = V(('c', 'order', (x > y) + (x >= y), EMPTY), 2)
            else:
                n = x + y if a[1] == 'add' else max(0, x - y); c = bits(n); out = V(('n', n), c)
                w = p + q + (m + 1 if a[1] == 'add' else p) + 4 * pt + 2 * (m + 1)
        s.event(a[1] if t == 'prim' else t, w, c, c); h = s.hold(out)
        for x in hs: del s.H[x]
        return h
def rvalue(r, n=3):
    k = r.random()
    if n == 0 or k < .3: return V(('n', r.randrange(6)))
    if k < .75: return V(('c', 'option', r.randrange(2), rvalue(r, n - 1) if r.random() < .8 else EMPTY))
    return V(('t', tuple(rvalue(r, n - 1) for _ in range(r.randrange(3)))))
def both(g, x, pool, last, C):
    a = Run(g, x, pool, None); b = Run(g, x, pool, last); ra = a.run()
    try: rb = b.run()
    except KeyError: C['FAULT a mark names no holder: read of an ended name, or the end of a name not begun'] += 1; return a, None, ra
    C['runs'] += 1; C['outcome ' + ra[0]] += 1; C['jumps'] += a.jumps; C['activations opened'] += a.opened; C['early ends'] += b.early; C['events'] += len(a.log)
    for k in ('branch', 'else', 'outside'): C['analyses, ' + k] += a.why[k]
    if b.why['ended twice']: C['FAULT ended twice'] += 1
    if ra != rb or [e[:3] + e[4:] for e in a.log] != [e[:3] + e[4:] for e in b.log]: C['FAULT runs differ'] += 1
    if any(q[3] > p[3] for p, q in zip(a.log, b.log)): C['FAULT last read has more alive'] += 1
    C['peak lower' if b.peak < a.peak else 'peak equal'] += 1; return a, b, ra
def redraw(i, r):
    """the 3,000 programs of the author's six families, written again from draw.py: same calls of the generator, own site names"""
    n = r.randrange(1, 7); x = r.randrange(2, 64); v = r.randrange(2, 128); f = i % 6; S = {}
    def p(a): S['q%d' % len(S)] = a; return 'q%d' % (len(S) - 1)
    lo = lambda b: p(['local', b]); li = lambda b: p(['literal', b]); ad = lambda a, b: p(['prim', 'add', [a, b]]); D = {}
    def new(name, ps, **k):
        nonlocal S; D[name] = dict(parameters=ps, sites=S, **k); S = {}
    if f == 0:
        vs = [ad(lo('main.p' if j == 0 else 'main.l%d' % (j - 1)), li('zero')) for j in range(n)]; e = lo('main.l%d' % (n - 1))
        for j in reversed(range(n)): S['l%d' % j] = ['let', vs[j], e]; e = 'l%d' % j
        new('main', ['p'], root=e)
    elif f == 1:
        S['in'] = ['let', ad(lo('main.o'), li('zero')), lo('main.in')]; S['o'] = ['let', ad(lo('main.p'), li('zero')), ad('in', 'in')]; new('main', ['p'], root='o')
    elif f == 2:
        c = p(['case_of', p(['case', 'option', (i // 6) % 2, li('zero')]), 'option', [[0, lo('main.o')]], li('one')])
        S['o'] = ['let', ad(lo('main.p'), li('zero')), c]; new('main', ['p'], root='o')
    elif f == 3:
        new('main', ['p'], root=p(['call', 't', [p(['case', 'option', 1, lo('main.p')])]])); new('t', ['p'], rules=[dict(patterns=[['con', 'option', 1, [['var', 'v']]]], body=lo('t.r0.v'))])
    elif f == 4:
        new('main', ['p'], root=p(['call', 'l', [lo('main.p')]]))
        c = p(['prim', 'compare', [lo('l.n'), li('zero')]]); j = p(['call', 'l', [p(['prim', 'sub', [lo('l.n'), li('one')]])]])
        new('l', ['n'], root=p(['case_of', c, 'order', [[1, li('zero')], [2, j]], li('zero')])); x = n
    else:
        S['c'] = ['let', p(['call', 'h', [lo('main.a')]]), p(['tuple', [lo('main.a'), lo('main.c')]])]; S['a'] = ['let', ad(lo('main.p'), li('zero')), 'c']; new('main', ['p'], root='a')
        new('h', ['x'], root=ad(lo('h.x'), li('v')))
    return f, {'entry': 'main', 'definitions': D}, x, v if v != x else v + 1000
if __name__ == '__main__':
    t0 = time.time(); pool = {'zero': V(('n', 0)), 'one': V(('n', 1))}
    if sys.argv[1] == 'random':
        r = random.Random(3770); C = collections.Counter(); J = collections.Counter(); F = {f: collections.Counter() for f in ('children', 'same child', 'select', 'let')}
        for i in range(4000):
            g = rprog(r, 8); x = rvalue(r); both(g, x, pool, draft(g), C); both(g, x, pool, author(g, 'points'), J)
            if i < 400:
                for f in F: both(g, x, pool, draft(g, f), F[f])
        for n, c in [('draft rule, 4000 random programs', C), ("author's keys (JSON, model), the same programs", J)] + [('planted ' + f, F[f]) for f in F]:
            print(n); [print('   %-80s %d' % (k, c[k])) for k in sorted(c) if 'planted' not in n or 'FAULT' in k]
    else:
        r = random.Random(377); T = collections.defaultdict(collections.Counter); C = collections.Counter(); bad = 0
        for i, line in enumerate(open(sys.argv[2])):
            q = json.loads(line); f, g, x, v = redraw(i, r); a, b, ra = both(g, V(('n', x)), {**pool, 'v': V(('n', v))}, draft(g), C)
            mine = [i, f, a.peak, b.peak, ra[1], [a.W, a.C], len(a.log), a.jumps, a.opened - 1]
            theirs = [q[k] for k in ('id', 'family', 'scope', 'last', 'value', 'paid', 'events', 'jumps', 'waiting')]
            nat = [q['native_' + s][k] for s in ('scope', 'last') for k in ('status', 'peak', 'paid', 'events')]
            if mine != theirs or nat != ['match', a.peak, [a.W, a.C], len(a.log), 'match', b.peak, [a.W, a.C], len(a.log)]: bad += 1; print('DIFFERENT', mine, theirs)
            t = T[f]; t['n'] += 1; t['improved'] += b.peak < a.peak; t['max fall'] = max(t['max fall'], a.peak - b.peak); t['events'] += len(a.log); t['jumps'] += a.jumps; t['waiting'] += a.opened - 1
        print('lines compared %d, different %d' % (i + 1, bad)); [print(f, dict(T[f])) for f in sorted(T)]
        for nm, inline in (('five additions by let', 0), ('five additions, one tree', 1)):
            S = {'z%d' % j: ['literal', 'zero'] for j in range(5)}; 
            for j in range(5): S['a%d' % j] = ['prim', 'add', [('a%d' % (j - 1) if inline and j else 'x%d' % j), 'z%d' % j]]; S['x%d' % j] = ['local', 'm.l%d' % (j - 1) if j else 'm.p']; S['l%d' % j] = ['let', 'a%d' % j, 'l%d' % (j + 1) if j < 4 else 'o']
            S['o'] = ['local', 'm.l4']; g = {'entry': 'm', 'definitions': {'m': {'parameters': ['p'], 'sites': S, 'root': 'a4' if inline else 'l0'}}}
            a, b, ra = both(g, V(('n', 20)), pool, draft(g), collections.Counter()); print(nm, 'peak scope %d, last read %d, paid %d/%d, room %d, value %s' % (a.peak, b.peak, a.W, a.C, a.room('m'), ra[1]))
    print('seconds %.0f' % (time.time() - t0))
