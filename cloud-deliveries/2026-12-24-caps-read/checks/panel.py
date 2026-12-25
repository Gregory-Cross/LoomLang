"""60 inputs right, wrong, tiny and large, and the 20 closest of a search, each run by the evaluator with exactly the cap as its allowance.

    python -B panel.py TREE EVALUATOR pell|refutation|squares [--fault]       --fault: with the price less 1 in place of the cap; then every run must stop

TREE holds the shelf (examples/). Each input runs with the proved cap, and with the delivered one if run.py allows that much. No input is left out silently."""
import hashlib, json, math, random, sys, time
from collections import defaultdict
from pathlib import Path
HERE = Path(__file__).resolve().parent; tree, ev, kind = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3]; fault = '--fault' in sys.argv
sys.path[:0] = [str(HERE), str(tree/'examples')]
import delivered, mine, price, proved, run
name = {'pell': '10-pell-least-solution/edition-4', 'refutation': '23-refutation', 'squares': '25-never-negative'}[kind]
table = json.loads((tree/'examples'/name/'program.json').read_text()); meter = price.Meter(table); R = random.Random(24)
own = {'pell': lambda v, d: mine.pell(v[0], v[1], v[2], v[4], v[5]), 'refutation': lambda v, d: mine.refutation(d['question']['clauses'], d['evidence']['steps']), 'squares': lambda v, d: mine.squares(*v)}[kind]

def pell(d):
    a0 = math.isqrt(d); m, q, a = 0, 1, a0; per = []; p2, p1, q2, q1 = 1, a0, 0, 1
    while a != 2*a0:
        m = a*q-m; q = (d-m*m)//q; a = (a0+m)//q; per.append([m, q, a])
        if a != 2*a0: p2, p1, q2, q1 = p1, a*p1+p2, q1, a*q1+q2
    x, y = (p1, q1) if len(per) % 2 == 0 else (2*p1*p1+1, 2*p1*q1)
    return {'question': {'d': d, 'claim': 'plus', 'x': x, 'y': y}, 'evidence': {'a0': a0, 'period': per}}
def free(lo, hi):
    while True:
        d = R.randrange(lo, hi)
        if math.isqrt(d)**2 != d: return d
def spoilt(d):
    x = pell(d); n = R.randrange(5); p = x['evidence']['period']
    if n == 0: r = R.choice(p); r[R.randrange(3)] = R.choice([0, 1, 7, 2**R.randrange(300)])
    elif n == 1: x['question'][R.choice('xy')] += 1
    elif n == 2: x['evidence']['a0'] = R.choice([0, 1, 2**R.randrange(200)])
    elif n == 3: p.insert(R.randrange(len(p)+1), [R.randrange(9) for _ in range(3)])
    else: p.clear() if R.random() < .5 else p.pop()
    return x
def chain(v, dear):          # one step that goes through v + 1 conditions; dear: each of them as long as it can be
    F = [[-j for j in range(1, i)]*dear+([-(i-1)] if i > 1 and not dear else [])+[i] for i in range(1, v+1)]+[[-j for j in range(1, v+1)] if dear else [-v]]
    return {'question': {'clauses': F}, 'evidence': {'steps': [[[], list(range(v+1))]]}}
def refute():
    v = R.choice([1, 2, 3, 8, 60, 400, 4000]); m = R.randrange(0, 12); cl = lambda k: [R.choice([1, -1])*R.randrange(1, v+1) for _ in range(k)]
    return {'question': {'clauses': [cl(R.randrange(0, 5)) for _ in range(m)]}, 'evidence': {'steps': [[cl(R.choice([0, 1, 2])), [R.randrange(0, m+i+9) if R.random() < .1 or m+i == 0 else R.randrange(m+i) for _ in range(R.randrange(0, 9))]] for i in range(R.randrange(0, 14))]}}
def squares(n, deg, big, right, k, terms):
    e = lambda g: [R.randrange(g+1) for _ in range(n)]; a = defaultdict(int)
    sq = [[R.choice([1, 1, 2, 0, big]), [[R.randrange(-big, big+1), e(deg)] for _ in range(R.randrange(1, terms+1))]] for _ in range(k)]
    for w, p in sq:
        for c, x in p:
            for d, y in p: a[tuple(map(sum, zip(x, y)))] += w*c*d
    P = [[c, list(x)] for x, c in a.items()]
    if not right:
        if sq and R.random() < .5: R.choice(sq)[0] = -R.randrange(1, big+1)
        else: P.append([R.choice([-1, 1])*big, e(2*deg)])
    return {'question': {'polynomial': P}, 'evidence': {'squares': sq}}

shelf = [json.loads(f.read_text())['data'] for f in sorted((tree/'examples'/name.split('/')[0]).glob('*.json')) if f.name not in ('program.json', 'answers.json')]
if kind == 'pell':
    sixty = shelf+[pell(d) for d in (3, 5, 13, 61, 991, 9949, 10**12+1, 10**40+1, 2**2000+1, 2**4000+1)]+[pell(free(2, 10**R.randrange(1, 6))) for _ in range(20)]+[spoilt(free(2, 10**R.randrange(1, 5))) for _ in range(27)]
    some = lambda: pell(free(2, 10**R.randrange(1, 6))) if R.random() < .7 else spoilt(free(2, 2000))
elif kind == 'refutation':
    sixty = shelf+[{'question': {'clauses': []}, 'evidence': {'steps': []}}, {'question': {'clauses': [[]]}, 'evidence': {'steps': [[[], [0]]]}}]+[chain(v, d) for v in (1, 2, 5, 20, 90, 150) for d in (0, 1)]+[refute() for _ in range(43)]
    some = lambda: chain(R.randrange(1, 60), R.random() < .7) if R.random() < .3 else refute()
else:
    sixty = shelf+[{'question': {'polynomial': []}, 'evidence': {'squares': []}}]+[squares(1, g, 9, True, 1, 4) for g in (3, 20, 100)]+[squares(n, 1, 2, True, 3, 4) for n in (4, 5, 6)]+[squares(2, 2, 2**200, True, 2, 4)]+\
        [squares(R.randrange(1, 4), R.randrange(1, 3), R.choice([1, 3, 1000]), i < 27, R.randrange(1, 5), 4) for i in range(49)]
    some = lambda: squares(R.randrange(0, 4), R.randrange(0, 4), R.choice([1, 3, 50, 2**60]), R.random() < .7, R.randrange(0, 5), R.randrange(1, 7))
run.MAX_STDOUT = 2**29                                # run.py itself keeps at most 64 MiB of a record; two of the runs write more
assert len(sixty) == 60
def look(d):
    v = run.adapt(kind, d)[0]; a, w, c = meter.run(price.value(v)); return v, a, (w, c), getattr(proved, kind)(v)
def far(p, c): return max(1e-9, min(c[0]/p[0], c[1]/p[1]))
began, seen, N = time.time(), {}, 0
while time.time()-began < 15 and N < 4000:            # the search for prices close to the cap
    d = some(); N += 1; _, a, p, c = look(d); seen.setdefault(json.dumps(d), (c[0]/p[0], c[1]/p[1]))
byw = sorted(seen, key=lambda k: seen[k][0])[:10]; near = byw+sorted((k for k in seen if k not in byw), key=lambda k: seen[k][1])[:10]
print(f'{kind}: search of {N} inputs, the closest of them {min(x[0] for x in seen.values()):.3f} times the work, {min(x[1] for x in seen.values()):.3f} times the construction')
image = hashlib.sha256(ev.read_bytes()).hexdigest(); bad = 0; rows = []
for i, d in enumerate(sixty+[json.loads(k) for k in near]):
    v, a, p, c = look(d); old = getattr(delivered, kind)(v); hand = own(v, d)
    for which, g in (('proved', c), ('delivered', old)):
        if fault: g = (p[0]-1, c[1]) if which == 'proved' else (c[0], p[1]-1)
        if max(g) > run.MAX_GRANT: rows.append((i, which, p, g, 'above what run.py allows')); continue
        doc, raw, _ = run.make_start(table, kind, {'data': d, 'grant': {'W': g[0], 'C': g[1]}}, 'a4-pair')
        out, err, code, caps, _ = run.acquire(ev, image, Path(sys.argv[2]).parent/('panel-'+kind), doc, raw)
        if caps or code or err: rows.append((i, which, p, g, f'not finished: {caps or code}')); bad += not ('stdout-cap' in caps or 'timeout' in caps); continue
        end, paid, _ = run.observe(out, doc)
        good = (tuple(paid) == p and 'result' in end and p[0] <= g[0] and p[1] <= g[1]) if not fault else 'stop' in end
        bad += not good; rows.append((i, which, p, g, 'right' if good else f'WRONG {end} {paid}'))
def middle(x): x = sorted(x); return x[len(x)//2]
for lo, hi, title in ((0, 60, 'sixty'), (60, 80, 'closest')):
    for which in ('proved', 'delivered'):
        z = [r for r in rows if lo <= r[0] < hi and r[1] == which]; w = [r[3][0]/r[2][0] for r in z]; k = [r[3][1]/r[2][1] for r in z]
        print(f"  {title:8} {which:9} right {sum(r[4] == 'right' for r in z)} of {len(z)}, not run {sum(r[4].startswith('above') for r in z)}, not finished {sum(r[4].startswith('not') for r in z)}; times the work: least {min(w):.2f}, middle {middle(w):.2f}, most {max(w):.4g}; construction {min(k):.2f}, {middle(k):.2f}, {max(k):.4g}")
hands = [min(x/y for x, y in zip(own(run.adapt(kind, d)[0], d), look(d)[2])) for d in sixty]; print(f'  my cap by hand, on the sixty: least {min(hands):.2f} times')
for r in rows:
    if r[4] != 'right': print('  ', *r)
print(f'{kind}: {bad} wrong'); sys.exit(bad > 0)
