"""usage: proof.py SRC : the invariants of the REPORT's section 2 on every state; the four program files against the start documents; the paid total."""
import sys, json, math
S = sys.argv[1]; load = lambda f: json.load(open(S + '/' + f)); from tree import build
def run(a, b, division, flip=False):
    u, v, P, Q, R, T = a, b, 1, 0, 0, 1; n = 0; g = math.gcd(a, b)            # T is the REPORT's S
    while True:
        assert u == a * P - b * Q and v == b * T - a * R and P * T - Q * R == 1 and math.gcd(u, v) == g and min(P, Q, R, T) >= 0
        assert a == T * u + Q * v and b == R * u + P * v                        # the inverse system
        if u and v: assert T + Q <= a // g and R + P <= b // g                 # stronger than the REPORT's bound
        if not u or not v: break
        old = u + v; m = max(u, v); eq = u == v
        if u < v: q = v // u if division else 1; v -= q * u; R += q * P; T += q * Q
        else: q = u // v if division else 1; u -= q * v; P += q * R; Q += q * T
        n += 1; assert u + v < old and (eq or division or max(u, v) < m)
    if not u: c = (v, Q, P, -R, T) if not flip else (v, Q, P, R, T)
    else: c = (u, T, R, P, -Q)
    if a == b == 0: c = (0,) * 5
    d, p, q, x, y = c; return n, d == g and d * p == a and d * q == b and a * x + b * y == d and (not (a and b) or abs(x) <= b // d and abs(y) <= a // d)
N = 200; most = 0
for a in range(N + 1):
    for b in range(N + 1):
        for div in 0, 1:
            n, ok = run(a, b, div); assert ok, (a, b)
            if not div: assert n <= max(a, b); most += n == max(a, b) > 0
print('invariants, inversion, signs and bounds hold on every state, pairs 0..%d, both forms; pairs with exactly M subtractions: %d' % (N, most))
print('planted sign fault in the inversion: false certificates', sum(not run(a, b, 0, True)[1] for a in range(30) for b in range(30)), 'of 900')
# program files: name trees against resolved trees
def tree_of(doc):
    out = {}
    for f, d in doc['program']['definitions'].items():
        s = d['sites']; pool = doc['pool']
        def go(k, env):
            e = s[k]; t = e[0]
            if t == 'local': return ['local', env[e[1]]]
            if t == 'literal': return ['literal', pool[e[1]]]
            if t == 'let': return ['let', go(e[1], env), go(e[2], {**env, f + '.' + k: len(env)})]
            if t == 'case_of': return [t, go(e[1], env), e[2], [[j, go(x, {**env, '%s.%s.b%d' % (f, k, i): len(env)})] for i, (j, x) in enumerate(e[3])]]
            if t in ('call', 'prim'): return [t, e[1], [go(x, env) for x in e[2]]]
            if t == 'tuple': return [t, [go(x, env) for x in e[1]]]
            if t == 'case': return [t, e[1], e[2], go(e[3], env)]
            return [t] + [go(x, env) for x in e[1:]]
        out[f] = [len(d['parameters']), go(d['root'], {f + '.' + p: i for i, p in enumerate(d['parameters'])})]
    return out
def tree_named(D):
    out = {}
    for f, (ps, b) in D.items():
        def go(e, env, n):
            t = e[0]
            if t == 'local': return ['local', env[e[1]]]
            if t == 'let': return [t, go(e[2], env, n), go(e[3], {**env, e[1]: n}, n + 1)]
            if t == 'case_of': return [t, go(e[1], env, n), e[2], [[a[0], go(a[2], {**env, a[1]: n}, n + 1)] for a in e[3]]]
            if t == 'call': return [t, e[1], [go(x, env, n) for x in e[2]]]
            if t == 'prim': return [t, e[1], [go(x, env, n) for x in e[2:]]]
            if t == 'tuple': return [t, [go(x, env, n) for x in e[1]]]
            if t == 'case': return [t, e[1], e[2], go(e[3], env, n)]
            if t == 'get': return [t, go(e[1], env, n), go(e[2], env, n)]
            return list(e)
        out[f] = [len(ps), go(b, {p: i for i, p in enumerate(ps)}, len(ps))]
    return out
A, B, F = load('START-SUB-48-18.json'), load('START-CHECK-48-18.json'), load('START-PROPOSED-FUTURE.json')
print('PRODUCE', tree_named(load('PRODUCE.json')) == tree_of(A), 'CHECK', tree_named(load('CHECK.json')) == tree_of(B), 'PRODUCEFUTURE', tree_named(load('PRODUCEFUTURE.json')) == tree_of(F))
def fu(t): return ['prim', 'mul', [fu(x) for x in t[2]]] if type(t) is list and t[:2] == ['call', 'times'] else [fu(x) for x in t] if type(t) is list else t
m = {k: v for k, v in tree_of(B).items() if k not in ('times', 'timesloop')}; c = {k.replace('Future', ''): v for k, v in tree_named(load('CHECKFUTURE.json')).items()}
print('CHECKFUTURE equals CHECK with times -> mul:', json.dumps({k: fu(v) for k, v in m.items()}, sort_keys=True).replace('Future', '') == json.dumps(c, sort_keys=True).replace('Future', ''))
P = build(A); extra = sum(P(('t', a, b))[3] for a in range(2, 8) for b in range(1, 9)); sam = sum(z[k][2] for z in load('SAMPLES.json') for k in ('sub', 'check', 'future', 'checkFuture'))
print('paid: 3284640 +', extra, '(48 producers of the refusal panel) +', sam, '(six samples) =', 3284640 + extra + sam)
