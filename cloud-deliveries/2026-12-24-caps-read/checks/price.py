"""Run a program of the shelf and add up its price, by the table of edition 4 (docs/start/SHEET.md), without writing a record.
Written for this check from SHEET.md. checks/agree.py compares it with the evaluator. Values: int, tuple, ('c', choice, number, payload)."""
import sys
sys.setrecursionlimit(1_000_000)
NONE = ('c', 'option', 0, ())

def bits(n): return n.bit_length() or 1
def isnat(v): return type(v) is int
def iscase(v): return type(v) is tuple and len(v) == 4 and v[0] == 'c'
def istup(v): return type(v) is tuple and not iscase(v)
def h(v): return bits(v) if isnat(v) else 1

def prim(op, x, y):
    """(work, construction, answer)"""
    if not (isnat(x) and isnat(y)): return h(x)+h(y)+1, 0, NONE
    a, b = bits(x), bits(y); m = max(a, b); p = bits(2*(a+b+2))
    if op == 'add': r = x+y; return a+b+3*(m+1)+4*p, bits(r), r
    if op == 'sub': r = max(0, x-y); return 2*a+b+2*(m+1)+4*p, bits(r), r
    if op == 'compare': return a+b+4+4*p+(2*m if a == b else 0), 2, ('c', 'order', 0 if x < y else 1 if x == y else 2, ())
    if op == 'mul': r = x*y; return a*b+5*(a+b)+8*p, bits(r), r
    if op == 'and': r = x & y; return a+b+2*min(a, b)+4*p+1, bits(r), r
    if op in ('or', 'xor'): r = x | y if op == 'or' else x ^ y; return a+b+2*m+4*p+1, bits(r), r
    if op == 'shl':
        if x == 0: return b+15, 1, 0
        r = a+2**b-1; return a+2*b+2*r+4*bits(2*(r+2)), a+y, x << y
    if op == 'shr':
        if b > bits(a): return a+b+2+4*bits(2*(a+2)), 1, 0
        r = a if b < 2 else max(1, a-2**(b-1)); return a+2*b+2*r+4*bits(2*(a+2)), max(1, a-y), x >> y
    if op == 'divmod':
        if y == 0: return a+b+4, 3, (0, x)
        if b > a: return 3*a+b+8+8*p, a+4, (0, x)
        q, r = divmod(x, y); return 3*a+4*b+10+(a-b+1)*(b+3)+8*p, 3+bits(q)+bits(r), (q, r)
    raise ValueError(op)

class Meter:
    def __init__(self, table):
        self.defs = table['program']['definitions']; self.entry = table['program']['entry']; pool = table['pool']
        def val(k):
            v = pool[k]
            if type(v) is int: return v
            return tuple(map(val, v[1])) if v[0] == 'tuple' else ('c', v[1], v[3], val(v[4]))
        self.pool = {k: val(k) for k in pool}
        self.W = self.C = 0; self.by = {}
    def pay(self, d, s, w, c):
        self.W += w; self.C += c
        if self.count is not None:
            e = self.count.setdefault((d, s), [0, 0, 0]); e[0] += w; e[1] += c; e[2] += 1
    def match(self, p, v, env, pre):
        if p[0] == 'var': env[pre+p[1]] = v; return True
        assert p[0] == 'con'
        return iscase(v) and v[1] == p[1] and v[2] == p[2] and (all(self.match(q, v[3], env, pre) for q in p[3]) if p[3] else v[3] == ())
    def enter(self, name, args):
        d = self.defs[name]
        if 'root' in d: return d['root'], {name+'.'+k: v for k, v in zip(d['parameters'], args)}
        for i, r in enumerate(d['rules']):
            env = {}
            if all(self.match(p, v, env, f'{name}.r{i}.') for p, v in zip(r['patterns'], args)): return r['body'], env
        raise RuntimeError('no rule fits')
    def ev(self, name, s, env):
        sites = self.defs[name]['sites']
        while True:
            x = sites[s]; o = x[0]
            if o == 'local': self.pay(name, s, 1, 0); return env[x[1]]
            if o == 'literal': self.pay(name, s, 1, 0); return self.pool[x[1]]
            if o == 'let': env[f'{name}.{s}'] = self.ev(name, x[1], env); s = x[2]; continue
            if o == 'prim':
                w, c, v = prim(x[1], self.ev(name, x[2][0], env), self.ev(name, x[2][1], env)); self.pay(name, s, w, c); return v
            if o == 'get':
                t = self.ev(name, x[1], env); i = self.ev(name, x[2], env)
                if istup(t) and isnat(i) and i < len(t): self.pay(name, s, 2+bits(i), 0); return t[i]
                self.pay(name, s, h(t)+h(i)+1, 0); return NONE
            if o == 'length':
                t = self.ev(name, x[1], env)
                if istup(t): self.pay(name, s, 1+bits(len(t)), bits(len(t))); return len(t)
                self.pay(name, s, h(t)+1, 0); return NONE
            if o == 'tuple':
                t = tuple(self.ev(name, a, env) for a in x[1]); self.pay(name, s, sum(map(h, t))+len(t)+1, len(t)+1); return t
            if o == 'case': v = self.ev(name, x[-1], env); self.pay(name, s, h(v)+2, 2); return ('c', x[1], x[2] if len(x) == 4 else x[3], v)
            if o == 'case_of':
                v = self.ev(name, x[1], env)
                if not (iscase(v) and v[1] == x[2]): return NONE
                for i, (j, b) in enumerate(x[3]):
                    if v[2] == j: env[f'{name}.{s}.b{i}'] = v[3]; s = b; break
                else: s = x[4]
                if s is None: return NONE
                continue
            if o == 'call':
                args = [self.ev(name, a, env) for a in x[2]]; self.pay(name, s, 1, 0)
                name = x[1]; s, env = self.enter(name, args); sites = self.defs[name]['sites']; continue
            raise ValueError(o)
    def run(self, value, count=False):
        self.W, self.C, self.count = 1, 0, {} if count else None
        s, env = self.enter(self.entry, [value]); return self.ev(self.entry, s, env), self.W, self.C

def value(v):
    """The form of run.py's adapt: a case is ('case', choice, number, payload)."""
    if type(v) is int: return v
    if len(v) == 4 and v[0] == 'case': return ('c', v[1], v[2], value(v[3]))
    return tuple(map(value, v))
