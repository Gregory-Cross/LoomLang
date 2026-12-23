"""mini.py: a second reader of resolved programs, values only (no prices). Natural = int, tuple = tuple, case = Case.
swap(doc, value) puts another input into a start; the program stays the contributor's, byte for byte."""
import copy, sys
sys.setrecursionlimit(100000)
class Case(tuple): pass
NONE = Case(('option', 0)); # tuples are plain python tuples
def nat(x): return type(x) is int
def tup(x): return type(x) is tuple
def cmp(x, y): return Case(('order', (x > y) - (x < y) + 1))
def divmod_(x, y): return (0, x) if y == 0 else divmod(x, y)
OPS = dict(add=lambda x, y: x + y, sub=lambda x, y: max(x - y, 0), mul=lambda x, y: x * y, divmod=divmod_, compare=cmp,
           shl=lambda x, y: x << y, shr=lambda x, y: x >> y, xor=lambda x, y: x ^ y)
OPS['and'] = lambda x, y: x & y; OPS['or'] = lambda x, y: x | y
class Prog:
    def __init__(s, doc):
        s.doc = doc; s.memo = {}; s.code = {}
        D = doc['program']['definitions']; s.fn = {}
        for n, d in D.items(): s.fn[n] = (d['parameters'], s.comp(n, d, d['root']))
    def lit(s, k):
        x = s.doc['pool'][k]
        if type(x) is int: return x
        if x[0] == 'natural': return int(x[2][::-1], 2)   # lowest digit first
        if x[0] == 'tuple': return tuple(s.lit(y) for y in x[1])
        return Case((x[1], x[3]))
    def comp(s, n, d, i):
        z = d['sites'][i]; t = z[0]; c = lambda j: s.comp(n, d, j)
        if t == 'literal': v = s.lit(z[1]); return lambda e: v
        if t == 'local': k = z[1]; return lambda e: e[k]
        if t == 'call':
            f = z[1]; a = [c(j) for j in z[2]]
            def call(e):
                v = [g(e) for g in a]; ps, b = s.fn[f]; return b({f + '.' + p: x for p, x in zip(ps, v)})
            return call
        if t == 'let':
            a, b, k = c(z[1]), c(z[2]), n + '.' + i
            def let(e): e = dict(e, **{k: a(e)}); return b(e)
            return let
        if t == 'prim':
            a, b, o = c(z[2][0]), c(z[2][1]), OPS[z[1]]
            def prim(e):
                x, y = a(e), b(e); return o(x, y) if nat(x) and nat(y) else NONE
            return prim
        if t == 'case_of':
            a, ch, ar, df = c(z[1]), z[2], {k: c(j) for k, j in z[3]}, c(z[4]) if z[4] is not None else (lambda e: NONE)
            def case(e):
                v = a(e)
                return ar.get(v[1], df)(e) if type(v) is Case and v[0] == ch else NONE
            return case
        if t == 'get':
            a, b = c(z[1]), c(z[2])
            def get(e):
                x, y = a(e), b(e); return x[y] if tup(x) and nat(y) and y < len(x) else NONE
            return get
        if t == 'length':
            a = c(z[1])
            def length(e): x = a(e); return len(x) if tup(x) else NONE
            return length
        if t == 'tuple': a = [c(j) for j in z[1]]; return lambda e: tuple(g(e) for g in a)
        raise ValueError(z)
    def call(s, f, *a): ps, b = s.fn[f]; return b({f + '.' + p: x for p, x in zip(ps, a)})
    def run(s, value=None):
        v = s.lit(s.doc['admissions'][s.doc['offered'][0]]) if value is None else value
        return s.call(s.doc['program']['entry'], v)
def show(v): return v if nat(v) else '⟨' + ','.join(str(show(x)) for x in v) + '⟩' if tup(v) else 'option.0(⟨⟩)' if v == NONE else str(tuple(v))
def swap(doc, value, W=10**13, C=10**11):
    d = copy.deepcopy(doc); P = Prog.__new__(Prog); P.doc = doc
    lab = {(type(P.lit(k)), P.lit(k)): k for k in d['pool']}   # one pool entry for one value: the evaluator refuses two
    def put(x):
        key = (type(x), x)
        if key in lab: return lab[key]
        k = 'z' + str(len(lab)); lab[key] = k
        if nat(x): d['pool'][k] = x if x < 2**53 else ['natural', x.bit_length(), format(x, 'b')[::-1]]
        elif type(x) is Case: d['pool'][k] = ['case', x[0], {'option': 2, 'order': 3}[x[0]], x[1], put(())]
        else: d['pool'][k] = ['tuple', [put(y) for y in x]]
        return k
    d['admissions'][d['offered'][0]] = put(value); d['grant'] = {'W': W, 'C': C}; return d
