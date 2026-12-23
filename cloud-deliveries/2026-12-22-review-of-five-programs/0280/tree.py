"""Own compiler from the resolved definition tree of a start document (sites, not the author's notation) to Python functions with an E3 meter.
Values: natural = int; tuple = ('t',v..); case = ('c',choice,tag,payload). M = [W, C, paid]. Prices typed from EDITION.md E3-b, MUL.md, DIVMOD.md."""
import sys
sys.setrecursionlimit(20000)
NONE = ('c', 'option', 0, ('t',)); M = [0, 0, 0]; FAULT = set()
def bits(x): return x.bit_length() or 1
def h(v): return bits(v) if type(v) is int else 1
def pay(w, c): M[0] += w; M[1] += c; M[2] += 1
def widths(x, y): a, b = bits(x), bits(y); return a, b, max(a, b), bits(2 * (a + b + 2))
def add(x, y):
    if type(x) is not int or type(y) is not int: pay(h(x) + h(y) + 1, 0); return NONE
    a, b, m, p = widths(x, y); r = x + y; pay(a + b + (m + 1) + 4 * p + 2 * (m + 1), bits(r)); return r
def sub(x, y):
    if type(x) is not int or type(y) is not int: pay(h(x) + h(y) + 1, 0); return NONE
    a, b, m, p = widths(x, y); r = x - y if x > y else 0; pay(a + b + a + 4 * p + 2 * (m + 1), bits(r)); return r
def compare(x, y):
    if type(x) is not int or type(y) is not int: pay(h(x) + h(y) + 1, 0); return NONE
    a, b, m, p = widths(x, y); pay(a + b + 3 + 4 * p + 1 + (2 * m if a == b else 0) + ('price' in FAULT), 2)
    return ('c', 'order', 0 if x < y else 1 if x == y else 2, ('t',))
def mul(x, y):
    a, b, m, p = widths(x, y); R = a + b; r = x * y; pay(a + b + R + 8 * p + 2 * (a * b + R), bits(r)); return r
def divmod_(n, d):
    assert d > 0
    a, b, m, p = widths(n, d); R = 3 + max(1, a - b + 1) + min(a, b); q, r = divmod(n, d)
    w = a + b + R + (b + 1 + 8 * p) + 8 * a * (b + 1) + 2 * R if a >= b else a + b + R + 8 * p + 2 * R
    pay(w, 3 + bits(q) + bits(r)); return ('t', q, r)
def get(t, i):
    if type(t) is not int and t[0] == 't' and type(i) is int:
        if i < len(t) - 1: pay(2 + bits(i), 0); return t[i + 1]
        pay(1 + bits(i) + 1, 0); return NONE
    pay(h(t) + h(i) + 1, 0); return NONE
def length(t):
    if type(t) is int or t[0] != 't': pay(h(t) + 1, 0); return NONE
    j = len(t) - 1; pay(1 + bits(j), bits(j)); return j
def tup(*v): pay(sum(map(h, v)) + len(v) + 1, len(v) + 1); return ('t',) + v
def case(ch, j, v): pay(h(v) + 2, 2); return ('c', ch, j, v)
PRIM = dict(add='add', sub='sub', compare='compare', mul='mul', divmod='divmod_')
def pool_value(pool, k):
    v = pool[k]
    if type(v) is int: return v
    if v[0] == 'tuple': return ('t',) + tuple(pool_value(pool, x) for x in v[1])
    assert v[0] == 'case'; return ('c', v[1], v[3], pool_value(pool, v[4]))
def build(doc):
    """returns run(value) -> (result, W, C, paid) and the source text"""
    src, lits = [], {}
    for f, d in doc['program']['definitions'].items():
        s, n, names = d['sites'], [0], {f + '.' + p: 'p%d' % i for i, p in enumerate(d['parameters'])}
        out = ['def F_%s(%s):' % (f, ','.join('p%d' % i for i in range(len(d['parameters'])))), '  CALLS[%r] = CALLS.get(%r, 0) + 1' % (f, f)]
        def go(k, ind):
            def put(x): out.append('  ' * ind + x)
            def new(): n[0] += 1; return 'v%d' % n[0]
            e = s[k]; t = e[0]
            if t == 'local': v = names[e[1]]; put('pay(1,0)'); return v
            if t == 'literal': key = 'L_' + e[1]; lits[key] = pool_value(doc['pool'], e[1]); put('pay(1,0)'); return key
            if t == 'let':
                v = go(e[1], ind); names[f + '.' + k] = v; return go(e[2], ind)
            if t == 'case_of':
                w, r = go(e[1], ind), new(); assert e[4] is None
                put('if type(%s) is int or %s[0] != "c" or %s[1] != %r: %s = NONE' % (w, w, w, e[2], r))
                for j, (tag, body) in enumerate(e[3]):
                    put('elif %s[2] == %d:' % (w, tag)); b = new(); out.append('  ' * (ind + 1) + '%s = %s[3]' % (b, w)); names['%s.%s.b%d' % (f, k, j)] = b
                    x = go(body, ind + 1); out.append('  ' * (ind + 1) + '%s = %s' % (r, x))
                put('else: raise ValueError("no arm")'); return r
            args = [go(x, ind) for x in (e[2] if t in ('call', 'prim') else e[1] if t == 'tuple' else [e[3]] if t == 'case' else e[1:])]; r = new()
            if t == 'call': put('pay(1,0)'); put('%s = F_%s(%s)' % (r, e[1], ','.join(args)))
            elif t == 'prim': put('%s = %s(%s)' % (r, PRIM[e[1]], ','.join(args)))
            elif t == 'tuple': put('%s = tup(%s)' % (r, ','.join(args)))
            elif t == 'case': put('%s = case(%r, %d, %s)' % (r, e[1], e[2], args[0]))
            elif t in ('get', 'length'): put('%s = %s(%s)' % (r, t, ','.join(args)))
            else: raise ValueError(e)
            return r
        out.append('  return ' + go(d['root'], 1)); src += out
    env = dict(globals(), **lits); env['CALLS'] = calls = {}; exec('\n'.join(src), env); entry = env['F_' + doc['program']['entry']]
    def run(v):
        M[:] = [0, 0, 0]; calls.clear(); pay(1, 0); r = entry(v); return r, M[0], M[1], M[2]
    run.calls = calls; return run
def show(v):
    if type(v) is int: return str(v)
    if v[0] == 't': return '⟨' + ','.join(map(show, v[1:])) + '⟩'
    return '%s.%d(%s)' % (v[1], v[2], show(v[3]))
def put(doc, value):
    """same document with another offered value; pool content stays unique; old input entries are kept only if a literal uses them"""
    import copy
    d = copy.deepcopy(doc); lit = {e[1] for f in d['program']['definitions'].values() for e in f['sites'].values() if e[0] == 'literal'} | set(d['builtin_pool'])
    old, pool, key = d['pool'], {}, {}
    def add_(v):
        if v in key: return key[v]
        if type(v) is int: x = v
        elif v[0] == 't': x = ['tuple', [add_(y) for y in v[1:]]]
        else: x = ['case', v[1], dict(zsign=2, option=2, order=3)[v[1]], v[2], add_(v[3])]
        k = 'p%d' % len(pool); pool[k] = x; key[v] = k; return k
    top = add_(value); m = {k: add_(pool_value(old, k)) for k in sorted(lit)}
    for f in d['program']['definitions'].values():
        for e in f['sites'].values():
            if e[0] == 'literal': e[1] = m[e[1]]
    d['pool'], d['admissions'], d['builtin_pool'], d['grant'] = pool, dict(H=top), [m[k] for k in d['builtin_pool']], dict(W=10**9, C=10**9)
    d['offered'] = ['H']; return d
