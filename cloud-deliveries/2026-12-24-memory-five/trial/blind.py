"""Independent counter for a5-live (E5-PAGE.md). blind.py < starts.jsonl > out.jsonl
The live size is computed from scratch at every LiveCheck, by reachability from the places."""
import sys, json
from itertools import chain
from operator import attrgetter
sys.set_int_max_str_digits(0)
CAP = 400000

class V:
    """k: 'n' number (x), 't' tuple (kids), 'c' case (x = (choice, alternative), kids = (payload,)).
    cells is 0 unless formed; live holds the slots that must be walked (formed values only)."""
    __slots__ = ('k', 'x', 'kids', 'cells', 'live')
    def __init__(s, k, x, kids=(), formed=True):
        s.k, s.x, s.kids = k, x, kids
        s.cells = 0 if not formed else bits(x) if k == 'n' else 1 + len(kids) if k == 't' else 2
        s.live = kids if formed else ()

def bits(x): return x.bit_length() or 1
def h(v): return bits(v.x) if v.k == 'n' else 1

EMPTY = V('t', None, (), False)
NONE = V('c', ('option', 0), (EMPTY,), False)
ZERO = V('n', 0, (), False)
cells = attrgetter('cells')
slots = attrgetter('live')

class Call:
    """One open call: names = [[binder, value]], k = continuations.
    k entries: ['ops', site, children, values] | ['let', site, last] | ['sub', site, last] | ['end']"""
    __slots__ = ('d', 'names', 'k')
    def __init__(s, d, names): s.d, s.names, s.k = d, names, []

def places(f):
    return [n[1] for n in f.names] + [v for e in f.k if e[0] == 'ops' for v in e[3]]

def alive(held):
    """Cells of all formed values reachable from the places, each once by identity."""
    todo = set(held)
    seen = set(todo)
    while todo:
        todo = set(chain.from_iterable(map(slots, todo))) - seen
        seen |= todo
    return sum(map(cells, seen))

def load_pool(pool):
    out = {}
    for top in pool:
        st = [top]
        while st:
            l = st[-1]; s = pool[l]
            if l in out: st.pop(); continue
            if isinstance(s, int): out[l] = V('n', s, (), False)
            elif s[0] == 'natural': out[l] = V('n', int(s[2][::-1], 2), (), False)
            else:
                ch = s[1] if s[0] == 'tuple' else [s[4]]
                need = [c for c in ch if c not in out]
                if need: st += need; continue
                kids = tuple(out[c] for c in ch)
                out[l] = V('t', None, kids, False) if s[0] == 'tuple' else V('c', (s[1], s[3]), kids, False)
    return out

def nat(f): return lambda: V('n', f())

def price(op, vs, arg, W):
    """(w, c, make). w None: certified stop. make() builds the result after the checks."""
    if op == 'tuple':
        return sum(map(h, vs)) + len(vs) + 1, len(vs) + 1, lambda: V('t', None, tuple(vs))
    if op == 'case':
        return h(vs[0]) + 2, 2, lambda: V('c', arg, (vs[0],))
    wrong = sum(map(h, vs)) + 1, 0, lambda: NONE
    if op == 'length':
        if vs[0].k != 't': return wrong
        j = len(vs[0].kids)
        return 1 + bits(j), bits(j), nat(lambda: j)
    X, Y = vs
    if op == 'get':
        if X.k == 't' and Y.k == 'n' and Y.x < len(X.kids):
            return 2 + bits(Y.x), 0, lambda: X.kids[Y.x]
        return wrong
    if X.k != 'n' or Y.k != 'n': return wrong
    x, y = X.x, Y.x
    a, b = bits(x), bits(y)
    m, p = max(a, b), bits(2 * (a + b + 2))
    if op == 'add':
        return a + b + 3 * (m + 1) + 4 * p, bits(x + y), nat(lambda: x + y)
    if op == 'sub':
        z = max(x - y, 0)
        return 2 * a + b + 2 * (m + 1) + 4 * p, bits(z), nat(lambda: z)
    if op == 'compare':
        o = 0 if x < y else 1 if x == y else 2
        return a + b + 4 + 4 * p + (2 * m if a == b else 0), 2, lambda: V('c', ('order', o), (EMPTY,))
    if op == 'divmod':
        if y == 0:
            R, T, g, c = 3, 0, 1, 3
            mk = lambda: V('t', None, (ZERO, X))
        else:
            R = a + 4
            if a < b: q, r, T, g = 0, x, 8 * p, R
            else:
                q, r = divmod(x, y)
                B, K = b + 1, max(1, a - b + 1)
                T, g = B + K + 8 * p, B + K * (B + 1) + b + R
            c = 3 + bits(q) + bits(r)
            mk = lambda: V('t', None, (V('n', q), V('n', r)))
        return a + b + R + T + g, c, mk
    if op == 'mul':
        R = a + b; w = a + b + R + R + 8 * p + a * b + 2 * R
        if w > W: return w, 0, None
        z = x * y
        return w, bits(z), nat(lambda: z)
    if op == 'shl':
        if x == 0: R, g, c, mk = 1, 1, 1, nat(lambda: 0)
        else:
            if b >= bits(W) + 2: return None, None, None
            R = a + (1 << b) - 1; g = b + R; c = a + y; mk = nat(lambda: x << y)
        return a + b + R + 4 * bits(2 * (R + 2)) + g, c, mk
    if op == 'shr':
        if b > bits(a): R, g, c, mk = 1, 1, 1, nat(lambda: 0)
        else:
            R = max(1, a - (0 if b == 1 else 1 << (b - 1))); g = b + R
            c = max(1, a - y); mk = nat(lambda: x >> y)
        return a + b + R + 4 * bits(2 * (a + 2)) + g, c, mk
    R = min(a, b) if op == 'and' else m
    z = x & y if op == 'and' else x | y if op == 'or' else x ^ y
    return a + b + R + 4 * p + R + 1, bits(z), nat(lambda: z)

def match(pats, args, pre):
    """Variables of one rule as names, or None."""
    names, st = [], list(zip(pats, args))[::-1]
    while st:
        q, v = st.pop()
        if q[0] == 'var': names.append([pre + q[1], v])
        elif v.k != 'c' or v.x != (q[1], q[2]): return None
        elif q[3]: st.append((q[3][0], v.kids[0]))
        elif v.kids[0].k != 't' or v.kids[0].kids: return None
    return names

class Stop(Exception): pass

def run(doc):
    pool = load_pool(doc['pool'])
    prog = doc['program']; defs = prog['definitions']
    W, C, L = (doc['grant'][n] for n in 'WCL')
    W0, C0 = W, C
    sch = doc['context']['schedule']
    target, after = (tuple(sch['selection']), sch['after']) if isinstance(sch, dict) else (None, None)
    visits, checks, calls = {}, [], []
    held = []       # the places of all waiting open calls, outermost first (they don't change while they wait)
    largest = events = 0

    def event(d, o, w, c, g):
        """Quote to Commit. g None: construction only. The caller has kept operands in place."""
        nonlocal W, C, largest, events
        hit = target is not None and (d, o, visits[d, o]) == target
        if w is None or w > W: raise Stop('work')
        if c > C: raise Stop('construction')
        g = c if g is None else g
        if g > 0:
            v, n = alive(held + places(calls[-1]) if calls else ()), len(held)
            s = v + len(calls) + n + g
            checks.append([d + '.' + o, v, len(calls), n, g, s <= L])
            if s > L: raise Stop('live')
            largest = max(largest, s)
        if hit and after == 'hold': raise Stop('interrupted')
        W -= w; C -= c; events += 1
        if hit and after == 'commit': raise Stop('interrupted')
        if events > CAP: raise Stop('capped')

    def reach(d, o):
        n = visits[d, o] = visits.get((d, o), 0) + 1
        if after == 'before-quote' and (d, o, n) == target: raise Stop('interrupted')

    def enter(d, args):
        """The names after a call (parameters stay beside the variables of a rule) and its body."""
        D = defs[d]
        names = [[d + '.' + p, v] for p, v in zip(D['parameters'], args)]
        if 'root' in D: return names, D['root']
        for i, r in enumerate(D['rules']):
            m = match(r['patterns'], args, '%s.r%d.' % (d, i))
            if m is not None: return names + m, r['body']
        raise Stop('failure')

    def loop():
        d = prog['entry']
        reach(d, 'entry'); event(d, 'entry', 1, 0, 1)
        names, o = enter(d, [pool[doc['admissions'][doc['offered'][0]]]])
        f = Call(d, names); calls.append(f)
        last, val = True, None          # val None: evaluate site o; else hand val on
        while True:
            if val is None:
                s = defs[f.d]['sites'][o]; t = s[0]
                if t == 'local':
                    reach(f.d, o); event(f.d, o, 1, 0, 0)
                    val = next(v for b, v in reversed(f.names) if b == s[1])
                elif t == 'literal':
                    reach(f.d, o); event(f.d, o, 1, 0, 0); val = pool[s[1]]
                elif t == 'let': f.k.append(['let', o, last]); o, last = s[1], False
                elif t == 'case_of': f.k.append(['sub', o, last]); o, last = s[1], False
                else:
                    ch = s[2] if t in ('call', 'prim') else s[1] if t == 'tuple' else [s[3]] if t == 'case' else s[1:]
                    f.k.append(['ops', o, ch, [], last])
                    if ch: o, last = ch[0], False
                if t != 'tuple' or s[1]: continue
            elif not f.k:
                calls.pop()
                if not calls: raise Stop('result')
                f = calls[-1]; del held[len(held) - len(places(f)):]; continue
            else:
                e = f.k[-1]
                if e[0] == 'end': f.k.pop(); f.names.pop(); continue
                if e[0] == 'let':
                    f.k[-1] = ['end']; f.names.append([f.d + '.' + e[1], val])
                    o, last, val = defs[f.d]['sites'][e[1]][2], e[2], None; continue
                if e[0] == 'sub':
                    _, _, name, arms, els = defs[f.d]['sites'][e[1]]
                    f.k.pop()
                    if val.k != 'c' or val.x[0] != name: val = NONE; continue
                    for i, (j, body) in enumerate(arms):
                        if j == val.x[1]:
                            f.k.append(['end']); f.names.append(['%s.%s.b%d' % (f.d, e[1], i), val.kids[0]])
                            o = body; break
                    else: o = els
                    last, val = e[2], None; continue
                e[3].append(val); val = None
                if len(e[3]) < len(e[2]): o, last = e[2][len(e[3])], False; continue
            # all operands are ready: the event of the top entry
            _, o, _, vs, last = f.k[-1]
            s = defs[f.d]['sites'][o]
            reach(f.d, o)
            if s[0] == 'call':
                event(f.d, o, 1, 0, 0 if last else 1 + len(places(f)) - len(vs))
                f.k.pop()
                names, body = enter(s[1], vs)
                if last:
                    assert all(e[0] == 'end' for e in f.k)
                    f.d, f.names, f.k = s[1], names, []
                else: held.extend(places(f)); f = Call(s[1], names); calls.append(f)
                o, last, val = body, True, None
            else:
                w, c, mk = price(s[1] if s[0] == 'prim' else s[0], vs, (s[1], s[2]) if s[0] == 'case' else None, W)
                event(f.d, o, w, c, None)
                val = mk(); f.k.pop()

    try: loop()
    except Stop as e: end = e.args[0]
    if end == 'capped': return {'end': 'capped'}
    return {'end': end, 'largest': largest, 'checks': checks, 'paid': [W0 - W, C0 - C], 'events': events}

if __name__ == '__main__':
    for line in sys.stdin:
        if line.strip(): print(json.dumps(run(json.loads(line)), ensure_ascii=False, separators=(',', ':')), flush=True)
