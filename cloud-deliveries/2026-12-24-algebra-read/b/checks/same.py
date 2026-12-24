"""The program of edition 3 and that of edition 4 on the same inputs, drawn, right and damaged: the same ending? And is the answer right?
A program with `f_nodiv` takes more: any prime, any degree. So there a 0 of the old one may be a yes of the new.
same.py TREE EVALUATOR OLD.json NEW.json SEED COUNT SECONDS   (it stops after so many seconds and says how far it came)"""
import json, random, sys, collections, time
from pathlib import Path
import ask
from ask import poly, E, M, P
tree, ev, old, new, seed, count, seconds = sys.argv[1:8]; end = time.time() + int(seconds); rnd = random.Random(int(seed))
run, go = ask.setup(tree, ev); old, new = (json.loads(Path(p).read_text()) for p in (old, new)); run.TIME = 20; run.MAX_STDOUT = 300 << 20
def mul(a, b, p=0):
    c = [0] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        for j, y in enumerate(b): c[i + j] = (c[i + j] + x * y) % p if p else c[i + j] + x * y
    return c
def split(f, p):                                 # the parts of f modulo p, by trying all divisors
    n = len(f) - 1
    for d in range(1, n // 2 + 1):
        for k in range(p ** d):
            g = [k // p ** i % p for i in range(d)] + [1]; r = f[:]
            for i in range(n - d, -1, -1):
                t = r[i + d]
                for j in range(d + 1): r[i + j] = (r[i + j] - t * g[j]) % p
            if not any(r):
                q, r = [0] * (n - d + 1), f[:]
                for i in range(n - d, -1, -1):
                    q[i] = r[i + d]
                    for j in range(d + 1): r[i + j] = (r[i + j] - q[i] * g[j]) % p
                return split(g, p) + split(q, p)
    return [f]
def hurt(v):                                     # one place of a value exchanged
    if type(v) is int: return rnd.choice([v + 1, max(0, v - 1), 0, (), ('case', 'zrow', 1, v), v * 2 + 7])
    if v == (): return rnd.choice([0, (0,), (0, ()), ('case', 'truth', 1, ())])
    if len(v) == 4 and v[0] == 'case':
        if rnd.random() < .3: return ('case', v[1], 1 - v[2] if v[2] < 2 else 0, v[3]) if rnd.random() < .7 else v[3]
        return (*v[:3], hurt(v[3]))
    r = rnd.random(); i = rnd.randrange(len(v))
    if r < .06: return v[:i] + v[i + 1:]
    if r < .12: return (*v, 0)
    return v[:i] + (hurt(v[i]),) + v[i + 1:]
wide = 'f_nodiv' in new['program']['definitions']; tally = collections.Counter(); bad = 0
for k in range(int(count)):
    if time.time() > end: break
    n = rnd.choice([1, 2, 2, 2, 3, 3]); f = [rnd.randint(-9, 9) for _ in range(n)] + [1]; kind = rnd.choice(['P', 'E', 'M', 'M'])
    if kind == 'P':
        g, h = ([rnd.randint(-9, 9) for _ in range(1)] + [1] for _ in 'gh'); f = mul(g, h); c = P(g, h)
    elif kind == 'E':
        p, s = rnd.choice([(2, 0), (3, 0), (5, 0), (2, 1), (7, 0), (3, 1), (4, 0), (11, 0)]); f = [p * rnd.randint(-5, 5) for _ in range(n)] + [1]; c = E(p, s)
    else:
        c = M(*[(p, *split([a % p for a in f], p)) for p in rnd.choice([(2,), (3,), (2, 3), (5,), (11,)] if n < 3 else [(2,), (3,), (2, 3)] if n < 4 else [(2,)])])
    v = (poly(f), c); damaged = rnd.random() < .55
    if damaged: v = hurt(v)
    a, b = go(old, v, 'a3b-pair'), go(new, v, 'a4-pair')
    if a[0][0] == 'NO RUN' or b[0][0] == 'NO RUN': tally['no run on one side', str(a[0])[:40], str(b[0])[:40]] += 1; continue
    tally['damaged' if damaged else 'as drawn', *map(str, b[0])] += 1
    if wide and a[0] == ('result', 0) and b[0][1] in ('answer.1(⟨⟩)', 'answer.2(⟨⟩)'): tally['more taken', str(v[1])[:60]] += 1; continue
    if a[0] != b[0]: bad += 1; print('DIFFERENT', v, a, b, flush=True)
for k, v in sorted(tally.items()): print(v, *k)
print(sum(tally.values()), 'inputs,', bad, 'different'); sys.exit(bad > 0)
