"""Own E3 site-tree meter (reviewer 0273). Reads the E3 JSON start format, evaluates and prices each reached event
by E3-b, plus proposed rows and/xor/shl/shr from docs/spec BITWISE.md and SHIFT.md. Not the author's code."""
import sys, collections
sys.setrecursionlimit(1000000)
def bt(x): return max(1, x.bit_length())
class K:  # a case value
    __slots__ = ('c', 'j', 'v')
    def __init__(s, c, j, v): s.c, s.j, s.v = c, j, v
    def __eq__(s, o): return isinstance(o, K) and (s.c, s.j, s.v) == (o.c, o.j, o.v)
    def __hash__(s): return hash((s.c, s.j, s.v))
def h(v): return bt(v) if type(v) is int else 1
def nat(op, x, y):
    a, b = bt(x), bt(y); m = max(a, b); p = bt(2*(a+b+2))
    if op == 'add': z = x+y; return z, a+b+(m+1)+4*p+2*(m+1), bt(z)
    if op == 'sub': z = max(x-y, 0); return z, a+b+a+4*p+2*(m+1), bt(z)
    if op == 'compare':
        z = K('order', 0 if x < y else 1 if x == y else 2, ())
        return z, a+b+3+4*p+1+(2*m if a == b else 0), 2
    if op in ('and', 'or', 'xor'):
        z = x & y if op == 'and' else x | y if op == 'or' else x ^ y
        R = min(a, b) if op == 'and' else m
        return z, a+b+R+4*p+2*(m+1), bt(z)
    if op == 'shl':   # SHIFT.md: R=a+U_b, T=4*bt(2(R+2)), gamma=(b+1)+R
        U = 1 if b == 1 else 2**b-1; R = a+U
        z = x << y; return z, a+b+R+4*bt(2*(R+2))+(b+1)+R, (1 if x == 0 else a+y)
    if op == 'shr':   # R=max(1,a-L_b), T=4*bt(2(a+2)), gamma=[b<=bt(a)]*b+R
        L = 0 if b == 1 else 2**(b-1); R = max(1, a-L)
        z = x >> y; return z, a+b+R+4*bt(2*(a+2))+(b if b <= bt(a) else 0)+R, max(1, a-y)
    raise KeyError(op)
class Meter:
    def __init__(s, doc, extra_ops=False):
        s.doc = doc; s.W = s.C = s.paid = 0; s.ev = collections.Counter(); s.work = collections.Counter()
        s.extra = extra_ops; pool = doc['pool']; memo = {}
        def val(l):
            if l in memo: return memo[l]
            e = pool[l]
            if type(e) is int: v = e
            elif e[0] == 'natural': v = int(e[2][::-1], 2)
            elif e[0] == 'tuple': v = tuple(val(x) for x in e[1])
            else: v = K(e[1], e[3], val(e[4]))
            memo[l] = v; return v
        s.val = val; s.defs = {}
        for name, d in doc['program']['definitions'].items(): s.defs[name] = (d['parameters'], d['sites'], d['root'])
    def pay(s, kind, w, c): s.W += w; s.C += c; s.paid += 1; s.ev[kind] += 1; s.work[kind] += w
    def ev_site(s, dn, site, env):
        sites = s.defs[dn][1]; n = sites[site]; t = n[0]
        if t == 'local': s.pay('local.read', 1, 0); return env[n[1]]
        if t == 'literal': s.pay('literal.read', 1, 0); return s.val(n[1])
        if t == 'let':
            v = s.ev_site(dn, n[1], env); e2 = dict(env); e2[dn+'.'+site] = v; return s.ev_site(dn, n[2], e2)
        if t == 'call':
            args = [s.ev_site(dn, a, env) for a in n[2]]; s.pay('call.ordinary', 1, 0); return s.call(n[1], args)
        if t == 'tuple':
            f = tuple(s.ev_site(dn, a, env) for a in n[1]); s.pay('tuple.form', sum(map(h, f))+len(f)+1, len(f)+1); return f
        if t == 'case':
            v = s.ev_site(dn, n[3], env); s.pay('case.form', h(v)+2, 2); return K(n[1], n[2], v)
        if t == 'case_of':
            v = s.ev_site(dn, n[1], env)
            assert isinstance(v, K) and v.c == n[2], (dn, site, v)
            for i, (j, body) in enumerate(n[3]):
                if j == v.j: e2 = dict(env); e2[dn+'.'+site+'.b%d' % i] = v.v; return s.ev_site(dn, body, e2)
            assert n[4] is not None; return s.ev_site(dn, n[4], env)
        if t == 'prim':
            x = s.ev_site(dn, n[2][0], env); y = s.ev_site(dn, n[2][1], env)
            assert type(x) is int and type(y) is int
            if n[1] not in ('add', 'sub', 'compare'): assert s.extra, n[1]
            z, w, c = nat(n[1], x, y); s.pay(n[1], w, c); return z
        if t == 'length':
            x = s.ev_site(dn, n[1], env); assert type(x) is tuple; j = len(x); s.pay('length.tuple', 1+bt(j), bt(j)); return j
        if t == 'get':
            x = s.ev_site(dn, n[1], env); i = s.ev_site(dn, n[2], env)
            assert type(x) is tuple and type(i) is int and i < len(x); s.pay('get.inside', 2+bt(i), 0); return x[i]
        raise KeyError(t)
    def call(s, dn, args):
        ps, sites, root = s.defs[dn]; env = {dn+'.'+p: a for p, a in zip(ps, args)}
        return s.ev_site(dn, root, env)
    def run(s):
        d = s.doc; s.pay('top.entry', 1, 0)
        return s.call(d['program']['entry'], [s.val(d['admissions'][d['offered'][0]])])
def show(v):
    if type(v) is int: return v
    return str(v)
