"""Evaluator written from PAGE.md, for start documents of edition 3 with a third grant L.
It keeps no running sum: at every check it walks from all holders. Rules to compare, by options:
calls: 'call' (PAGE: 1, and 1 for each place kept while it waits), 'path' (DESIGN's proposal: the most places on any written path),
       'one' (1), 'max' (review: running call its path size, a waiting one what it keeps, largest sum so far of the open calls)
names: 'scope' (PAGE) or 'last' (a name lets go when it can't be read again)
Returns a dict: checks [(site, visit, values, calls, growth, passed)], end, peak, result, paid."""
import sys, json, threading
bits = lambda n: max(1, n.bit_length())
class Val:
    __slots__ = ('kind', 'data', 'cost')               # nat n | tuple (vals) | case (name, j, val); cost 0: a value of the start
    def __init__(s, kind, data, cost): s.kind, s.data, s.cost = kind, data, cost
class End(Exception): pass
class Act:
    def __init__(s, d): s.d, s.names, s.ops, s.cell = d, [], [], 1    # names: [binder, value], ops: values that wait
class Run:
    def __init__(s, doc, calls='call', names='scope', cap=20000, fault=None):
        s.doc, s.calls, s.rule, s.cap, s.fault = doc, calls, names, cap, fault
        s.defs = doc['program']['definitions']; s.val = {}; s.stack = []; s.vis = {}; s.checks = []; s.n = 0
        s.W, s.C, s.L = doc['grant']['W'], doc['grant']['C'], doc['grant'].get('L'); s.paid = [0, 0]; s.peak = 0; s.memo = {}; s.high = 0
        s.empty = Val('tuple', (), 0); s.none = Val('case', ('option', 0, s.empty), 0)
        s.commits = 0; s.lasts = []
        z = doc['context']['schedule']; s.stop = (tuple(z['selection']), z['after']) if isinstance(z, dict) else None
    def load(s, lab):
        if lab not in s.val:
            w = s.doc['pool'][lab]
            if isinstance(w, int): v = Val('nat', w, 0)
            elif w[0] == 'tuple': v = Val('tuple', tuple(s.load(x) for x in w[1]), 0)
            else: v = Val('case', (w[1], w[3], s.load(w[4])), 0)
            s.val[lab] = v
        return s.val[lab]
    def values(s):
        seen, todo = {}, [v for a in s.stack for v in [n[1] for n in a.names] + a.ops]
        while todo:
            v = todo.pop()
            if v.cost and id(v) not in seen:
                seen[id(v)] = v.cost
                todo += v.data if v.kind == 'tuple' else [v.data[2]] if v.kind == 'case' else []
        return sum(seen.values())
    # the text of a definition
    def kids(s, f): return f[2] if f[0] in ('call', 'prim') else f[1] if f[0] == 'tuple' else f[3:] if f[0] == 'case' else f[1:]
    def reads(s, d, x):
        k = ('reads', d, x)
        if k not in s.memo:
            f = s.defs[d]['sites'][x]; t = f[0]
            s.memo[k] = frozenset([f[1]]) if t == 'local' else frozenset() if t == 'literal' else frozenset().union(*[s.reads(d, y) for y in
                (f[1:] if t == 'let' else [f[1]] + [b for _, b in f[3]] + ([f[4]] if f[4] else []) if t == 'case_of' else s.kids(f))])
        return s.memo[k]
    def path(s, d, x=None):
        k = ('path', d, x)
        if k not in s.memo:
            z = s.defs[d]
            if x is None:
                pv = lambda p: 1 if p[0] == 'var' else sum(map(pv, p[3]))
                m = 1 + len(z['parameters']) + (s.path(d, z['root']) if 'root' in z else max([0] + [sum(map(pv, u['patterns'])) + s.path(d, u['body']) for u in z['rules']]))
            else:
                f = z['sites'][x]; t = f[0]
                if t in ('local', 'literal'): m = 1
                elif t == 'let': m = max(s.path(d, f[1]), 1 + s.path(d, f[2]))
                elif t == 'case_of': m = max([1, s.path(d, f[1])] + [1 + s.path(d, b) for _, b in f[3]] + ([s.path(d, f[4])] if f[4] else []))
                else: m = max([1] + [i + s.path(d, y) for i, y in enumerate(s.kids(f))])
            s.memo[k] = m
        return s.memo[k]
    # events
    def event(s, d, x, w, c, callee=None, args=0):
        "Checks and pays. Raises End. Returns what the event asks for the calls."
        s.n += 1
        if s.n > s.cap: raise End('cap')
        v = s.vis[d, x] = s.vis.get((d, x), 0) + 1; here = s.stop and s.stop[0] == (d, x, v); a = s.stack[-1] if s.stack else None
        if here and s.stop[1] == 'before-quote': raise End('planned')
        if s.paid[0] + w > s.W: raise End('work')
        if s.paid[1] + c > s.C: raise End('construction')
        kept = len(a.names) + len(a.ops) - args if a else 0; ask = 0
        if callee: ask = {'call': 1 + kept, 'one': 1, 'path': s.path(callee), 'max': 0}[s.calls]
        room = sum(b.cell for b in s.stack); g = c or ask
        if callee and s.calls == 'max':
            now = sum(1 + len(b.names) + len(b.ops) for b in s.stack) - args + s.path(callee); g = max(0, now - s.high); room = s.high
        elif s.calls == 'max': room = s.high
        if g:
            V = s.values(); ok = s.L is None or V + room + g <= s.L
            s.checks.append((d + '.' + x, v, V, room, g, ok))
            if not ok: raise End('live')
            s.peak = max(s.peak, V + room + g)
        if callee and s.calls == 'max': s.lasts.append(s.high); s.high += g
        if here and s.stop[1] == 'hold': raise End('planned')
        s.paid[0] += w; s.paid[1] += c; s.commits += 1
        if here: raise End('planned')
        return ask
    def let_go(s, a, after):
        if s.rule == 'last': a.names = [n for n in a.names if n[0] in after]
    def find(s, a, b): return next(n[1] for n in reversed(a.names) if n[0] == b)
    def hold(s, a, v): a.ops.append(v)
    # evaluation: the result is the last entry of a.ops
    def ex(s, a, x, tail, after):
        d = a.d; f = s.defs[d]['sites'][x]; t = f[0]
        if t == 'local': s.event(d, x, 1, 0); s.hold(a, s.find(a, f[1])); return s.let_go(a, after)
        if t == 'literal': s.event(d, x, 1, 0); return s.hold(a, s.load(f[1]))
        if t == 'let':
            s.ex(a, f[1], False, after | s.reads(d, f[2])); b = [d + '.' + x, a.ops.pop()]; a.names.append(b)
            s.let_go(a, after | s.reads(d, f[2])); j = s.ex(a, f[2], tail, after)
            return j or s.close(a, b)
        if t == 'case_of':
            rest = frozenset().union(after, *[s.reads(d, y) for _, y in f[3]], s.reads(d, f[4]) if f[4] else ())
            s.vis[d, x] = s.vis.get((d, x), 0) + 1
            s.ex(a, f[1], False, rest); v = a.ops.pop()
            if v.kind != 'case' or v.data[0] != f[2]: s.hold(a, s.none); return s.let_go(a, after)
            for i, (j, y) in enumerate(f[3]):
                if j == v.data[1]:
                    b = ['%s.%s.b%d' % (d, x, i), v.data[2]]; a.names.append(b); s.let_go(a, after | s.reads(d, y))
                    return s.ex(a, y, tail, after) or s.close(a, b)
            if s.fault == 'else-keeps-subject': a.names.append([None, v])
            s.let_go(a, after | s.reads(d, f[4])); return s.ex(a, f[4], tail, after)
        ks = s.kids(f)
        for i, y in enumerate(ks): s.ex(a, y, False, after.union(*[s.reads(d, z) for z in ks[i + 1:]]))
        n = len(ks); vs = a.ops[len(a.ops) - n:]
        if t == 'call':
            if tail and f[1] == d:
                s.event(d, x, 1, 0); a.ops.clear()
                if s.fault != 'jump-keeps-names': a.names.clear()
                s.enter(a, d, vs); return True
            ask = s.event(d, x, 1, 0, f[1], n); del a.ops[len(a.ops) - n:]
            r = s.body(f[1], vs, ask); return s.hold(a, r)
        h = lambda v: bits(v.data) if v.kind == 'nat' else 1
        w, c, new, old = 1 + sum(map(h, vs)), 0, None, s.none; op = f[1] if t == 'prim' else t
        if t == 'tuple': c = 1 + n; w = c + sum(map(h, vs)); new = ('tuple', tuple(vs))
        elif t == 'case': c = 2; w = 2 + h(vs[0]); new = ('case', (f[1], f[2], vs[0]))
        elif t == 'length':
            if vs[0].kind == 'tuple': m = len(vs[0].data); c = bits(m); w = 1 + c; new = ('nat', m)
        elif t == 'get':
            if vs[0].kind == 'tuple' and vs[1].kind == 'nat':
                w = 2 + bits(vs[1].data)
                if vs[1].data < len(vs[0].data): old = vs[0].data[vs[1].data]
        elif vs[0].kind == vs[1].kind == 'nat':
            p, q = vs[0].data, vs[1].data; A, B = bits(p), bits(q); m = max(A, B); T = 4 * bits(2 * (A + B + 2))
            if op == 'add': w = A + B + 3 * (m + 1) + T; new = ('nat', p + q); c = bits(p + q)
            elif op == 'sub': w = 2 * A + B + 2 * (m + 1) + T; new = ('nat', max(0, p - q)); c = bits(new[1])
            else: w = A + B + 4 + T + (2 * m if A == B else 0); c = 2; new = ('case', ('order', 0 if p < q else 1 if p == q else 2, s.empty))
        s.event(d, x, w, c); del a.ops[len(a.ops) - n:]; s.hold(a, Val(*new, c) if new else old)
    def close(s, a, b): a.names = [n for n in a.names if n is not b]
    def match(s, p, v, b, d, r):
        if p[0] == 'var': b.append(['%s.r%d.%s' % (d, r, p[1]), v]); return True
        if v.kind != 'case' or v.data[:2] != (p[1], p[2]): return False
        return s.match(p[3][0], v.data[2], b, d, r) if p[3] else v.data[2].kind == 'tuple' and not v.data[2].data
    def enter(s, a, d, vs): a.names += [[d + '.' + p, v] for p, v in zip(s.defs[d]['parameters'], vs)]
    def body(s, d, vs, ask):
        a = Act(d); s.stack.append(a); a.cell = ask; old = s.lasts.pop() if s.lasts else 0; s.enter(a, d, vs); z = s.defs[d]; e = frozenset()
        while True:
            if 'root' in z: root = z['root']
            else:
                args = a.names[-len(z['parameters']):]
                for r, u in enumerate(z['rules']):
                    b = []
                    if all(s.match(p, v[1], b, d, r) for p, v in zip(u['patterns'], args)): break
                else: raise End('failure')
                if s.fault == 'arguments-go-at-match': a.names.clear()
                a.names += b; root = u['body']
            s.let_go(a, s.reads(d, root))
            if not s.ex(a, root, True, e): break
        s.stack.pop(); s.high = old; return a.ops[-1]
    def show(s, v): return v.data if v.kind == 'nat' else [s.show(x) for x in v.data] if v.kind == 'tuple' else ['case', *v.data[:2], s.show(v.data[2])]
    def run(s):
        res = None
        try:
            e = s.doc['program']['entry']; ask = s.event(e, 'entry', 1, 0, e); v = s.body(e, [s.load(s.doc['admissions'][s.doc['offered'][0]])], ask)
            end = 'result'; res = v
        except End as z: end = z.args[0]
        return {'checks': s.checks, 'end': end, 'peak': s.peak, 'paid': s.paid, 'value': res, 'commits': s.commits}
def deep(f):
    sys.setrecursionlimit(10**6); threading.stack_size(1 << 29); out = []
    t = threading.Thread(target=lambda: out.append(f())); t.start(); t.join(); return out[0]
