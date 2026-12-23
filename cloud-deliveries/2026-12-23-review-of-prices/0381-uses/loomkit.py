"""Small builder and price calculator for E4 programs, written from table E4-b and table E3-b.
Expressions: ('lit',v) ('var',name) ('let',name,init,body) ('op',name,x,y) ('get',t,i) ('tup',[..])
('if0',x,yes,no): compare x with 0, analyse the order case. Values: int or tuple."""
import json, os, subprocess
bits = lambda x: max(1, x.bit_length())
h = lambda v: bits(v) if isinstance(v, int) else 1
FAULT = os.environ.get('FAULT', '')

def price(op, x, y):
    """[work, construction], result; both operands are numbers"""
    a, b = bits(x), bits(y); m = max(a, b); p = bits(2*(a+b+2)); s = a+b
    if op == 'add': return s+(m+1)+4*p+2*(m+1), bits(x+y), x+y
    if op == 'sub': r = max(0, x-y); return s+a+4*p+2*(m+1), bits(r), r
    if op == 'mul': return s+s+8*p+2*(a*b+s), bits(x*y), x*y
    if op == 'and': return s+min(a, b)+4*p+(2*(m+1) if FAULT != 'and' else 2*m), bits(x & y), x & y
    if op == 'or': return s+m+4*p+2*(m+1), bits(x | y), x | y
    if op == 'xor': return s+m+4*p+2*(m+1), bits(x ^ y), x ^ y
    if op == 'compare': return s+3+4*p+1+(2*m if a == b else 0), 2, ('order', (x > y)-(x < y)+1)
    if op == 'divmod':
        if y == 0: return s+4, 3, (0, x)
        q, r = divmod(x, y); R = a+4
        if a < b: return s+R+8*p+2*R, R, (q, r)
        B, K = b+1, a-b+1
        return s+R+B+8*p+2*B+2*K*(3*B+1)+2*b+3, 3+bits(q)+bits(r), (q, r)
    if op == 'shl':
        R = a+2**b-1; p = bits(2*(R+2)); return s+R+4*p+b+1+R, bits(x << y), x << y
    if op == 'shr':
        p = bits(2*(a+2))
        if b > bits(a): return s+1+4*p+1, 1, 0
        R = max(1, a-(2**(b-1) if b > 1 else 0)); return s+R+4*p+b+R, bits(x >> y), x >> y

def model(expr, inp):
    W = C = n = 0; log = []
    def pay(w, c, what):
        nonlocal W, C, n; W += w; C += c; n += 1; log.append((what, w, c))
    def go(e, env):
        k = e[0]
        if k == 'lit': pay(1, 0, 'read'); return e[1]
        if k == 'var': pay(1, 0, 'read'); return env[e[1]]
        if k == 'let': v = go(e[2], env); return go(e[3], {**env, e[1]: v})
        if k == 'tup':
            v = tuple(go(x, env) for x in e[1]); pay(sum(map(h, v))+len(v)+1, len(v)+1, 'tuple'); return v
        if k == 'get':
            t = go(e[1], env); i = go(e[2], env); assert i < len(t); pay(2+bits(i), 0, 'get'); return t[i]
        if k == 'op':
            x = go(e[2], env); y = go(e[3], env); w, c, v = price(e[1], x, y); pay(w, c, f'{e[1]}({bits(x)},{bits(y)})'); return v
        if k == 'if0':
            x = go(e[1], env); pay(1, 0, 'read'); w, c, v = price('compare', x, 0); pay(w, c, f'compare({bits(x)},1)')
            return go(e[2] if v[1] == 1 else e[3], env)
        raise ValueError(k)
    pay(1, 0, 'entry'); v = go(expr, {'in': inp}); return v, W, C, n, log

def document(expr, inp, name='t', W=10**9, C=10**9):
    pool, seen, sites = {}, {}, {}
    def ref(v):
        key = json.dumps(v)
        if key not in seen:
            e = v if isinstance(v, int) else ['tuple', [ref(x) for x in v]]; seen[key] = f'v{len(seen)}'; pool[seen[key]] = e
        return seen[key]
    def site(node):
        s = f's{len(sites)}'; sites[s] = node; return s
    def go(e, env):
        k = e[0]
        if k == 'lit': return site(['literal', ref(e[1])])
        if k == 'var': return site(['local', env[e[1]]])
        if k == 'let':
            s = site(None); a = go(e[2], env); sites[s] = ['let', a, go(e[3], {**env, e[1]: 'm.'+s})]; return s
        if k == 'tup': return site(['tuple', [go(x, env) for x in e[1]]])
        if k == 'get': a = go(e[1], env); return site(['get', a, go(e[2], env)])
        if k == 'op': a = go(e[2], env); return site(['prim', e[1], [a, go(e[3], env)]])
        if k == 'if0':
            c = site(['prim', 'compare', [go(e[1], env), site(['literal', ref(0)])]])
            return site(['case_of', c, 'order', [[1, go(e[2], env)]], go(e[3], env)])
    root = go(expr, {'in': 'm.p'}); i = ref(inp)
    return json.dumps({'batch': 'R', 'start': name, 'context': {'admission': 'A', 'admission_map': 'M', 'build': 'B', 'descriptors': {'canonical': 'K', 'hash': 'H', 'profile': 'a4-pair'}, 'export': 'b', 'program': 'P', 'schedule': 'no-external-interruption', 'scope': 'serial-root'},
        'pool': pool, 'builtin_pool': [], 'admissions': {'h': i}, 'offered': ['h'], 'grant': {'W': W, 'C': C}, 'declarations': [],
        'program': {'entry': 'm', 'definitions': {'m': {'parameters': ['p'], 'root': root, 'sites': sites}}}, 'selection': ['m', 'entry', 1]}, separators=(',', ':'))

def e4(doc, tool):
    r = subprocess.run(['node', '--max-old-space-size=1500', tool, 'ordinary'], input=doc.encode(), stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=60)
    if r.returncode: raise SystemExit(f'evaluator exit {r.returncode}: {r.stderr[-300:]}')
    n = 0; last = None
    for l in r.stdout.split(b'\n'):
        if l.startswith(b'{'):
            o = json.loads(l)
            if o['kind'] == 'private-event': n += 1; last = o
            elif o['kind'] == 'public-projection': res = o['projection'].get('result')
    show = res if isinstance(res, int) else eval(res.replace('⟨', '(').replace('⟩', ',)').replace(',,', ','))
    return show, *last['committed_pair'], n

L = lambda v: ('lit', v); V = lambda n: ('var', n)
O = lambda op, x, y: ('op', op, x if isinstance(x, tuple) else L(x), y if isinstance(y, tuple) else L(y))
G = lambda t, i: ('get', t, i if isinstance(i, tuple) else L(i))
def lets(pairs, body):
    for n, e in reversed(pairs): body = ('let', n, e, body)
    return body
