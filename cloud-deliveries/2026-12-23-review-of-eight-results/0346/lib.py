"""Independent tools for the review of 0346. Nothing here is taken from the author's scripts.
Values: int = natural, tuple = tuple, C(name,tag,payload) = case.
run_model: interpreter of a program document with prices read from compiler/m2/editions/E3/EDITION.md, E3-b.
run_real: the reference evaluator, output streamed, only the last line and the sums kept.
truth: the statement, written from the mathematics (no use of the program)."""
import json, os, subprocess, sys, itertools
from collections import namedtuple
C = namedtuple('C', 'name tag payload')
E = ()
NONE = C('option', 0, E); FALSE = C('truth', 0, E); TRUE = C('truth', 1, E)
ISO = C('isomorphic', 0, E); NON = C('nonisomorphic', 0, E)
def iso(m): return C('claim', 0, m)
def non(k, a, b): return C('claim', 1, (k, a, b))
def isn(v): return type(v) is int
def ist(v): return isinstance(v, tuple) and not isinstance(v, C)
def bits(x): return x.bit_length() or 1
def h(v): return bits(v) if isn(v) else 1
def show(v):
    if isn(v): return v
    def s(v):
        if isn(v): return str(v)
        if isinstance(v, C): return f'{v.name}.{v.tag}({s(v.payload)})'
        return '⟨' + ','.join(map(s, v)) + '⟩'
    return s(v)

class Stop(Exception): pass
def run_model(prog, x, W=None, Cc=None, gates=None):
    """-> (value or None at a stop, paid W, paid C, events); gates: a set that collects the gates which refused"""
    sys.setrecursionlimit(20000)
    defs = prog['definitions']; st = [0, 0, 0]
    lits = {'zero': 0, 'one': 1, 'two': 2, 'three': 3, 'four': 4, 'false': FALSE, 'true': TRUE, 'empty': E, 'none': NONE,
            'isomorphic': ISO, 'nonisomorphic': NON}
    def pay(w, c):
        if W is not None and st[0] + w > W or Cc is not None and st[1] + c > Cc: raise Stop
        st[0] += w; st[1] += c; st[2] += 1
    def ev(d, S, s, env):
        while True:
            n = S[s]; o = n[0]
            if o == 'local': pay(1, 0); return env[n[1]]
            if o == 'literal': pay(1, 0); return lits[n[1]]
            if o == 'let':
                v = ev(d, S, n[1], env); env = dict(env); env[d + '.' + s] = v; s = n[2]; continue
            if o == 'call':
                a = [ev(d, S, q, env) for q in n[2]]; pay(1, 0); d = n[1]; D = defs[d]; S = D['sites']
                env = {d + '.' + p: v for p, v in zip(D['parameters'], a)}; s = D['root']; continue
            if o == 'tuple':
                a = tuple(ev(d, S, q, env) for q in n[1]); pay(sum(map(h, a)) + len(a) + 1, len(a) + 1); return a
            if o == 'case':
                v = ev(d, S, n[3], env); pay(h(v) + 2, 2); return C(n[1], n[2], v)
            if o == 'case_of':
                v = ev(d, S, n[1], env)
                if not isinstance(v, C) or v.name != n[2]: return NONE
                if gates is not None and n[2] == 'truth' and v.tag == 0 and S[n[3][0][1]] == ['literal', 'false']: gates.add((d, s))
                for i, (t, b) in enumerate(n[3]):
                    if t == v.tag: env = dict(env); env[f'{d}.{s}.b{i}'] = v.payload; s = b; break
                else: s = n[4]
                continue
            if o == 'length':
                v = ev(d, S, n[1], env)
                if ist(v): pay(1 + bits(len(v)), bits(len(v))); return len(v)
                pay(h(v) + 1, 0); return NONE
            if o == 'get':
                t = ev(d, S, n[1], env); i = ev(d, S, n[2], env)
                if ist(t) and isn(i) and i < len(t): pay(2 + bits(i), 0); return t[i]
                pay(h(t) + h(i) + 1, 0); return NONE
            x, y = [ev(d, S, q, env) for q in n[2]]
            if not (isn(x) and isn(y)): pay(h(x) + h(y) + 1, 0); return NONE
            a, b = bits(x), bits(y); m = max(a, b); p = bits(2 * (a + b + 2))
            if n[1] == 'add': pay(a + b + (m + 1) + 4 * p + 2 * (m + 1), bits(x + y)); return x + y
            if n[1] == 'sub': r = max(0, x - y); pay(a + b + a + 4 * p + 2 * (m + 1), bits(r)); return r
            pay(a + b + 3 + 4 * p + 1 + (2 * m if a == b else 0), 2); return C('order', (x > y) - (x < y) + 1, E)
    try:
        pay(1, 0); D = defs[prog['entry']]
        v = ev(prog['entry'], D['sites'], D['root'], {prog['entry'] + '.' + D['parameters'][0]: x})
    except Stop: v = None
    return v, st[0], st[1], st[2]

def document(prog, x, name, W=10**7, Cc=10**7):
    pool = {}; seen = {}
    cnt = {'option': 2, 'truth': 2, 'order': 3, 'claim': 2, 'isomorphic': 1, 'nonisomorphic': 1}
    def key(v): return ('c', v.name, v.tag, key(v.payload)) if isinstance(v, C) else ('n', v) if isn(v) else ('t',) + tuple(map(key, v))
    def put(v, label=None):
        k = key(v)
        if k in seen: return seen[k]
        r = v if isn(v) else ['case', v.name, cnt[v.name], v.tag, put(v.payload)] if isinstance(v, C) else ['tuple', [put(a) for a in v]]
        label = label or 'u%d' % len(pool); pool[label] = r; seen[k] = label; return label
    for l, v in [('zero', 0), ('one', 1), ('two', 2), ('three', 3), ('four', 4), ('empty', E), ('none', NONE), ('false', FALSE), ('true', TRUE), ('isomorphic', ISO), ('nonisomorphic', NON)]: put(v, l)
    r = put(x)
    return {'batch': 'R0346', 'start': name, 'context': {'admission': 'a', 'admission_map': 'm', 'build': 'b', 'descriptors': {'canonical': 'c', 'hash': 'e72c0d21614c333e4a4f9c92c7f45d6eea9b1cce69246ea524d5b57d4b45e72e', 'profile': 'a3b-pair'}, 'export': 'b', 'program': 'group-certificate', 'schedule': 'no-external-interruption', 'scope': 'serial-root'},
            'pool': pool, 'admissions': {'H': r}, 'offered': ['H'], 'grant': {'W': W, 'C': Cc}, 'declarations': [['claim', 2], ['isomorphic', 1], ['nonisomorphic', 1]],
            'program': prog, 'selection': ['check', 'entry', 1], 'builtin_pool': ['empty', 'none']}

EV = os.environ.get('LOOM_EVALUATOR', 'evaluator')
def run_raw(raw, key, timeout=60):
    p = subprocess.Popen([EV, key, 'ordinary', 'program-stdin', str(len(raw))], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    try: p.stdin.write(raw); p.stdin.close()
    except BrokenPipeError: pass
    last = prev = b''; ev = 0
    for line in p.stdout:
        if b'"kind":"private-event"' in line: ev += 1; prev = line
        last = line
    err = p.stderr.read().decode(errors='replace'); code = p.wait()
    if code: return ('exit', code, err[:200]), None, None, ev
    j = json.loads(last)
    pair = json.loads(prev)['committed_pair'] if prev else [0, 0]
    if j['kind'] != 'public-projection': return (j['kind'], j['report']['cause']), 0, 0, ev
    q = j['projection']
    return (q.get('result') if 'result' in q else ('stop', q['stop'].get('axis'))), pair[0], pair[1], ev
def run_real(prog, x, name='t', W=10**7, Cc=10**7):
    raw = json.dumps(document(prog, x, name, W, Cc), separators=(',', ':')).encode()
    return run_raw(raw, 'R0346/' + name)

# ---- the statement ----
def is_group(T, n):
    r = range(n)
    return n >= 1 and ist(T) and len(T) == n and all(ist(a) and len(a) == n and all(isn(e) and e < n for e in a) for a in T) \
        and all(T[0][i] == i == T[i][0] for i in r) and all(any(T[i][j] == 0 == T[j][i] for j in r) for i in r) \
        and all(T[T[i][j]][k] == T[i][T[j][k]] for i in r for j in r for k in r)
def nats(v, n, k): return ist(v) and len(v) == k and all(isn(e) and e < n for e in v)
def good_part(A, n, mode):
    if not (ist(A) and len(A) == 4): return False
    T, inv, g, w = A
    if not is_group(T, n) or not nats(inv, n, n) or any(T[i][inv[i]] or T[inv[i]][i] for i in range(n)): return False
    if mode == 0: return True
    if not ist(g) or len(g) > n or not nats(g, n, len(g)) or len(set(g)) != len(g): return False
    if not (ist(w) and len(w) == n and all(ist(r) and len(r) == 3 and all(map(isn, r)) for r in w)): return False
    if w[0] != (0, 0, 0) or sorted(r[0] for r in w) != list(range(n)): return False
    return all(p < i and q < len(g) and T[w[p][0]][g[q]] == e for i, (e, p, q) in enumerate(w) if i)
def order_of(T, x):
    y = x; k = 1
    while y: y = T[y][x]; k += 1
    return k
def truth(x):
    """'iso' / 'non' when the certificate is a right one by the pages' format, else 'refuse'"""
    if not (ist(x) and len(x) == 4): return 'refuse'
    A, B, m, c = x
    if not (isn(m) and m < 2 and ist(A) and A and ist(A[0]) and isinstance(c, C) and c.name == 'claim'): return 'refuse'
    n = len(A[0])
    if not (good_part(A, n, m) and good_part(B, n, m)): return 'refuse'
    S, T, p = A[0], B[0], c.payload; r = range(n)
    if c.tag == 0:
        return 'iso' if nats(p, n, n) and len(set(p)) == n and all(p[S[i][j]] == T[p[i]][p[j]] for i in r for j in r) else 'refuse'
    if not (ist(p) and len(p) == 3 and all(map(isn, p)) and 1 <= p[0] <= n and p[1] != p[2]): return 'refuse'
    return 'non' if [sum(order_of(t, i) == p[0] for i in r) for t in (S, T)] == [p[1], p[2]] else 'refuse'
def kind(v):
    if isinstance(v, C): v = show(v)
    return {'isomorphic.0(⟨⟩)': 'iso', 'nonisomorphic.0(⟨⟩)': 'non', 'truth.0(⟨⟩)': 'refuse', 'option.0(⟨⟩)': 'refuse'}.get(v, 'OTHER ' + str(v)) if isinstance(v, str) else 'OTHER ' + str(v)

# ---- own groups, as permutation groups or pairs ----
def table(els, mul):
    ix = {e: i for i, e in enumerate(els)}
    return tuple(tuple(ix[mul(a, b)] for b in els) for a in els)
def gen(perms):
    """closure of permutations; identity first"""
    e = tuple(range(len(perms[0]))); L = [e]
    for a in L:
        for g in perms:
            c = tuple(g[a[i]] for i in e)
            if c not in L: L.append(c)
    return table(L, lambda a, b: tuple(b[a[i]] for i in e))
def cert(T, g=None):
    n = len(T); inv = tuple(next(j for j in range(n) if T[i][j] == 0) for i in range(n)); g = g or []; g = list(g)
    while True:
        w = [(0, 0, 0)]; s = {0}
        for i, r in enumerate(w):
            for q, y in enumerate(g):
                e = T[r[0]][y]
                if e not in s: s.add(e); w.append((e, i, q))
        if len(s) == n: return (T, inv, tuple(g), tuple(w))
        g.append(min(set(range(n)) - s))
def rename(T, p):
    n = len(T); q = [0] * n
    for i, a in enumerate(p): q[a] = i
    return tuple(tuple(p[T[q[i]][q[j]]] for j in range(n)) for i in range(n))
def cyc(n): return gen([tuple((i + 1) % n for i in range(n))])
def parsed(v): return tuple(map(parsed, v)) if isinstance(v, list) else v
