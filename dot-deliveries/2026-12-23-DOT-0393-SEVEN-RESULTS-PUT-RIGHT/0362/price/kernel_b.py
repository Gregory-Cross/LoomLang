"""Own code of the review of 0312, written from EDITION.md E3-b to E3-e. Nothing of the author's is imported.
 run(doc)      one concrete run: status, committed (W,C,N), result width, visit counts of priced sites
 Kernel(doc)   own abstract rules. A natural is an interval; each arithmetic row is priced by looping over ALL width pairs,
               so the tariff is written down as in the edition's table and needs no monotonicity lemma
 make / verify own certificate and own small checker. verify allows a claim to be looser than the recomputed row, never tighter
Values: int | ('t',(v,..)) | ('c',choice,number,v).  Domains: frozenset of ('n',lo,hi) | ('t',(D,..)) | ('c',choice,number,D)."""
import sys
from guard_io import tree, Cap, Refused
def bits(n): return max(1, n.bit_length())
UNIT = ('t', ()); NONE = ('c', 'option', 0, UNIT)
def h(v): return bits(v) if type(v) is int else 1
def tariff(op, a, b):                       # work of the three natural rows; a,b widths
    m = max(a, b); T = 4*bits(2*(a+b+2))
    if op == 'add': return a+b+(m+1)+T+2*(m+1)
    if op == 'sub': return a+b+a+T+2*(m+1)
    return a+b+3+T+1+(2*m if a == b else 0)
# ---------------------------------------------------------------- concrete runs
class Unmatched(Exception): pass
class Stop(Exception): pass
def pool_value(doc):
    memo = {}
    def g(k):
        if k not in memo:
            x = doc['pool'][k]
            memo[k] = (x if type(x) is int else int(x[2][::-1], 2) if x[0] == 'natural' else
                       ('t', tuple(map(g, x[1]))) if x[0] == 'tuple' else ('c', x[1], x[3], g(x[4])))
        return memo[k]
    return g
def match(p, v, bind, pre):
    if p[0] == 'var': bind[pre+p[1]] = v; return True
    if type(v) is int or v[0] != 'c' or v[1] != p[1] or v[2] != p[2]: return False
    return match(p[3][0], v[3], bind, pre) if p[3] else v[3] == UNIT
class Run:
    def __init__(s, doc, maxevents=20000):
        s.doc = doc; s.D = doc['program']['definitions']; s.lit = pool_value(doc); s.p = [0, 0, 0]; s.vis = {}; s.max = maxevents
        s.G = (doc['grant']['W'], doc['grant']['C']); sch = doc['context']['schedule']
        s.sch = None if isinstance(sch, str) else (tuple(sch['selection'][:2]), sch['selection'][2], sch['after'])
    def pay(s, d, o, w, c):
        k = (d, o); s.vis[k] = s.vis.get(k, 0)+1
        here = s.sch[2] if s.sch and s.sch[0] == k and s.sch[1] == s.vis[k] else None
        if here == 'before-quote': raise Stop('external')
        if s.p[0]+w > s.G[0]: raise Stop('work')
        if s.p[1]+c > s.G[1]: raise Stop('construction')
        if here == 'hold': raise Stop('external')
        s.p[0] += w; s.p[1] += c; s.p[2] += 1
        if here: raise Stop('external')
        if s.p[2] > s.max: raise OverflowError
    def call(s, d, args):
        D = s.D[d]
        if 'root' in D: return s.ev(d, D['root'], {d+'.'+p: v for p, v in zip(D['parameters'], args)})
        for i, r in enumerate(D['rules']):
            b = {}
            if all(match(p, v, b, '%s.r%d.' % (d, i)) for p, v in zip(r['patterns'], args)): return s.ev(d, r['body'], b)
        raise Unmatched
    def ev(s, d, o, e):
        n = s.D[d]['sites'][o]; k = n[0]; sub = lambda x: s.ev(d, x, e)
        if k == 'local': s.pay(d, o, 1, 0); return e[n[1]]
        if k == 'literal': s.pay(d, o, 1, 0); return s.lit(n[1])
        if k == 'let': v = sub(n[1]); return s.ev(d, n[2], {**e, d+'.'+o: v})
        if k == 'case_of':
            v = sub(n[1])
            if type(v) is int or v[0] != 'c' or v[1] != n[2]: return NONE
            for i, (j, b) in enumerate(n[3]):
                if j == v[2]: return s.ev(d, b, {**e, '%s.%s.b%d' % (d, o, i): v[3]})
            return sub(n[4])
        if k == 'call': a = [sub(x) for x in n[2]]; s.pay(d, o, 1, 0); return s.call(n[1], a)
        if k == 'tuple': a = tuple(sub(x) for x in n[1]); s.pay(d, o, sum(map(h, a))+len(a)+1, len(a)+1); return ('t', a)
        if k == 'case': v = sub(n[3]); s.pay(d, o, h(v)+2, 2); return ('c', n[1], n[2], v)
        if k == 'length':
            v = sub(n[1])
            if type(v) is int or v[0] != 't': s.pay(d, o, h(v)+1, 0); return NONE
            j = len(v[1]); s.pay(d, o, 1+bits(j), bits(j)); return j
        x, y = map(sub, n[2] if k == 'prim' else n[1:])
        if k == 'get':
            if type(x) is int or x[0] != 't' or type(y) is not int: s.pay(d, o, h(x)+h(y)+1, 0); return NONE
            if y < len(x[1]): s.pay(d, o, 2+bits(y), 0); return x[1][y]
            s.pay(d, o, h(x)+h(y)+1, 0); return NONE
        if type(x) is not int or type(y) is not int: s.pay(d, o, h(x)+h(y)+1, 0); return NONE
        if n[1] == 'compare': s.pay(d, o, tariff('compare', bits(x), bits(y)), 2); return ('c', 'order', (x > y)+(x >= y), UNIT)
        r = x+y if n[1] == 'add' else max(0, x-y); s.pay(d, o, tariff(n[1], bits(x), bits(y)), bits(r)); return r
def run(doc, inp=None, maxevents=20000):
    if doc['offered'][0] not in doc['admissions'] or not {'W', 'C'} <= set(doc['grant']): return 'pre-entry', (0, 0, 0), None, {}
    s = Run(doc, maxevents); E = doc['program']['entry']; v = s.lit(doc['admissions'][doc['offered'][0]]) if inp is None else inp
    try: s.pay(E, 'entry', 1, 0); r = s.call(E, [v]); st, w = 'return', h(r)
    except Unmatched: st, w = 'unmatched', None
    except Stop as x: st, w = str(x), None
    return st, tuple(s.p), w, s.vis
# ---------------------------------------------------------------- abstract rules
class Unknown(Exception): pass
fuel=0
def reset():
    global fuel
    fuel=150000
def cost(value):
    global fuel
    try:n=tree(value,4096,64)
    except (Cap,Refused) as e:raise Unknown(str(e))
    fuel-=n
    if fuel<0:raise Unknown("allocation-cap")
def bounded(D):
    cost(D)
    if len(D)>128:raise Unknown("domain-cap")
    return D
def budget(n):
    global fuel
    fuel-=n
    if fuel<0:raise Unknown("width/product/step cap")
D0 = frozenset([UNIT]); DN = frozenset([('c', 'option', 0, D0)])
def hs(D): return min(bits(x[1]) if x[0] == 'n' else 1 for x in D), max(bits(x[2]) if x[0] == 'n' else 1 for x in D)
def dom(v):
    cost(v)
    return bounded(frozenset([('n', v, v) if type(v) is int else ('t', tuple(map(dom, v[1]))) if v[0] == 't' else ('c', v[1], v[2], dom(v[3]))]))
def blur(D):                                 # keep skeleton, tags and widths; forget digits
    cost(D)
    return bounded(frozenset(('n', 0 if x[1] < 2 else 1 << bits(x[1])-1, (1 << bits(x[2]))-1) if x[0] == 'n' else
                     ('t', tuple(map(blur, x[1]))) if x[0] == 't' else ('c', x[1], x[2], blur(x[3])) for x in D))
def member(v, D):
    return any((x[0] == 'n' and type(v) is int and x[1] <= v <= x[2]) or (type(v) is not int and x[0] == v[0] and (
        len(v[1]) == len(x[1]) and all(map(member, v[1], x[1])) if v[0] == 't' else v[1:3] == x[1:3] and member(v[3], x[3]))) for x in D)
def hull(*b):                                # b: None or ((W,C,N) low, (W,C,N) high)
    b = [x for x in b if x]; return b and (tuple(map(min, zip(*(x[0] for x in b)))), tuple(map(max, zip(*(x[1] for x in b))))) or None
def seqadd(p, q): return p and q and tuple(tuple(map(sum, zip(x, y))) for x, y in zip(p, q)) or None
def ev(w0, c0=0, w1=None, c1=None): return ((w0, c0, 1), (w0 if w1 is None else w1, c0 if c1 is None else c1, 1))
def classes(x):                              # split an interval by width
    for w in range(bits(x[1]), bits(x[2])+1): yield w, max(x[1], 0 if w == 1 else 1 << w-1), min(x[2], (1 << w)-1)
def arith(op, x, y):
    P = None; R = set()
    if x[0] != 'n' or y[0] != 'n':
        a, b = hs([x]), hs([y]); return DN, ev(a[0]+b[0]+1, 0, a[1]+b[1]+1, 0)
    budget((bits(x[2])-bits(x[1])+1)*(bits(y[2])-bits(y[1])+1))
    for a, l, u in classes(x):
        for b, s, t in classes(y):
            if op == 'compare':
                P = hull(P, ev(tariff(op, a, b), 2)); R |= {j for j, c in enumerate((l < t, max(l, s) <= min(u, t), u > s)) if c}
            else:
                lo, hi = (l+s, u+t) if op == 'add' else (max(0, l-t), max(0, u-s))
                P = hull(P, ev(tariff(op, a, b), bits(lo), None, bits(hi)))
    if op == 'compare': return frozenset(('c', 'order', j, D0) for j in R), P
    return frozenset([('n', x[1]+y[1], x[2]+y[2]) if op == 'add' else ('n', max(0, x[1]-y[2]), max(0, x[2]-y[1]))]), P
def fetch(t, i):
    if t[0] != 't' or i[0] != 'n': a, b = hs([t]), hs([i]); return DN, ev(a[0]+b[0]+1, 0, a[1]+b[1]+1, 0)
    R = frozenset().union(*(F for k, F in enumerate(t[1]) if i[1] <= k <= i[2]))
    return R | (DN if i[2] >= len(t[1]) else frozenset()), ev(2+bits(i[1]), 0, 2+bits(i[2]), 0)
def size(t):
    if t[0] != 't': a = hs([t]); return DN, ev(a[0]+1, 0, a[1]+1, 0)
    j = len(t[1]); return frozenset([('n', j, j)]), ev(1+bits(j), bits(j))
def pmatch(p, D, b, pre):                    # (possible, certain); b collects possible bindings
    cost(D)
    if p[0] == 'var': b[pre+p[1]] = b.get(pre+p[1], frozenset()) | D; return bool(D), True
    may, sure = False, True
    for x in D:
        c = {}
        if x[0] != 'c' or x[1] != p[1] or x[2] != p[2]: ok = (False, False)
        elif p[3]: ok = pmatch(p[3][0], x[3], c, pre)
        else: ok = (UNIT in x[3], x[3] == D0)
        may |= ok[0]; sure &= ok[1]
        if ok[0]:
            for k, V in c.items(): b[k] = b.get(k, frozenset()) | V
    return may, sure
Z = ((0, 0, 0), (0, 0, 0))
class Kernel:                                # a summary is (R, S, F): results, price if it returns, price if unmatched
    def __init__(s, doc, cap=50000): s.D = doc['program']['definitions']; s.lit = pool_value(doc); s.n = cap
    def body(s, d, args, look):
        D = s.D[d]
        if 'root' in D: return s.ex(d, D['root'], {d+'.'+p: v for p, v in zip(D['parameters'], args)}, look)
        outs = []
        for i, r in enumerate(D['rules']):
            b = {}; ms = [pmatch(p, V, b, '%s.r%d.' % (d, i)) for p, V in zip(r['patterns'], args)]
            if all(m[0] for m in ms): outs.append(s.ex(d, r['body'], b, look))
            if all(m[1] for m in ms): break
        else: outs.append((frozenset(), None, Z))
        return s.either(outs)
    def either(s, outs): return bounded(frozenset().union(*(o[0] for o in outs))), hull(*(o[1] for o in outs)), hull(*(o[2] for o in outs))
    def ex(s, d, o, e, look):
        budget(1)
        s.n -= 1
        if s.n < 0: raise Unknown('cap')
        n = s.D[d]['sites'][o]; k = n[0]
        if k in ('local', 'literal'): return e[n[1]] if k == 'local' else dom(s.lit(n[1])), ev(1), None
        kids = {'let': n[1:2], 'case_of': n[1:2], 'tuple': n[1], 'case': n[3:4], 'call': n[2:3] and n[2], 'prim': n[2:3] and n[2], 'length': n[1:], 'get': n[1:]}[k]
        p, F, vs = Z, None, []
        for x in kids:
            R, S, G = s.ex(d, x, e, look); F = hull(F, seqadd(p, G))
            if not S: return frozenset(), None, F
            p = seqadd(p, S); vs.append(R)
        if k == 'let': tail = s.ex(d, n[2], {**e, d+'.'+o: vs[0]}, look)
        elif k == 'call': cost(vs); r = look(n[1], tuple(vs)); tail = r[0], seqadd(ev(1), r[1]), seqadd(ev(1), r[2])
        elif k == 'case_of':
            outs = []
            for x in vs[0]:
                arm = x[0] == 'c' and x[1] == n[2] and [(i, b) for i, (j, b) in enumerate(n[3]) if j == x[2]]
                if x[0] != 'c' or x[1] != n[2]: outs.append((DN, Z, None))
                elif arm: outs.append(s.ex(d, arm[0][1], {**e, '%s.%s.b%d' % (d, o, arm[0][0]): x[3]}, look))
                else: outs.append(s.ex(d, n[4], e, look))
            tail = s.either(outs)
        elif k == 'tuple':
            cost(vs)
            w = list(map(hs, vs)); j = len(vs)
            tail = frozenset([('t', tuple(vs))]), ev(sum(x[0] for x in w)+j+1, j+1, sum(x[1] for x in w)+j+1, j+1), None
        elif k == 'case': cost(vs[0]); w = hs(vs[0]); tail = frozenset([('c', n[1], n[2], vs[0])]), ev(w[0]+2, 2, w[1]+2, 2), None
        else:
            if k!='length': budget(len(vs[0])*len(vs[1]))
            outs = [size(x) for x in vs[0]] if k == 'length' else [(arith(n[1], x, y) if k == 'prim' else fetch(x, y)) for x in vs[0] for y in vs[1]]
            tail = s.either([(R, P, None) for R, P in outs])
        return tail[0], seqadd(p, tail[1]), hull(F, seqadd(p, tail[2]))
def bound(doc, root):                        # top entry, then what a grant and a schedule leave of it
    e = ev(1); I = seqadd(e, hull(root[1], root[2])); W, C = doc['grant']['W'], doc['grant']['C']
    full = W >= I[1][0] and C >= I[1][1] and doc['context']['schedule']=='no-external-interruption'
    return (I if full else ((0, 0, 0), (min(W, I[1][0]), min(C, I[1][1]), min(W, I[1][2])))), hs(root[0]) if root[0] else None
def start_domain(doc): return (blur(dom(pool_value(doc)(doc['admissions'][doc['offered'][0]]))),)
def make(doc, d=None, args=None):
    if d is None: d, args = doc['program']['entry'], start_domain(doc)
    K = Kernel(doc); T = {}; act = set()
    def rec(d, a):
        cost(a)
        if (d, a) in T: return T[d, a]
        if (d, a) in act: raise Unknown('cycle')
        if len(act)>64 or len(T)+len(act)>=256: raise Unknown('call table/depth')
        act.add((d, a)); r = [-1]
        def look(f, b): x = rec(f, b); r.append(x[0]); return x[1]
        s = K.body(d, a, look); act.discard((d, a)); T[d, a] = (max(r)+1, s); return T[d, a]
    root = rec(d, args); return T, root[1]
def within(s, t):                            # recomputed s fits claimed t. Results compared for equality: arguments are looked up exactly
    f = lambda p, q: p is None or q is not None and all(map(int.__ge__, p[0], q[0])) and all(map(int.__le__, p[1], q[1]))
    return s[0] == t[0] and f(s[1], t[1]) and f(s[2], t[2])
def verify(doc, T, d, args):                 # T: {(definition, args): (rank, summary)}
    K = Kernel(doc)
    for (f, a), (r, s) in T.items():
        if type(r) is not int or r < 0: return False
        def look(g, b):
            x = T.get((g, b))
            if x is None or not x[0] < r: raise Unknown('row')
            return x[1]
        try:
            if not within(K.body(f, a, look), s): return False
        except (Unknown, KeyError): return False
    return (d, args) in T
