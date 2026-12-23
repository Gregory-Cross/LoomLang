"""usage: future.py SRC REF SHARED : START-PROPOSED-FUTURE.json with divmod and mul replaced by calls of E3 helper definitions; writes START-FUTURE-E3.json."""
import sys, json, copy, collections
S, REF, SH = sys.argv[1:4]; sys.path.insert(0, SH); import refrun, tree
from tree import build, put, show, pool_value
F = json.load(open(S + '/START-PROPOSED-FUTURE.json')); fut = build(F)
def e3(d0, rename=True, profile=True):
    d = copy.deepcopy(d0); D = d['program']['definitions']; n = collections.Counter()
    name = {v: k for k, v in d['pool'].items() if type(v) is int}
    for v in 0, 1: name.setdefault(v, 'p%d' % len(d['pool'])); d['pool'].setdefault(name[v], v)
    if rename:
        for f in D.values():
            for k, e in f['sites'].items():
                if e[0] == 'prim' and e[1] in ('divmod', 'mul'): n[e[1]] += 1; f['sites'][k] = ['call', dict(divmod='divide', mul='times')[e[1]], e[2]]
        L = lambda f, x: ['local', f + '.' + x]
        def add(f, params, body):                       # nested lists -> sites, one fresh site per written occurrence
            sites = {}
            def go(e):
                k = 's%d' % len(sites); sites[k] = None
                if type(e) is int: v = ['literal', name[e]]
                elif type(e) is str: v = ['local', f + '.' + e]
                elif e[0] == 'cmp': v = ['case_of', go(('prim', 'compare', e[1], e[2])), 'order', [[j, go(x)] for j, x in enumerate(e[3:])], None]
                elif e[0] == 'tuple': v = ['tuple', [go(x) for x in e[1:]]]
                else: v = [e[0], e[1], [go(x) for x in e[2:]]]
                sites[k] = v; return k
            root = go(body); D[f] = dict(parameters=params, sites=sites, root=root)
        step = ('call', 'divideloop', ('prim', 'sub', 'n', 'd'), 'd', ('prim', 'add', 'q', 1))
        add('divide', ['n', 'd'], ('call', 'divideloop', 'n', 'd', 0))
        add('divideloop', ['n', 'd', 'q'], ('cmp', 'n', 'd', ('tuple', 'q', 'n'), step, step))
        tl = ('call', 'timesloop', 'a', ('prim', 'sub', 'b', 1), ('prim', 'add', 'acc', 'a'))
        add('timesloop', ['a', 'b', 'acc'], ('cmp', 'b', 0, tl, 'acc', tl))
        up, dn = ('call', 'timesloop', 'a', 'b', 0), ('call', 'timesloop', 'b', 'a', 0)
        add('times', ['a', 'b'], ('cmp', 'a', 'b', dn, up, up))
    if profile: d['context']['descriptors']['profile'] = 'a3b-pair'
    d['grant'] = dict(W=10**6, C=10**6); return d, n
for r, p in (0, 0), (0, 1), (1, 0): x = refrun.run(REF, e3(F, r, p)[0]); print('primitives replaced' if r else 'primitives kept', '; profile a3b-pair' if p else '; profile kept', '->', x.get('error') or x.get('ending'))
G, n = e3(F); g = build(G); v = pool_value(G['pool'], G['admissions']['H']); r = g(v); e = refrun.run(REF, G); print('sites changed', dict(n), 'definitions added divide, divideloop, times, timesloop')
assert e['ending'] == 'return' and (e['result'], e['W'], e['C'], e['paid']) == (show(r[0]), *r[1:]), (e, r)
print('evaluator: result', e['result'], 'W', e['W'], 'C', e['C'], 'paid', e['paid'], dict(e['events']))
G['grant'] = dict(W=e['W'], C=e['C']); G['start'] = 'FUTURE-E3-48-18'; G['batch'] = 'R0280'
for w, c in (0, 0), (1, 0), (0, 1): print('  grant', e['W'] - w, e['C'] - c, refrun.run(REF, dict(G, grant=dict(W=e['W'] - w, C=e['C'] - c)))['ending'])
open('START-FUTURE-E3.json', 'w').write(json.dumps(G, ensure_ascii=False, separators=(',', ':')) + '\n'); assert refrun.run(REF, json.load(open('START-FUTURE-E3.json')))['result'] == e['result']
# explanation: price of every operation, proposed row against (call + helper body); the argument reads are the same on both sides
def one(f, x, y):
    d = copy.deepcopy(G); d['program']['entry'] = f; env = build(dict(d, program=dict(entry='w', definitions=dict(d['program']['definitions'], w=dict(parameters=['r'], root='s0', sites=
        {'s0': ['call', f, ['s1', 's4']], 's1': ['get', 's2', 's3'], 's2': ['local', 'w.r'], 's3': ['literal', Z0], 's4': ['get', 's5', 's6'], 's5': ['local', 'w.r'], 's6': ['literal', Z1]})))))
    r, w, c, n = env(('t', x, y)); return w - (1 + 2 + 3 + 2 + 3), c, n - 7          # entry, two reads and one get for each argument
Z0, Z1 = (next(k for k, x in G['pool'].items() if x == y) for y in (0, 1)); assert not isinstance(G['pool'][Z0], list)
log = []; om, od = tree.mul, tree.divmod_
def wrap(f, name):
    def h(x, y): w, c, n = tree.M; r = f(x, y); log.append((name, x, y, tree.M[0] - w, tree.M[1] - c)); return r
    return h
tree.mul, tree.divmod_ = wrap(om, 'times'), wrap(od, 'divide'); fu = build(F); x = fu(v); tree.mul, tree.divmod_ = om, od; dw = dc = 0
for name, a, b, w, c in log:
    W, C, N = one(name, a, b); dw += W - w; dc += C - c; print('  %-6s(%2d,%2d) proposed row W=%d C=%d ; helper call W=%d C=%d paid=%d' % (name, a, b, w, c, W, C, N))
print('proposed', x[1:3], '+ sum of differences', (dw, dc), '=', (x[1] + dw, x[2] + dc)); assert (x[1] + dw, x[2] + dc) == r[1:3]
# all small pairs: same certificate as the proposed form; price against the delivered subtraction producer
prod = build(json.load(open(S + '/START-SUB-48-18.json'))); t = collections.Counter()
for a in range(61):
    for b in range(61):
        p, q, s = g(('t', a, b)), fut(('t', a, b)), prod(('t', a, b)); assert p[0] == q[0]; t.update(e3W=p[1], e3C=p[2], proposedW=q[1], proposedC=q[2], subtractionW=s[1], subtractionC=s[2], e3_cheaper_than_subtraction=p[1] < s[1])
print('3,721 pairs, same certificates as the proposed form:', dict(t))
for a, b in (0, 0), (13, 8), (60, 1), (1, 60), (59, 60), (2, 1): y = refrun.run(REF, put(G, ('t', a, b))); p = g(('t', a, b)); assert (y['result'], y['W'], y['C']) == (show(p[0]), p[1], p[2]); print('  evaluator', (a, b), y['result'], y['W'], y['C'])
B = copy.deepcopy(G); s = B['program']['definitions']['divideloop']['sites']; k = next(k for k, x in s.items() if x[0] == 'case_of')
s[k][3][1][1] = 'e'; s['e'] = ['tuple', ['e1', 'e2']]; s['e1'] = ['local', 'divideloop.q']; s['e2'] = ['local', 'divideloop.n']
reach = set()
def walk(q):
    reach.add(q); x = s[q]
    for y in ([x[1]] + [z[1] for z in x[3]] if x[0] == 'case_of' else x[2] if x[0] in ('prim', 'call') else x[1] if x[0] == 'tuple' else []): walk(y)
walk(B['program']['definitions']['divideloop']['root'])
for q in set(s) - reach: del s[q]
Q = put(B, ('t', 48, 18)); Q['grant'] = dict(W=20000, C=20000)      # the fault never ends: a small grant is the bound
y = refrun.run(REF, Q); print('planted (n = d answered as n < d) on (48,18), grant 20000/20000:', y.get('error') or (y.get('ending'), y.get('result'), y['W'])); assert y.get('result') != e['result']
