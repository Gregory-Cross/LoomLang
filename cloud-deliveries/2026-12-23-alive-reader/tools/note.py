"""Readable notation -> start document. Written for this review.
  main(x) = f(x) + f(f(x))      <a,b>  <>  e[i]  opt.1(e)  truth.0(e)  let t = e in e   cmp len mul divmod shl shr and or xor (functions)
  case e of order {0(l) -> e; 1(k) -> e} else e       twice(add, e): e is one site for both operands
A definition by rules has several lines of one name, or a case pattern."""
import re, json
COUNT = {'option': 2, 'order': 3, 'truth': 2}
PRIM = {'cmp': 'compare', **{o: o for o in 'mul divmod shl shr and or xor add sub'.split()}}
TOK = re.compile(r'\s*(->|\d+|[A-Za-z_]\w*|.)')

class Reader:
    def __init__(s, text): s.t = [m for m in TOK.findall(text) if m.strip()]; s.i = 0
    def peek(s, k=0): return s.t[s.i + k] if s.i + k < len(s.t) else ''
    def take(s, want=None):
        t = s.peek(); s.i += 1
        if want is not None and t != want: raise SyntaxError('%r wanted, %r found in %s' % (want, t, ' '.join(s.t)))
        return t
    def many(s, end, item):
        out = []
        while s.peek() != end:
            out.append(item())
            if s.peek() == ',': s.take()
        s.take(end); return out
    def ex(s):
        if s.peek() == 'let':
            s.take(); n = s.take(); s.take('='); a = s.ex(); s.take('in'); return ('let', n, a, s.ex())
        if s.peek() == 'case':
            s.take(); a = s.ex(); s.take('of'); c = s.take(); s.take('{'); arms = []
            while s.peek() != '}':
                j = int(s.take()); s.take('('); n = s.take(); s.take(')'); s.take('->'); arms.append((j, n, s.ex()))
                if s.peek() == ';': s.take()
            s.take('}'); other = None
            if s.peek() == 'else': s.take(); other = s.ex()
            return ('of', a, c, arms, other)
        a = s.post()
        while s.peek() in ('+', '-'): a = ('prim', 'add' if s.take() == '+' else 'sub', a, s.post())
        return a
    def post(s):
        a = s.atom()
        while s.peek() == '[': s.take(); i = s.ex(); s.take(']'); a = ('get', a, i)
        return a
    def atom(s):
        t = s.take()
        if t.isdigit(): return ('lit', int(t))
        if t == '(': a = s.ex(); s.take(')'); return a
        if t == '<': return ('tuple', s.many('>', s.ex))
        if t == '#': return ('lit', s.value())
        if s.peek() == '.': s.take(); j = int(s.take()); s.take('('); a = s.ex(); s.take(')'); return ('case', 'option' if t == 'opt' else t, j, a)
        if s.peek() == '(':
            s.take()
            if t == 'twice': o = s.take(); s.take(','); a = s.ex(); s.take(')'); return ('twice', PRIM[o], a)
            args = s.many(')', s.ex)
            if t == 'len': return ('length', args[0])
            return ('prim', PRIM[t], *args) if t in PRIM else ('call', t, args)
        return ('x', t)
    def value(s):
        t = s.take()
        if t.isdigit(): return int(t)
        if t == '<': return tuple(s.many('>', s.value))
        s.take('.'); j = int(s.take()); s.take('('); v = s.value(); s.take(')'); c = 'option' if t == 'opt' else t
        return ('#', c, j, v)
    def pattern(s):
        t = s.take()
        if s.peek() == '.':
            s.take(); j = int(s.take()); s.take('(')
            if s.peek() == '<': s.take(); s.take('>'); p = None
            else: p = s.pattern()
            s.take(')'); return ('option' if t == 'opt' else t, j, p)
        return t

def program(text):
    defs = {}
    for line in text.strip().splitlines():
        if not line.strip(): continue
        r = Reader(line); n = r.take(); r.take('('); pats = r.many(')', r.pattern); r.take('='); defs.setdefault(n, []).append((pats, r.ex()))
        if r.peek(): raise SyntaxError('left over: ' + ' '.join(r.t[r.i:]))
    return {n: ls[0] if len(ls) == 1 and all(isinstance(p, str) for p in ls[0][0]) else ('rules', ls) for n, ls in defs.items()}

def document(defs, arg, grant, profile, schedule=None):
    pool = {}
    def put(v):
        if isinstance(v, int): k, w = 'n%d' % v, v
        elif v and v[0] == '#': c = put(v[3]); k, w = '%s%d(%s)' % (v[1], v[2], c), ['case', v[1], COUNT[v[1]], v[2], c]
        else: f = [put(x) for x in v]; k, w = 't(' + ' '.join(f) + ')', ['tuple', f]
        pool[k] = w; return k
    inp = put(arg); out = {}
    for d, z in defs.items():
        sites = {}
        def go(e, env):
            s = 's%d' % len(sites); sites[s] = None; k = e[0]
            if k == 'x': n = ['local', env[e[1]]]
            elif k == 'lit': n = ['literal', put(e[1])]
            elif k == 'let': a = go(e[2], env); n = ['let', a, go(e[3], {**env, e[1]: d + '.' + s})]
            elif k == 'tuple': n = ['tuple', [go(x, env) for x in e[1]]]
            elif k == 'case': n = ['case', e[1], e[2], go(e[3], env)]
            elif k == 'length': n = ['length', go(e[1], env)]
            elif k == 'get': a = go(e[1], env); n = ['get', a, go(e[2], env)]
            elif k == 'call': n = ['call', e[1], [go(x, env) for x in e[2]]]
            elif k == 'prim': a = go(e[2], env); n = ['prim', e[1], [a, go(e[3], env)]]
            elif k == 'twice': a = go(e[2], env); n = ['prim', e[1], [a, a]]
            elif k == 'of':
                a = go(e[1], env); arms = [[j, go(b, {**env, x: '%s.%s.b%d' % (d, s, i)})] for i, (j, x, b) in enumerate(e[3])]
                n = ['case_of', a, e[2], arms, go(e[4], env) if e[4] else None]
            else: raise ValueError(k)
            sites[s] = n; return s
        if z[0] == 'rules':
            rules = []
            for r, (pats, body) in enumerate(z[1]):
                env = {}
                def pat(p):
                    if isinstance(p, str): env[p] = '%s.r%d.%s' % (d, r, p); return ['var', p]
                    return ['con', p[0], p[1], [] if p[2] is None else [pat(p[2])]]
                q = [pat(p) for p in pats]; rules.append({'patterns': q, 'body': go(body, env)})
            out[d] = {'parameters': ['q%d' % i for i in range(len(z[1][0][0]))], 'rules': rules, 'sites': sites}
        else: out[d] = {'parameters': z[0], 'root': go(z[1], {p: d + '.' + p for p in z[0]}), 'sites': sites}
    return {'batch': 'r', 'start': 's', 'context': {'admission': 'A0', 'admission_map': 'M0', 'build': 'B0',
        'descriptors': {'canonical': 'K0', 'hash': 'H0', 'profile': profile}, 'export': 'b', 'program': 'P0',
        'schedule': schedule or 'no-external-interruption', 'scope': 'serial-root'}, 'pool': pool, 'admissions': {'input': inp},
        'offered': ['input'], 'grant': grant, 'declarations': [], 'program': {'entry': 'main', 'definitions': out},
        'selection': ['main', 'entry', 1], 'builtin_pool': []}
