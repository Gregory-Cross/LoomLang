"""A small interpreter of Loom programs, used only to compare operations.
trace(start) gives the operations in order as (event, operands, result, site); it is itself
checked against the evaluator's own record, event by event and site by site (opcheck.py)."""
import sys
sys.setrecursionlimit(200000)
sys.set_int_max_str_digits(0)
import threading

NONE = ('case', 'option', 0, ())

def decode(doc):
    pool, done = doc['pool'], {}
    def get(k):
        if k not in done:
            v = pool.get(k) if k in pool else {'empty': ['tuple', []], 'none': ['case', 'option', 2, 0, 'empty']}[k]
            if isinstance(v, int): r = v
            elif v[0] == 'natural': r = int('0' + v[2][::-1], 2)
            elif v[0] == 'tuple': r = tuple(map(get, v[1]))
            else: r = ('case', v[1], v[3], get(v[4]))
            done[k] = r
        return done[k]
    return get

def is_case(v): return isinstance(v, tuple) and len(v) == 4 and v[0] == 'case'

def prim(op, a, b):
    if not (isinstance(a, int) and isinstance(b, int)): return NONE
    if op == 'compare': return ('case', 'order', 0 if a < b else 1 if a == b else 2, ())
    if op == 'divmod': return divmod(a, b) if b else (0, a)
    return {'add': lambda: a + b, 'sub': lambda: max(0, a - b), 'mul': lambda: a * b, 'shl': lambda: a << b,
            'shr': lambda: a >> b, 'and': lambda: a & b, 'or': lambda: a | b, 'xor': lambda: a ^ b}[op]()

def trace(doc):
    lit, defs, out = decode(doc), doc['program']['definitions'], []
    names = {}
    for name, d in defs.items():
        for s, e in d['sites'].items():
            if e[0] == 'case_of':
                for i, (_, b) in enumerate(e[3]): names[name + '.' + s + '.b%d' % i] = 1
    def match(p, v, env, pre):
        if p[0] == 'var': env[pre + p[1]] = v; return True
        if not (is_case(v) and v[1] == p[1] and v[2] == p[2]): return False
        return match(p[3][0], v[3], env, pre) if p[3] else v[3] == ()
    def call(name, args):
        while True:
            d = defs[name]
            if 'rules' in d:
                for i, r in enumerate(d['rules']):
                    env = {}
                    if all(match(p, v, env, '%s.r%d.' % (name, i)) for p, v in zip(r['patterns'], args)): root = r['body']; break
                else: raise ValueError('no rule fits')
            else:
                env, root = {name + '.' + p: v for p, v in zip(d['parameters'], args)}, d['root']
            r = body(name, d['sites'], env, root)
            if r[0] == 'value': return r[1]
            name, args = r[1], r[2]
    def body(name, sites, env, k):
        def ev(k):
            r = go(k, False)
            return r[1]
        def go(k, tail):
            while True:
                e = sites[k]; o = e[0]; at = name + '.' + k
                if o == 'let': env[at] = ev(e[1]); k = e[2]; continue
                if o == 'case_of':
                    v = ev(e[1])
                    if not (is_case(v) and v[1] == e[2]): return 'value', NONE
                    for i, (n, b) in enumerate(e[3]):
                        if n == v[2]: env[at + '.b%d' % i] = v[3]; k = b; break
                    else:
                        k = e[4]
                        if k is None: return 'value', NONE
                    continue
                if o == 'local': out.append(('local', (), None, at)); return 'value', env[e[1]]
                if o == 'literal': out.append(('literal', (), None, at)); return 'value', lit(e[1])
                if o == 'call':
                    a = [ev(x) for x in e[2]]
                    out.append(('call', tuple(a), None, at))
                    return ('call', e[1], a) if tail else ('value', call(e[1], a))
                if o == 'tuple': r = tuple([ev(x) for x in e[1]]); out.append(('tuple', r, r, at)); return 'value', r
                if o == 'case': v = ev(e[3]); r = ('case', e[1], e[2], v); out.append(('case', (v,), r, at)); return 'value', r
                if o == 'length':
                    v = ev(e[1]); r = len(v) if isinstance(v, tuple) and not is_case(v) else NONE
                    out.append(('length', (v,), r, at)); return 'value', r
                if o == 'get':
                    v, i = ev(e[1]), ev(e[2])
                    ok = isinstance(v, tuple) and not is_case(v) and isinstance(i, int) and i < len(v)
                    r = v[i] if ok else NONE
                    out.append(('get', (v, i), r, at)); return 'value', r
                a, b = ev(e[2][0]), ev(e[2][1]); r = prim(e[1], a, b)
                out.append((e[1], (a, b), r, at)); return 'value', r
        return go(k, True)
    box = []
    def start(): box.append(call(doc['program']['entry'], [lit(doc['admissions'][doc['offered'][0]])]))
    threading.stack_size(512 * 1024 * 1024)
    t = threading.Thread(target=start); t.start(); t.join()
    return box[0], out
