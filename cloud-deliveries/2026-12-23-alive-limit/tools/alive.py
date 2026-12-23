"""Evaluator for the live-limit page (JSONL starts in, observer lines out), with four rules for the size of an open call.
POLICY path: DESIGN 15.13, one + most places on any written path, reserved at entry/call.
POLICY one : one cell per open call.
POLICY call: one cell per open call; a call that waits for another also counts its names in scope and its waiting operands.
POLICY held: as call, and the running activation counts its places too, asked for at every paid event.
Owners are reference counts; V is kept incrementally. Standard library only."""
import sys, json, threading
class Stop(Exception): pass
def bits(n): return max(1, n.bit_length())
def kids(a):
    t = a[0]
    return a[1] if t == 'tuple' else a[2] if t in ('call', 'prim') else a[3:] if t == 'case' else a[1:] if t in ('length', 'get') else []
def pvars(p): return 1 if p[0] == 'var' else pvars(p[3]) if p[3] is not None else 0
class Act:
    __slots__ = ('n',)                       # places held now: names + waiting operands
    def __init__(s, n): s.n = n
class Run:
    def __init__(s, d, policy='path', keep_args=True, L='doc', cap=200000):
        s.d, s.pol, s.keep, s.cap = d, policy, keep_args, cap
        s.L = d['L'] if L == 'doc' else L
        s.val, s.S, s.rc = {'empty': ('tuple', ()), 'none': ('case', 'option', 0, 'empty')}, {}, {}
        for n, v in d['pool'].items():
            s.val['doc:' + n] = ('nat', v) if isinstance(v, int) else ('tuple', tuple('doc:' + x for x in v[1])) if v[0] == 'tuple' else ('case', v[1], v[2], 'doc:' + v[3])
        s.V = s.R = s.peak = s.k = s.maxv = 0
        s.paid, s.vis, s.ev, s.memo = [0, 0], {}, [], {}
    def own(s, i):
        if i in s.rc: s.rc[i] += 1
        return i
    def drop(s, i):
        todo = [i]
        while todo:
            i = todo.pop()
            if i in s.rc:
                s.rc[i] -= 1
                if not s.rc[i]:
                    s.V -= s.S.pop(i); del s.rc[i]; v = s.val.pop(i)
                    todo += v[1] if v[0] == 'tuple' else v[3:] if v[0] == 'case' else ()
    def r(s, d, x):
        if (d, x) in s.memo: return s.memo[d, x]
        a = s.d['defs'][d]['sites'][x]; t = a[0]
        if t == 'let': m = max(s.r(d, a[2]), 1 + s.r(d, a[3]))
        elif t == 'analysis': m = max([1, s.r(d, a[1])] + [1 + s.r(d, b) for _, _, b in a[3]] + ([s.r(d, a[4])] if a[4] is not None else []))
        else: m = max([1] + [i + s.r(d, y) for i, y in enumerate(kids(a))])
        s.memo[d, x] = m; return m
    def F(s, d):
        z = s.d['defs'][d]
        if 'root' in z: return 1 + len(z['params']) + s.r(d, z['root'])
        return 1 + len(z['params']) + max(sum(map(pvars, u['patterns'])) + s.r(d, u['body']) for u in z['rules'])
    def event(s, act, d, x, row, w, c, ops, form=None, alias=None, callee=None):
        """Returns (result identity, room taken)."""
        s.vis[d, x] = v = s.vis.get((d, x), 0) + 1
        if len(s.ev) >= s.cap: raise RuntimeError('harness cap')
        room = 0
        if callee is not None:
            left = act.n - len(ops) if act else 0      # what the caller goes on holding
            room = {'path': lambda: s.F(callee), 'one': lambda: 1}.get(s.pol, lambda: 1 + left)()
        g = room or c; ask = s.V + s.R + g
        if s.pol == 'held':                            # places of the running activation, before and after
            ask += len(ops) if callee is not None else act.n + (1 if not ops and not c else 0)
        e = {'site': [d, x, v], 'row': row, 'operands': list(ops), 'quote': [w, c], 'V': s.V, 'R': s.R, 'g': g, 'outcome': 'paid', 'result': None, 'deficit': None}
        s.ev.append(e)
        lim = s.L is not None and (g or s.pol == 'held') and ask > s.L
        why = 'work' if s.paid[0] + w > s.d['W'] else 'construction' if s.paid[1] + c > s.d['C'] else 'live' if lim else None
        if why:
            e['outcome'] = why
            if why == 'live': e['deficit'] = ask - s.L
            raise Stop(why)
        s.paid[0] += w; s.paid[1] += c; s.R += room; s.peak = max(s.peak, ask)
        if form is not None:
            s.k += 1; alias = 'formed:%d' % s.k; s.val[alias] = form; s.S[alias] = c; s.rc[alias] = 0; s.V += c
            for i in form[1] if form[0] == 'tuple' else form[3:] if form[0] == 'case' else (): s.own(i)
        if alias is not None: s.own(alias); e['result'] = alias
        return alias, room
    def match(s, p, i, b):
        if p[0] == 'var': b[p[1]] = i; return True
        v = s.val[i]
        if v[:3] != ('case', p[1], p[2]): return False
        return s.val[v[3]] == ('tuple', ()) if p[3] is None else s.match(p[3], v[3], b)
    def body(s, d, args):
        z = s.d['defs'][d]
        while True:
            act = Act(len(args)); held = list(args)
            if 'root' in z: env, root = dict(zip(z['params'], args)), z['root']
            else:
                for u in z['rules']:
                    env = {}
                    if all(s.match(p, i, env) for p, i in zip(u['patterns'], args)): break
                else: raise Stop('no-rule')
                root = u['body']; new = [s.own(i) for i in env.values()]
                if s.keep: held += new; act.n += len(new)
                else:
                    for i in held: s.drop(i)
                    held = new; act.n = len(new)
            res = s.ex(act, d, root, env, True)
            for i in reversed(held): s.drop(i)
            if type(res) is list: args = res; continue
            return res
    def ex(s, act, d, x, env, tail):
        """Evaluates x; the result is owned by the caller of ex and is not yet counted in act.n. A list means a self tail call."""
        a = s.d['defs'][d]['sites'][x]; t = a[0]
        if t == 'local': return s.event(act, d, x, t, 1, 0, [], alias=env[a[1]])[0]
        if t == 'literal': return s.event(act, d, x, t, 1, 0, [], alias='doc:' + a[1])[0]
        if t == 'let':
            i = s.ex(act, d, a[2], env, False); act.n += 1
            r = s.ex(act, d, a[3], {**env, a[1]: i}, tail); act.n -= 1; s.drop(i); return r
        if t == 'analysis':
            i = s.ex(act, d, a[1], env, False); v = s.val[i]
            if v[0] == 'case' and v[1] == a[2]:
                for c, n, b in a[3]:
                    if c == v[2]:
                        p = s.own(v[3]); s.drop(i); act.n += 1
                        r = s.ex(act, d, b, {**env, n: p}, tail); act.n -= 1; s.drop(p); return r
                s.drop(i)
                return s.ex(act, d, a[4], env, tail) if a[4] is not None else 'none'
            s.drop(i); return 'none'
        ops = []
        for y in kids(a): ops.append(s.ex(act, d, y, env, False)); act.n += 1
        vs = [s.val[i] for i in ops]
        if t == 'call':
            if tail and a[1] == d: s.event(act, d, x, 'jump', 1, 0, ops); act.n -= len(ops); return ops
            _, room = s.event(act, d, x, 'call', 1, 0, ops, callee=a[1]); act.n -= len(ops)
            r = s.body(a[1], ops); s.R -= room; return r
        h = lambda v: bits(v[1]) if v[0] == 'nat' else 1
        w, c, form, alias, row = 1 + sum(map(h, vs)), 0, None, 'none', t if t != 'prim' else a[1]
        if t == 'tuple': c = 1 + len(ops); w = c + sum(map(h, vs)); form = ('tuple', tuple(ops))
        elif t == 'case': c = 2; w = 2 + h(vs[0]); form = ('case', a[1], a[2], ops[0])
        elif t == 'length':
            if vs[0][0] == 'tuple': n = len(vs[0][1]); c = bits(n); w = 1 + c; form = ('nat', n)
        elif t == 'get':
            if vs[0][0] == 'tuple' and vs[1][0] == 'nat':
                n = vs[1][1]; w = 2 + bits(n)
                if n < len(vs[0][1]): alias = vs[0][1][n]
        elif vs[0][0] == vs[1][0] == 'nat':
            p, q = vs[0][1], vs[1][1]; A, B = bits(p), bits(q); m = max(A, B); T = 4 * bits(2 * (A + B + 2))
            if row == 'add': w = A + B + 3 * (m + 1) + T; form = ('nat', p + q); c = bits(p + q)
            elif row == 'sub': n = max(0, p - q); w = 2 * A + B + T + 2 * (m + 1); form = ('nat', n); c = bits(n)
            else: w = A + B + 4 + T + (2 * m if A == B else 0); c = 2; form = ('case', 'order', (p > q) + (p >= q) if p >= q else 0, 'empty')
        res, _ = s.event(act, d, x, row, w, c, ops, form, alias)
        for i in reversed(ops): s.drop(i)
        act.n -= len(ops); return res
    def show(s, i):
        v = s.val[i]
        return v[1] if v[0] == 'nat' else [s.show(j) for j in v[1]] if v[0] == 'tuple' else ['case', v[1], v[2], s.show(v[3])]
    def run(s):
        e = s.d['entry']; a = 'doc:' + s.d['arg']; val = None
        try:
            _, room = s.event(None, e, '$entry', 'entry', 1, 0, [a], callee=e)
            r = s.body(e, [a]); s.R -= room; val = s.show(r); out = 'return'; s.endV = s.V
        except Stop as z: out = z.args[0]
        return {'id': s.d['id'], 'outcome': out, 'value': val, 'peak': s.peak, 'paid': s.paid, 'events': s.ev}
def big(f):
    sys.setrecursionlimit(10**6); threading.stack_size(1 << 29); t = threading.Thread(target=f); t.start(); t.join()
if __name__ == '__main__':
    pol = sys.argv[1] if len(sys.argv) > 1 else 'path'
    big(lambda: [print(json.dumps(Run(json.loads(l), pol).run(), sort_keys=True)) for l in sys.stdin])
