"""m.py: own reader of the program JSON: value and price (W, C, events) after EDITION.md E3-b, and own builder of starts.
Nothing here is imported from the delivery. Natural = int, tuple = tuple, order case = Case, none = NONE."""
import json, sys, threading, hashlib, subprocess, time, resource
class Case:
    __slots__ = ('n',)
    def __init__(s, n): s.n = n
    def __repr__(s): return 'order.%d' % s.n if s.n < 3 else 'none'
O = [Case(0), Case(1), Case(2)]; NONE = Case(9)
def bits(x): return x.bit_length() or 1
def hd(x): return (x.bit_length() or 1) if type(x) is int else 1
class Prog:
    def __init__(s, doc):
        s.doc, s.fn, s.defs = doc, {}, doc['program']['definitions']; s.r = [0, 0, 0]
        for n, d in s.defs.items(): s.fn[n] = [tuple(n + '.' + p for p in d['parameters']), s.comp(n, d['sites'], d['root'])]
    def lit(s, k):
        x = s.doc['pool'][k]; return x if type(x) is int else tuple(map(s.lit, x[1]))
    def comp(s, n, S, i):
        z = S[i]; t = z[0]; c = lambda j: s.comp(n, S, j); r = s.r; fn = s.fn
        if t == 'local':
            k = z[1]
            def f(e): r[0] += 1; r[2] += 1; return e[k]
        elif t == 'literal':
            v = s.lit(z[1])
            def f(e): r[0] += 1; r[2] += 1; return v
        elif t == 'call':
            g, a = fn.setdefault(z[1], [None, None]), [c(j) for j in z[2]]; name = z[1]
            def f(e):
                v = [h(e) for h in a]; r[0] += 1; r[2] += 1; ps, b = fn[name]; return b(dict(zip(ps, v)))
        elif t == 'let':
            a, b, k = c(z[1]), c(z[2]), n + '.' + i
            def f(e): x = a(e); e = dict(e); e[k] = x; return b(e)
        elif t == 'tuple':
            a = [c(j) for j in z[1]]; j = len(a) + 1
            def f(e): v = tuple([h(e) for h in a]); r[0] += j + sum(map(hd, v)); r[1] += j; r[2] += 1; return v
        elif t == 'length':
            a = c(z[1])
            def f(e):
                x = a(e); r[2] += 1
                if type(x) is tuple: q = bits(len(x)); r[0] += 1 + q; r[1] += q; return len(x)
                r[0] += hd(x) + 1; return NONE
        elif t == 'get':
            a, b = c(z[1]), c(z[2])
            def f(e):
                x, y = a(e), b(e); r[2] += 1
                if type(x) is tuple and type(y) is int and y < len(x): r[0] += 2 + bits(y); return x[y]
                r[0] += hd(x) + hd(y) + 1; return NONE
        elif t == 'prim':
            a, b, op = c(z[2][0]), c(z[2][1]), z[1]; assert op in ('add', 'compare')
            def f(e):
                x, y = a(e), b(e); r[2] += 1; p, q = hd(x), hd(y)
                if type(x) is not int or type(y) is not int: r[0] += p + q + 1; return NONE
                m = max(p, q); w = 4 * bits(2 * (p + q + 2))
                if op == 'add': r[0] += p + q + 3 * (m + 1) + w; r[1] += bits(x + y); return x + y
                r[0] += p + q + 4 + w + (2 * m if p == q else 0); r[1] += 2; return O[(x > y) - (x < y) + 1]
        elif t == 'case_of':
            a, br = c(z[1]), {k: c(j) for k, j in z[3]}; assert z[2] == 'order' and z[4] is None
            def f(e): v = a(e); return br[v.n](e) if type(v) is Case and v.n < 3 else NONE
        else: raise ValueError(z)
        return f
    def run(s, *args):
        """main on the tuple of arguments -> value, (W, C, events)"""
        s.r[:] = [1, 0, 1]; ps, b = s.fn['main']; v = b({ps[0]: tuple(args)}); return v, tuple(s.r)
def load(d, name): return Prog(json.load(open('%s/PROGRAMS/%s.json' % (d, name))))
def start(doc, args, W, C, key):
    """same document, another input: pool written in the order first met, children first (iterative)"""
    used = {z[1] for d in doc['program']['definitions'].values() for z in d['sites'].values() if z[0] == 'literal'} | {'zero', 'one', 'empty'}
    pool = {k: v for k, v in doc['pool'].items() if k in used}; memo = {v if type(v) is int else (): k for k, v in pool.items()}; ids = {}
    assert all(type(v) is int or v == ['tuple', []] for v in pool.values())
    def val(x):
        if type(x) is int or x == ():
            if x in memo: return memo[x]
        elif id(x) in ids: return ids[id(x)]
        it = x if type(x) is int else ['tuple', [val(a) for a in x]]
        k = 'p%d' % len(pool)
        if type(x) is not int:
            c = tuple(it[1])
            if ('t', c) in memo: ids[id(x)] = memo['t', c]; return memo['t', c]
            memo['t', c] = k; ids[id(x)] = k
        else: memo[x] = k
        pool[k] = it; return k
    a = val(tuple(args)); d = dict(doc, start=key, pool=pool, admissions={'input': a}, grant={'W': W, 'C': C})
    return (json.dumps(d, separators=(',', ':'), ensure_ascii=False) + '\n').encode()
def show(x):
    if type(x) is int: return str(x)
    if type(x) is tuple: return '⟨' + ','.join(map(show, x)) + '⟩'
    return repr(x)
def native(ev, raw, key, limit=60):
    """-> exit, result text, (W, C, events), sha256 of the record, bytes, stderr. Events are summed line by line."""
    p = subprocess.Popen([ev, 'DOT0427/' + key, 'ordinary', 'program-stdin', str(len(raw))], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    p.stdin.write(raw); p.stdin.close(); h = hashlib.sha256(); W = C = E = n = 0; res = None; last = b''
    for l in p.stdout:
        h.update(l); n += len(l); i = l.find(b'"event_debit":[')
        if i >= 0: w, c = l[i + 15:l.index(b']', i)].split(b','); W += int(w); C += int(c); E += 1
        else: last = l
        if n > 1500 << 20: p.kill(); return 'cap', None, (W, C, E), None, n, ''
    err = p.stderr.read().decode()[:300]; rc = p.wait()
    if last: res = json.loads(last); res = res.get('projection', res)
    if type(res) is dict and 'result' in res: res = str(res['result'])
    return rc, res, (W, C, E), h.hexdigest(), n, err
def big(f):
    """run f with a deep stack"""
    sys.setrecursionlimit(10 ** 6); threading.stack_size(1 << 30); out = []
    def g():
        try: f(); out.append(0)
        except BaseException: import traceback; traceback.print_exc()
    t = threading.Thread(target=g); t.start(); t.join(); sys.exit(0 if out else 1)
