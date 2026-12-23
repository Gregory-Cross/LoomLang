"""Writes SELFCHECK-start.json: ONE start, ONE 17x17 table. Returns 1 only if the table has 17 rows of 17 entries, zero diagonal, symmetric
entries 0/1, and no four vertices with all six entries 1 and no four with all six entries 0. In readable form:
main(g)       = if length(g)=17 then (if table(g,17)=1 then (if four(g,range(17,nil),4,1)=0 then (if four(g,range(17,nil),4,0)=0 then 1 else 0) else 0) else 0) else 0
table(g,u)    = if u=0 then 1 else let q=u-1 in if length(g[q])=17 then (if row(g,q,q)=1 then table(g,q) else 0) else 0
row(g,u,v)    = if v=0 then (if g[u][u]=0 then 1 else 0) else let q=v-1 in let a=g[u][q] in if a<2 then (if a=g[q][u] then row(g,u,q) else 0) else 0
range(n,p)    = if n=0 then p else let q=n-1 in range(q,cons(q,p))
keep(g,u,p,c) = the entries v of list p, in order, with g[u][v]=c
four(g,p,k,c) = if k=0 then 1 else case p of nil: 0; cons(u,t): if four(g,keep(g,u,t,c),k-1,c)=1 then 1 else four(g,t,k,c)
four is 1 exactly when p holds k vertices with all pairs coloured c (either the first vertex is used or it is not)."""
import json, sys
class Def:
    def __init__(s, name, params): s.name, s.params, s.sites = name, params, {}
    def new(s, node): k = f's{len(s.sites) + 1}'; s.sites[k] = node; return k
def V(n): return lambda d: d.new(['local', n if '.' in n else f'{d.name}.{n}'])
def N(k): return lambda d: d.new(['literal', k if isinstance(k, str) else f'n{k}'])
def G(t, i): return lambda d: d.new(['get', t(d), i(d)])
def LEN(t): return lambda d: d.new(['length', t(d)])
def P(op, a, b): return lambda d: d.new(['prim', op, [a(d), b(d)]])
def CALL(f, *a): return lambda d: d.new(['call', f, [x(d) for x in a]])
def CONS(a, b): return lambda d: d.new(['case', 'list', 1, d.new(['tuple', [a(d), b(d)]])])
def LET(x, body):
    def go(d): s = d.new(None); i = x(d); d.sites[s] = ['let', i, body(V(f'{d.name}.{s}'))(d)]; return s
    return go
def IF(a, tag, b, yes, no): return lambda d: d.new(['case_of', P('compare', a, b)(d), 'order', [[tag, yes(d)]], no(d)])
def LIST(p, nil, cons):
    def go(d): s = d.new(None); i = p(d); d.sites[s] = ['case_of', i, 'list', [[0, nil(d)], [1, cons(V(f'{d.name}.{s}.b1'))(d)]], None]; return s
    return go
LESS, EQ = 0, 1; D = {}
def define(name, params, body): d = Def(name, params); r = body(d); D[name] = dict(parameters=params, sites=d.sites, root=r)
g, u, v, n, p, k, c = map(V, 'guvnpkc'); full = lambda: CALL('range', N(17), N('nil'))
define('main', ['g'], IF(LEN(g), EQ, N(17), IF(CALL('table', g, N(17)), EQ, N(1), IF(CALL('four', g, full(), N(4), N(1)), EQ, N(0), IF(CALL('four', g, full(), N(4), N(0)), EQ, N(0), N(1), N(0)), N(0)), N(0)), N(0)))
define('table', ['g', 'u'], IF(u, EQ, N(0), N(1), LET(P('sub', u, N(1)), lambda q: IF(LEN(G(g, q)), EQ, N(17), IF(CALL('row', g, q, q), EQ, N(1), CALL('table', g, q), N(0)), N(0)))))
define('row', ['g', 'u', 'v'], IF(v, EQ, N(0), IF(G(G(g, u), u), EQ, N(0), N(1), N(0)), LET(P('sub', v, N(1)), lambda q: LET(G(G(g, u), q), lambda a: IF(a, LESS, N(2), IF(a, EQ, G(G(g, q), u), CALL('row', g, u, q), N(0)), N(0))))))
define('range', ['n', 'p'], IF(n, EQ, N(0), p, LET(P('sub', n, N(1)), lambda q: CALL('range', q, CONS(q, p)))))
define('keep', ['g', 'u', 'p', 'c'], LIST(p, N('nil'), lambda e: IF(G(G(g, u), G(e, N(0))), EQ, c, CONS(G(e, N(0)), CALL('keep', g, u, G(e, N(1)), c)), CALL('keep', g, u, G(e, N(1)), c))))
define('four', ['g', 'p', 'k', 'c'], IF(k, EQ, N(0), N(1), LIST(p, N(0), lambda e: IF(CALL('four', g, CALL('keep', g, G(e, N(0)), G(e, N(1)), c), P('sub', k, N(1)), c), EQ, N(1), N(1), CALL('four', g, G(e, N(1)), k, c)))))
S = {x * x % 17 for x in range(1, 17)}; pool = {f'n{x}': x for x in (0, 1, 2, 4, 17)}
pool.update(empty=['tuple', []], none=['case', 'option', 2, 0, 'empty'], nil=['case', 'list', 2, 0, 'empty'])
for i in range(17): pool[f'row{i}'] = ['tuple', [f'n{int((j - i) % 17 in S)}' for j in range(17)]]
pool['graph'] = ['tuple', [f'row{i}' for i in range(17)]]
doc = dict(batch='REVIEW0268', start='selfcheck', context=dict(admission='paper', admission_map='M0', build='paper-only', descriptors=dict(canonical='K0', hash='H0', profile='a3b-pair'), export='b', program='ramsey17-selfcheck', schedule='no-external-interruption', scope='serial-root'),
    pool=pool, admissions=dict(input='graph'), offered=['input'], grant=dict(W=1000000, C=1000000), declarations=[['list', 2]], program=dict(entry='main', definitions=D), selection=['main', 'entry', 1], builtin_pool=['empty', 'none'])
open(sys.argv[1], 'w').write(json.dumps(doc, separators=(',', ':')) + '\n'); print(sum(len(d['sites']) for d in D.values()), 'sites')
