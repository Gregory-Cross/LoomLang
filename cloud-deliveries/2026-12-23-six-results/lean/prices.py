"""prices.py EVALUATOR GRID LEANROWS [FAULT] : Python integers and my own transcription of the price formulas of Prices.lean, against
(1) the rows that the Lean functions gave and (2) the evaluator's record (quote, requested work, debit, result). FAULT: price, result, count, short, bool.
Also my own digit algorithms with the evaluator's schedule and their count of steps."""
import json, re, subprocess, sys
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
image, grid, rows = sys.argv[1:4]; fault = sys.argv[4] if len(sys.argv) > 4 else ''
OPS = ['and', 'or', 'xor', 'shl', 'shr', 'mul', 'divmod']
wd = lambda n: max(1, n.bit_length())
def value(op, x, y):
    if op == 'divmod': return (0, x) if y == 0 else (x // y, x % y)
    return ({'and': lambda: x & y, 'or': lambda: x | y, 'xor': lambda: x ^ y, 'shl': lambda: x << y, 'shr': lambda: x >> y, 'mul': lambda: x * y}[op]() + (fault == 'result' and op == 'xor' and x == 7),)
def price(op, x, y):   # (alpha, R, T, gamma) as in Prices.lean; None: no formula there
    a, b = wd(x), wd(y); f = fault == 'price' and a == b == 5
    if op in ('and', 'or', 'xor'):
        R = min(a, b) if op == 'and' else max(a, b); return a+b, R, 4*wd(2*(a+b+2)), R+1+f
    if op == 'shl': R = a+2**b-1; return a+b, R, 4*wd(2*(R+2)), b+1+R+f
    if op == 'shr':
        far = a < 2**(b-1); R = 1 if far else max(1, a-(0 if b == 1 else 2**(b-1))); return a+b, R, 4*wd(2*(a+2)), (1 if far else b+R)+f
    if op == 'mul': return None, a+b, None, 2*(a*b+a+b)+f
    if y == 0: return a+b, 3, 0, 1
    if a < b: return a+b, a+4, 8*wd(2*(a+b+2)), a+4
    B, K = b+1, a-b+1; return a+b, 3+max(1, K)+min(a, b), B+8*wd(2*(a+b+2)), 2*B+2*K*(3*B+1)+2*b+3+f
def steps(op, x, y):   # my own algorithm, schedule read from the evaluator's source: (result, grouped steps)
    X = [x >> i & 1 for i in range(wd(x))]; Y = [y >> i & 1 for i in range(wd(y))]; a, b = len(X), len(Y); n = 0
    num = lambda d: sum(v << i for i, v in enumerate(d))
    if op in ('and', 'or', 'xor'):
        g = lambda i: (lambda p, q: {'and': p & q, 'or': p | q, 'xor': p ^ q}[op])(X[i] if i < a else 0, Y[i] if i < b else 0)
        i = (min if op == 'and' else max)(a, b)-1
        while True:
            n += 1
            if g(i) or i == 0: break
            i -= 1
        r = []
        for j in range(i+1): r.append(g(j)); n += 1
        return (num(r),), n
    if op in ('shl', 'shr'):
        if op == 'shr' and b > wd(a): return (0,), 1
        s = 0
        for d in reversed(Y): s = 2*s+d; n += 1
        if op == 'shl':
            if a == 1:
                n += 1
                if X[0] == 0: return (0,), n+1
            r = [0]*s + X
        else: r = X[s:] or [0]
        return (num(r),), n+len(r)
    if op == 'mul':
        def sweep(cols):
            c, r, n = 0, [], 0
            for k in range(cols):
                for i in range(max(0, k-b+1), min(k, a-1)+1): c += X[i]*Y[k-i]; n += 1
                r.append(c & 1); c >>= 1; n += 1
            return r, n
        r, n = sweep(a+b); w = max([1]+[i+1 for i, v in enumerate(r) if v]); r, m = sweep(w); return (num(r),), n+m
    if y == 0: return (0, x), 1
    if a < b: return (0, x), a+4
    K = a-b+1; buf = X[K:]+[0]*(b+1-(a-K)); n = b-1; q = [0]*K
    for k in reversed(range(K)):
        buf = [X[k]]+buf[:-1]; n += b+1
        rel = buf[b]; n += 1
        for j in reversed(range(b)):
            if rel == 0: rel = buf[j]-Y[j]
            n += 1
        if rel >= 0:
            c = 0
            for j in range(b+1): t = buf[j]-(Y[j] if j < b else 0)-c; buf[j] = t & 1; c = t < 0; n += 1
            q[k] = 1
        n += 1
    return (num(q), num(buf[:b])), 2*(n+b)+3
def run(t):
    op, x, y = t; nat = lambda v: ['natural', wd(v), format(v, 'b')[::-1]] if v >= 2**50 else v
    d = {"admissions": {"h": "x"}, "batch": "S7", "builtin_pool": [], "context": {"admission": "A", "admission_map": "M", "build": "B", "descriptors": {"canonical": "K0", "hash": "H0", "profile": "a4-pair"}, "export": "b", "program": "P", "schedule": "no-external-interruption", "scope": "serial-root"}, "declarations": [], "grant": {"C": 10**9, "W": 10**5 if op == 'shl' else 5*10**6}, "offered": ["h"],
         "pool": {"x": nat(x)} | ({} if x == y else {"y": nat(y)}), "program": {"definitions": {"d": {"parameters": ["p"], "root": "r", "sites": {"a": ["local", "d.p"], "b": ["literal", "x" if x == y else "y"], "r": ["prim", op, ["a", "b"]]}}}, "entry": "d"}, "selection": ["d", "r", 1], "start": "mine"}
    b = json.dumps(d, sort_keys=True, separators=(',', ':')).encode()
    p = subprocess.run([image, 'S7/mine', 'ordinary', 'program-stdin', str(len(b))], input=b, capture_output=True, timeout=60)
    if p.returncode: return t, p.returncode, p.stderr.decode()[:200], None
    L = [json.loads(l) for l in p.stdout.splitlines()]; e = next(l for l in L if l.get('event') == op); f = {g['phase']: g for g in e['fragments']}
    s = f.get('Stage', {}); zero = op == 'divmod' and y == 0
    if 'natural_stages' in s: res = tuple(g['natural'] for g in s['natural_stages'])
    else: res = L[-1].get('projection', {}).get('result')
    res = tuple(map(int, re.findall(r'\d+', str(res))))
    return t, f['Quote'], e, res
sys.set_int_max_str_digits(0); bad = Counter(); ok = Counter(); shown = Counter(); over = Counter()
def check(name, good, *say):
    (ok if good else bad)[name] += 1
    if not good and shown[name] < 2: shown[name] += 1; print('  differs', name, *say)
for l in open(rows):                                        # the Lean functions
    op, x, y, r, size, n, *p = l.rstrip('\n').split('\t'); x, y, size, n = int(x), int(y), int(size), int(n)
    v = value(op, x, y); q = price(op, x, y); m = steps(op, x, y)
    if fault == 'count': n += op == 'or' and x == 3
    check(f'Lean {op}: result', tuple(map(int, r.split(','))) == v, x, y, r)
    check(f'Lean {op}: price row', [('-' if c is None else str(c)) for c in q] == p, x, y, p, q)
    if op != 'divmod' or y: check(f'Lean {op}: size within R', size <= q[1], x, y)
    exact = op in ('and', 'or', 'xor', 'mul') or op == 'divmod' and (y == 0 or wd(x) < wd(y))
    check(f'Lean {op}: count {"=" if exact else "<="} gamma', n == q[3] if exact else n <= q[3], x, y, n, q)
    check(f'mine {op}: result', m[0] == value(op, x, y), x, y); check(f'mine {op}: steps <= gamma', m[1] <= q[3], x, y, m[1], q)
    over[op, 'same steps as Lean' if m[1] == n else f'steps differ (Lean more)' if m[1] < n else 'MORE than Lean'] += 1
todo = []
for l in open(grid):
    _, x, y = l.split('\t'); todo += [(op, int(x), int(y)) for op in OPS]
with ThreadPoolExecutor(2) as pool:
    for (op, x, y), q, e, res in pool.map(run, todo):
        if e is None or isinstance(e, str): bad['run'] += 1; print('  no run', op, wd(x), wd(y), q, e); continue
        a, b = wd(x), wd(y); kind = op if op != 'divmod' else 'div zero' if y == 0 else 'div short' if a < b else 'div long'
        g = q['e4_price']
        if 'gamma' not in g: ok[f'eval {kind}: certified stop, no price'] += 1; continue
        p = list(price(op, x, y))
        if fault == 'bool' and op in ('and', 'or', 'xor'): p[3] = 2*(max(a, b)+1)
        if fault == 'short' and kind == 'div short': p[3] *= 2
        for name, mine in zip(('alpha', 'R', 'T', 'gamma'), p):
            if mine is not None: check(f'eval {kind}: {name}', mine == g[name], f'a={a} b={b} Lean {mine} evaluator {g[name]}')
        if kind == 'mul': p[0], p[2] = a+b, 8*wd(2*(a+b+2)); check('eval mul: alpha and T as in the row I propose', (p[0], p[2]) == (g['alpha'], g['T']), a, b)
        if None not in p: check(f'eval {kind}: alpha+R+T+gamma = work asked', sum(p) == q['requested'][0], a, b, sum(p), q['requested'])
        if e.get('terminal', {}).get('commit'):
            v = value(op, x, y); check(f'eval {kind}: result', res == v, x, y, str(res)[:80])
            c = sum(map(wd, v))+3 if kind[:3] == 'div' else wd(v[0])
            if y or kind[:3] != 'div': check(f'eval {kind}: debit = (work, size)', e['event_debit'] == [q['requested'][0], c], a, b, e['event_debit'], c)
        else: ok[f'eval {kind}: priced but not paid'] += 1
for t in sorted(set(ok) | set(bad)): print(f'{ok[t]:5} equal {bad[t]:5} differ  {t}')
for t in sorted(over): print(f'{over[t]:5}  {t[0]}: {t[1]}')
