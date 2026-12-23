"""lang.py: an interpreter, written from PROGRAM-INPUT.md and the recorded price rows, for the few forms the 0419 programs use.
run(prog, value) -> (answer, W, C, E). The value may contain Unk objects: they are decided at the first look
(see search.py), so all inputs that a program can tell apart are gone through without listing whole inputs."""
import sys
sys.setrecursionlimit(20000)
wd = lambda n: max(1, n.bit_length())
class Con:                      # constructor value of a named choice; all here carry the empty tuple
    __slots__ = ('ch', 'tag')
    def __init__(s, ch, tag): s.ch, s.tag = ch, tag
NONE = Con('option', 0)
def constant(k):                # the pool names the generator uses
    if k[0] == 'n' and k[1:].isdigit(): return int(k[1:])
    return {'none': NONE, 'yes': Con('truth', 1), 'no': Con('truth', 0)}.get(k) or Con({'res': 'color_result', 'ord': 'ord4'}[k[:3]], int(k[3:]))
def isn(x): return type(x) is int
class Unk:
    """state None = not looked at; int; 'nonnat' = not a number, else open; 'other' = neither number nor tuple; tuple of Unk"""
    __slots__ = ('st', 'ask')
    def __init__(s, ask): s.st, s.ask = None, ask
    def num(s):
        if s.st is None: s.st = s.ask('num')
        return s.st if isn(s.st) else NONE
    def tup(s):
        if s.st is None or s.st == 'nonnat':
            k = s.ask('tup'); s.st = 'other' if k is None else tuple(Unk(s.ask) for _ in range(k))
        return s.st if type(s.st) is tuple else NONE
num = lambda v: v.num() if type(v) is Unk else v
tup = lambda v: v.tup() if type(v) is Unk else v
def show(v):
    if type(v) is Unk: return show(v.st) if type(v.st) in (int, tuple) else '?' if v.st is None else 'x'
    return [show(x) for x in v] if type(v) in (tuple, list) else v
def freeze(v): return tuple(freeze(x) for x in v) if type(v) is list else NONE if v == 'NONE' else Con('truth', 1) if v == 'TRUE' else v
def run(prog, value, entry=None, hook=None):
    """hook(f, args): a stand-in for a call (returns None for no stand-in); entry: start at another definition"""
    D = prog['definitions']; P = [0, 0, 0]
    def pay(w, c=0): P[0] += w; P[1] += c; P[2] += 1
    h = lambda x: wd(x) if isn(x) else 1
    def call(f, args):
        d = D[f]
        if 'rules' in d:
            v = args[0]
            for r in d['rules']:
                p = r['patterns'][0]
                if p[0] == 'var' or (type(v) is Con and p[1] == v.ch and p[2] == v.tag): return site(d['sites'], r['body'], {}, f)
            raise ValueError('no rule')
        assert len(args) == len(d['parameters'])
        return site(d['sites'], d['root'], {f + '.' + p: a for p, a in zip(d['parameters'], args)}, f)
    def site(T, s, env, f):
        while True:
            k = T[s]; o = k[0]
            if o == 'literal': pay(1); return constant(k[1])
            if o == 'local': pay(1); return env[k[1]]
            if o == 'let': env = {**env, f + '.' + s: site(T, k[1], env, f)}; s = k[2]; continue
            if o == 'case_of':
                v = site(T, k[1], env, f)
                if type(v) is not Con or v.ch != k[2]: return NONE
                s = next((b for t, b in k[3] if t == v.tag), k[4]); continue
            if o == 'call':
                a = [site(T, x, env, f) for x in k[2]]; pay(1)
                if hook:
                    q = hook(k[1], a)
                    if q is not None: return q
                return call(k[1], a)
            if o == 'length':
                t = tup(site(T, k[1], env, f))
                if type(t) is not tuple: pay(h(t) + 1); return NONE
                pay(1 + wd(len(t)), wd(len(t))); return len(t)
            if o == 'get':
                t = tup(site(T, k[1], env, f)); i = num(site(T, k[2], env, f))
                if type(t) is tuple and isn(i) and i < len(t): pay(2 + wd(i)); return t[i]
                pay(h(t) + h(i) + 1); return NONE
            if o == 'prim':
                x, y = (num(site(T, q, env, f)) for q in k[2])
                if not (isn(x) and isn(y)): pay(h(x) + h(y) + 1); return NONE
                a, b = wd(x), wd(y); m = max(a, b); p = 4 * wd(2 * (a + b + 2))
                if k[1] == 'compare': pay(a + b + 4 + p + (2 * m if a == b else 0), 2); return Con('order', (x > y) - (x < y) + 1)
                v = x + y if k[1] == 'add' else max(x - y, 0)
                pay(a + b + (m + 1 if k[1] == 'add' else a) + p + 2 * (m + 1), wd(v)); return v
            raise ValueError(o)
    pay(1); v = call(entry or prog['entry'], [value if type(value) is Unk else freeze(value)])
    return v.ch + '.' + str(v.tag), P[0], P[1], P[2]
