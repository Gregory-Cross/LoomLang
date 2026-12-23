"""price.py: own evaluator of a start document (answer, W, C, E), written from the price list in 0423 PROOFS.md ("Price formula").
Values: int | tuple | Case. Only what these programs use. run(doc, value=None) -> (answer, W, C, E); value replaces the admitted input."""
import sys
sys.setrecursionlimit(100000)
class Case:
    __slots__ = ('ch', 'i')
    def __init__(s, ch, i): s.ch, s.i = ch, i
    def __repr__(s): return f'{s.ch}.{s.i}'
    def __eq__(s, o): return isinstance(o, Case) and (s.ch, s.i) == (o.ch, o.i)
NONE = Case('option', 0); ORD = [Case('order', i) for i in range(3)]
w = lambda x: max(1, x.bit_length())
h = lambda x: w(x) if type(x) is int else 1
def run(doc, value=None):
    pool, defs = doc['pool'], doc['program']['definitions']; memo = {}; T = [0, 0, 0]
    def lit(k):
        if k not in memo:
            x = pool[k]; memo[k] = x if type(x) is int else tuple(lit(y) for y in x[1]) if x[0] == 'tuple' else Case(x[1], x[3])
        return memo[k]
    def pay(a, c, v): T[0] += a; T[1] += c; T[2] += 1; return v
    def comp(f, s):
        a = defs[f]['sites'][s]; op = a[0]
        if op == 'local': n = a[1]; return lambda e: pay(1, 0, e[n])
        if op == 'literal': v = lit(a[1]); return lambda e: pay(1, 0, v)
        if op == 'let':
            i, b, n = comp(f, a[1]), comp(f, a[2]), f+'.'+s
            def let(e): e = {**e, n: i(e)}; return b(e)
            return let
        if op == 'call':
            g, A = a[1], [comp(f, x) for x in a[2]]
            def call(e): v = [x(e) for x in A]; return pay(1, 0, ('tail', g, v))
            return call
        if op == 'case_of':
            z, ch, br, el = comp(f, a[1]), a[2], {i: comp(f, b) for i, b in a[3]}, comp(f, a[4]) if a[4] else None
            def case(e):
                v = force(z(e))
                if not isinstance(v, Case) or v.ch != ch: return NONE
                b = br.get(v.i, el); return b(e) if b else NONE
            return case
        if op in ('length', 'get'):
            A = [comp(f, x) for x in a[1:]]
            def tup(e):
                v = [force(x(e)) for x in A]; t = v[0]
                if type(t) is tuple:
                    if op == 'length': n = len(t); return pay(1+w(n), w(n), n)
                    if type(v[1]) is int and v[1] < len(t): return pay(2+w(v[1]), 0, t[v[1]])
                return pay(sum(map(h, v))+1, 0, NONE)
            return tup
        if op == 'prim':
            k, l, r = a[1], comp(f, a[2][0]), comp(f, a[2][1])
            def prim(e):
                x = force(l(e)); y = force(r(e))
                if type(x) is not int or type(y) is not int: return pay(h(x)+h(y)+1, 0, NONE)
                a, b = w(x), w(y); m = max(a, b); p = w(2*(a+b+2))
                if k == 'compare': return pay(a+b+4+4*p+(2*m if a == b else 0), 2, ORD[(x > y)+(x >= y)])
                if k == 'add': return pay(a+b+3*(m+1)+4*p, w(x+y), x+y)
                if k == 'sub': z = max(0, x-y); return pay(a+b+a+2*(m+1)+4*p, w(z), z)
                raise ValueError(k)
            return prim
        raise ValueError(op)
    code = {}
    def body(f):
        if f not in code:
            d = defs[f]
            if 'root' in d: ps = [f+'.'+p for p in d['parameters']]; r = comp(f, d['root']); code[f] = lambda v: r(dict(zip(ps, v)))
            else:
                rs = [(q['patterns'][0], comp(f, q['body'])) for q in d['rules']]
                def rules(v):
                    for p, b in rs:
                        if p[0] == 'var' or isinstance(v[0], Case) and (v[0].ch, v[0].i) == (p[1], p[2]): return b({})
                code[f] = rules
        return code[f]
    def force(v):
        while type(v) is tuple and len(v) == 3 and v[0] == 'tail': v = body(v[1])(v[2])
        return v
    T = [1, 0, 1]; x = lit(doc['admissions']['input']) if value is None else value
    return (force(body(doc['program']['entry'])([x])), *T)
