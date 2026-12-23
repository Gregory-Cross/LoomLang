"""Reader's own small model of E3 plus the three loop forms of study 0396.
Written from E3-b, DESIGN 15.4 / 15.13 / 16.6 and CANDIDATES.md, not from the author's code.
Expressions are the study's JSON lists (data only). Every value is a block with an owner
count, so the peak of 15.13 ("what is alive at one time") is measured too. Start values
count 0 cells. Frames are not in the peak; open calls are counted apart.
"""
import sys
sys.setrecursionlimit(20000)
def bits(n): return max(1, n.bit_length())
class V:
    __slots__ = ('k', 'x', 'size', 'rc')          # k: 'n' natural, 't' tuple, 'c' case
    def __init__(s, k, x, size=0): s.k, s.x, s.size, s.rc = k, x, size, 0
def h(v): return bits(v.x) if v.k == 'n' else 1
def show(v):
    if v.k == 'n': return str(v.x)
    if v.k == 't': return '⟨' + ','.join(map(show, v.x)) + '⟩'
    return f'{v.x[0]}.{v.x[1]}({show(v.x[2])})'
EMPTY = V('t', ()); NONE = V('c', ('option', 0, EMPTY))
def start(x):
    if isinstance(x, int): return V('n', x)
    return V('t', tuple(start(y) for y in x))
class Stop(Exception): pass
class Fail(Exception): pass
class Cap(Exception): pass
class Run:
    # q0=True: a bound that is not a natural gives none with no event (DESIGN 16.6 Q-ForNone, LOOP.md L02).
    # q0=False: the study's extra quote (h(n)+1, 0).
    def __init__(s, defs, W=10**15, C=10**15, cap=200000, q0=True, plant=None):
        s.d, s.W, s.C, s.cap, s.q0, s.plant = defs, W, C, cap, q0, plant
        s.w = s.c = s.live = s.peak = s.depth = s.maxdepth = 0
        s.ev = []; s.cut = None; s.turns = 0; s.maxpair = [0, 0]
    # ---- owners
    def own(s, v):
        if v.rc == 0:
            s.live += v.size
            for y in s.kids(v): s.own(y)
        v.rc += 1; return v
    def drop(s, v):
        todo = [v]
        while todo:
            u = todo.pop(); u.rc -= 1
            assert u.rc >= 0
            if u.rc == 0: s.live -= u.size; todo += s.kids(u)
    @staticmethod
    def kids(v): return list(v.x) if v.k == 't' else [v.x[2]] if v.k == 'c' else []
    # ---- one priced event
    def pay(s, name, w, c=0):
        if len(s.ev) >= s.cap: raise Cap()
        if s.w + w > s.W or s.c + c > s.C:
            s.cut = (name, 'work' if s.w + w > s.W else 'construction'); raise Stop()
        if c: s.peak = max(s.peak, s.live + c)
        s.w += w; s.c += c; s.ev.append((name, w, c))
        s.maxpair = [max(s.maxpair[0], w), max(s.maxpair[1], c)]
    def make(s, v): return s.own(v)
    # ---- evaluation: the result has one owner, the caller
    def e(s, x, env, me=None):                      # me: enclosing definition, when in tail place
        k = x[0]
        if k == 'lit': s.pay('literal', 1); return s.own(start(x[1]))
        if k == 'caseLit': s.pay('literal', 1); return s.own(V('c', (x[1], x[2], EMPTY)))
        if k == 'var': s.pay('local', 1); return s.own(env[x[1]])
        if k == 'let':
            v = s.e(x[2], env); r = s.e(x[3], {**env, x[1]: v}, me)
            s.drop(v); return r
        if k == 'call':
            a = [s.e(y, env) for y in x[2:]]; s.pay('call', 1)
            if me == x[1]: return ('again', a)
            return s.call(x[1], a)
        if k == 'choose':
            v = s.e(x[1], env); t = s.arm(v, x); s.drop(v)
            return s.e(t, env, me) if t is not None else s.own(NONE)
        if k == 'tuple':
            a = [s.e(y, env) for y in x[1:]]
            s.pay('tuple', sum(map(h, a)) + len(a) + 1, len(a) + 1)
            r = s.make(V('t', tuple(a), len(a) + 1))
            for y in a: s.drop(y)
            return r
        if k == 'length':
            v = s.e(x[1], env)
            if v.k == 't': n = len(v.x); s.pay('length', 1 + bits(n), bits(n)); r = s.make(V('n', n, bits(n)))
            else: s.pay('length', h(v) + 1); r = s.own(NONE)
            s.drop(v); return r
        if k == 'get':
            v = s.e(x[1], env); i = s.e(x[2], env)
            if v.k == 't' and i.k == 'n' and i.x < len(v.x): s.pay('get', 2 + bits(i.x)); r = s.own(v.x[i.x])
            else: s.pay('get', h(v) + h(i) + 1); r = s.own(NONE)
            s.drop(i); s.drop(v); return r
        if k in ('add', 'sub', 'compare'):
            p = s.e(x[1], env); q = s.e(x[2], env); r = s.arith(k, p, q)
            s.drop(q); s.drop(p); return r
        if k == 'for': return s.loop(x, env)
        if k == 'while': return s.wloop(x, env)
        if k == 'keep': return s.keep(x, env)
        raise ValueError(k)
    def arm(s, v, x):
        if v.k != 'c' or v.x[0] != x[2]: return None
        for j, t in x[3]:
            if j == v.x[1]: return t
        return x[4]
    def arith(s, k, p, q):
        if p.k != 'n' or q.k != 'n': s.pay(k, h(p) + h(q) + 1); return s.own(NONE)
        a, b = bits(p.x), bits(q.x); m = max(a, b); t = 4 * bits(2 * (a + b + 2))
        if s.plant == 'compare' and k == 'compare': t -= 1
        if k == 'compare':
            s.pay(k, a + b + 3 + t + 1 + (2 * m if a == b else 0), 2)
            return s.make(V('c', ('order', (p.x > q.x) - (p.x < q.x) + 1, EMPTY), 2))
        n = p.x + q.x if k == 'add' else max(0, p.x - q.x)
        s.pay(k, a + b + (m + 1 if k == 'add' else a) + t + 2 * (m + 1), bits(n))
        return s.make(V('n', n, bits(n)))
    def call(s, f, a):
        s.depth += 1; s.maxdepth = max(s.maxdepth, s.depth); d = s.d[f]
        while True:
            if 'rules' in d:
                env = None
                for r in d['rules']:
                    env = {}
                    if all(s.fit(p, v, env) for p, v in zip(r['patterns'], a)): body = r['body']; break
                else: raise Fail()
            else: env = dict(zip(d['params'], a)); body = d['body']
            r = s.e(body, env, f)
            for v in reversed(a): s.drop(v)         # parameters let go when the result (or new arguments) waits
            if type(r) is tuple: a = r[1]; continue
            s.depth -= 1; return r
    def fit(s, p, v, env):
        if p[0] == 'var': env[p[1]] = v; return True
        return v.k == 'c' and v.x[:2] == (p[1], p[2]) and all(s.fit(y, v.x[2], env) for y in p[3])
    def turn(s, i):
        w = bits(i)
        if s.plant == 'index' and i == 2: w -= 1
        s.pay('turn', 1 + w, w); s.turns += 1; return s.make(V('n', i, bits(i)))
    def loop(s, x, env):                            # ['for', i, s, bound, seed, body]
        n = s.e(x[3], env); v = s.e(x[4], env)      # bound, then seed, once each
        if n.k != 'n':
            if not s.q0: s.pay('for.wrong', h(n) + 1)
            s.drop(v); s.drop(n); return s.own(NONE)
        i = 0
        while i < n.x:
            t = s.turn(i); r = s.e(x[5], {**env, x[1]: t, x[2]: v})
            s.drop(v); s.drop(t); v = r; i += 1     # old value and index go once the new value is held
        s.drop(n); return v                         # the bound goes at the end of the loop
    def wloop(s, x, env):                           # ['while', s, seed, test, choice, j, body]
        v = s.e(x[2], env)
        while True:
            here = {**env, x[1]: v}; p = s.e(x[3], here); kind = p.x[:2] if p.k == 'c' else (None, None); s.drop(p)
            if kind[0] != x[4]: s.drop(v); return s.own(NONE)
            if kind[1] != x[5]: return v
            s.pay('while', 1); s.turns += 1
            r = s.e(x[6], here); s.drop(v); v = r
    def keep(s, x, env):                            # reader's form: ['keep', i, s|None, bound, seed|None, body] -> row of all turn values
        n = s.e(x[3], env); v = s.e(x[4], env) if x[4] is not None else None
        if n.k != 'n':
            if v is not None: s.drop(v)
            s.drop(n); return s.own(NONE)
        s.pay('reserve', n.x + 1, n.x + 1); s.live += n.x + 1; row = []
        for i in range(n.x):
            t = s.turn(i); b = {**env, x[1]: t}
            if v is not None: b[x[2]] = v
            r = s.e(x[5], b); s.pay('fill', h(r))
            if v is not None: s.drop(v); v = s.own(r)
            s.drop(t); row.append(r)                # the slot is the owner of r
        if v is not None: s.drop(v)
        s.drop(n); s.live -= n.x + 1
        t = V('t', tuple(row), n.x + 1); s.own(t)
        for r in row: s.drop(r)
        return t
def run(defs, x, main='main', **kw):
    m = Run(defs, **kw); a = start(x)
    try:
        m.pay('entry', 1); m.own(a); m.result = show(m.call(main, [a])); m.kind = 'return'
    except Stop: m.kind = 'stop'; m.result = None
    except Fail: m.kind = 'failure'; m.result = None
    except Cap: m.kind = 'capped'; m.result = None
    return m
def key(m): return (m.result, m.w, m.c, len(m.ev))
