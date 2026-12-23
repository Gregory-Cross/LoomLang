"""Reader's own small model of plain E3 plus `table`, written from MEANING.md and PRICES.md.
Counts paid (work, construction) and the live cells of blocks (DESIGN 15.13, 'What is alive'),
WITHOUT frames (their size is open). Values of the start are not counted."""
import sys
sys.setrecursionlimit(20000)
def bits(n): return max(1, n.bit_length())
class V:                       # one block or start value
    def __init__(s, k, d, size=0): s.k, s.d, s.size, s.own = k, d, size, 0
def h(v): return bits(v.d) if v.k == 'n' else 1
def plain(v): return v.d if v.k == 'n' else (tuple(map(plain, v.d)) if v.k == 't' else (v.d[0], v.d[1]))
def start(x): return V('n', x) if isinstance(x, int) else V('t', [start(y) for y in x])
class Stop(Exception): pass
class Fail(Exception): pass
class M:
    # count_event=True: the reader's PROPOSED extra event (h(n)+1, 0) before the reserve
    def __init__(s, defs, W=10**12, C=10**12, count_event=False, keep_bound=True, fault=None):
        s.defs, s.g, s.p, s.log = defs, (W, C), [0, 0], []
        s.live = s.peak = 0; s.ce, s.kb, s.fault = count_event, keep_bound, fault
        s.none = V('c', ('option', 0))
    def hold(s, v): v.own += 1; return v
    def drop(s, v):
        v.own -= 1
        if v.own == 0 and v.size:
            s.live -= v.size
            if v.k == 't':
                for x in v.d: s.drop(x)
    def pay(s, name, w, c=0):
        l = (s.g[0]-s.p[0], s.g[1]-s.p[1])
        if w > l[0] or c > l[1]: raise Stop((name, (w, c), l))
        s.p[0] += w; s.p[1] += c; s.log.append((name, w, c))
        if c: s.peak = max(s.peak, s.live + c)
    def new(s, k, d, c): s.live += c; v = V(k, d, c); v.own = 1; return v
    def call(s, f, vs):
        ps, body = s.defs[f]
        if body == 'nomatch': raise Fail(f)
        r = s.ev(body, dict(zip(ps, vs)))
        for v in vs: s.drop(v)
        return r
    def ev(s, e, env):
        if isinstance(e, str): s.pay('read', 1); return s.hold(env[e])
        if isinstance(e, int) or e == (): s.pay('literal', 1); return s.hold(start(e))
        k = e[0]
        if k == 'let':
            v = s.ev(e[2], env); r = s.ev(e[3], {**env, e[1]: v}); s.drop(v); return r
        if k == 'case':                       # ('case', subject, less, equal, more)
            v = s.ev(e[1], env); j = v.d[1] if v.k == 'c' and v.d[0] == 'order' else None; s.drop(v)
            return s.hold(s.none) if j is None else s.ev(e[2+j], env)
        if k == 'table': return s.table(e, env)
        if k in s.defs:
            vs = [s.ev(x, env) for x in e[1:]]; s.pay('call', 1); return s.call(k, vs)
        vs = [s.ev(x, env) for x in e[1:]]; r = s.prim(k, vs)
        for v in reversed(vs): s.drop(v)
        return r
    def prim(s, k, vs):
        H = sum(map(h, vs)); x = vs[0] if vs else None
        if k == 'tuple':
            s.pay(k, H+len(vs)+1, len(vs)+1)
            for v in vs: s.hold(v)
            return s.new('t', list(vs), len(vs)+1)
        if k == 'length' and x.k == 't':
            j = len(x.d); s.pay(k, 1+bits(j), bits(j)); return s.new('n', j, bits(j))
        if k == 'get' and x.k == 't' and vs[1].k == 'n' and vs[1].d < len(x.d):
            s.pay(k, 2+h(vs[1])); return s.hold(x.d[vs[1].d])
        if k in ('add', 'sub', 'cmp') and x.k == vs[1].k == 'n':
            a, b, m = h(x), h(vs[1]), max(map(h, vs)); p = bits(2*(a+b+2)); x, y = x.d, vs[1].d
            if k == 'cmp':
                s.pay(k, a+b+4+4*p+(2*m if a == b else 0), 2)
                return s.new('c', ('order', (x > y)-(x < y)+1), 2)
            r = x+y if k == 'add' else max(0, x-y)
            s.pay(k, a+b+4*p+2*(m+1)+(m+1 if k == 'add' else a), bits(r)); return s.new('n', r, bits(r))
        s.pay(k+'.wrong', H+1); return s.hold(s.none)
    def table(s, e, env):                     # ('table', i, bound, body)
        n = s.ev(e[2], env)
        if s.ce: s.pay('table.count', h(n)+1)
        if n.k != 'n':
            if not s.ce: s.pay('table.wrong', h(n)+1)
            s.drop(n); return s.hold(s.none)
        N = n.d; s.pay('table.reserve', N+1, N+1); s.live += N+1; row = []
        if not s.kb: s.drop(n)
        for i in range(N):
            s.pay('table.index', 1+bits(i) - (1 if s.fault == 'free-turn' else 0), bits(i)); x = s.new('n', i, bits(i))
            v = s.ev(e[3], {**env, e[1]: x}); s.pay('table.fill', h(v)); row.append(v); s.drop(x)
        if s.kb: s.drop(n)
        r = V('t', row, N+1); r.own = 1; return r
    def run(s, x):
        try: s.pay('entry', 1); r = ('return', plain(s.call('main', [s.hold(start(x))])))
        except Stop as z: r = ('stop',)+z.args[0]
        except Fail as z: r = ('failure', str(z))
        return r
