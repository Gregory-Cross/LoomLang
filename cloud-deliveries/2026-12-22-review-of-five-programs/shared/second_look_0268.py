"""Second reader's own check of 0268. usage: second_look_0268.py REF DELIVERY SELFCHECK
1 decodes both tables. 2 takes the edge values from the evaluator's own record and asks: does every four-set have a recorded 0 (each colour)?
3 the self-checking start: unchanged, and with my own planted faults."""
import sys, json, subprocess, itertools, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import refrun
ref, dl, sc = sys.argv[1:4]
sq = {x*x % 17 for x in range(1, 17)}
def val(p, r): return p[r] if isinstance(p[r], int) else [val(p, x) for x in p[r][1]]
T = {}; prog = []
for c in 'red', 'blue':
    raw = open(f'{dl}/{c}-start.json', 'rb').read(); d = json.loads(raw); p = d['pool']; root = d['admissions'][d['offered'][0]]
    T[c] = t = val(p, root); prog.append(d['program'])
    assert len(t) == 17 and all(len(r) == 17 for r in t)
    assert t == [[int(i != j and (((j-i) % 17) in sq) == (c == 'red')) for j in range(17)] for i in range(17)]
    rows = {n: i for i, n in enumerate(p[root][1])}
    out = subprocess.run([ref, d['batch']+'/'+d['start'], 'linked-exact', 'program-stdin', str(len(raw))], input=raw, capture_output=True).stdout.splitlines()
    seen = {}; looks = 0
    for l in out:
        e = json.loads(l)
        if e['kind'] != 'private-event' or e['event'] != 'get': continue
        s = json.dumps(e['fragments']); heads = [h['reference'] for f in e['fragments'] for h in f.get('operand_headers', [])]
        sub = heads[0]; key = sub if isinstance(sub, str) else None
        if key not in rows: continue
        idx = [a['value'] for f in e['fragments'] for a in f.get('accesses', []) if a.get('access') == 'index-value'][0]
        pub = [f['publication']['reference'] for f in e['fragments'] if f['phase'] == 'Commit'][0]
        v = 0 if pub == ['canonical', 'natural-zero'] else p[pub]
        seen.setdefault((rows[key], idx), set()).add(v); looks += 1
    assert all(len(v) == 1 for v in seen.values()); zero = {k for k, v in seen.items() if v == {0}}
    cover = lambda z: sum(any(e in z for e in itertools.combinations(q, 2)) for q in itertools.combinations(range(17), 4))
    print(c, 'looks', looks, 'different pairs read', len(seen), 'four-sets with a recorded 0:', cover(zero), 'of 2380; after hiding one recorded 0:', cover(zero - {min(zero)}))
print('same program', prog[0] == prog[1], '; complementary', all(T['red'][i][j]+T['blue'][i][j] == (i != j) for i in range(17) for j in range(17)))
def build(t):
    d = json.load(open(sc)); p = d['pool']; h = d['offered'][0]; old = d['admissions'][h]
    nat = {v: k for k, v in p.items() if isinstance(v, int)}
    for v in {x for r in t for x in r}:
        if v not in nat: nat[v] = p.setdefault(f'zn{v}', v) and f'zn{v}' or f'zn{v}'
    con = {json.dumps(v): k for k, v in p.items()}
    def add(v):
        k = json.dumps(v)
        if k not in con: con[k] = f'zz{len(con)}'; p[con[k]] = v
        return con[k]
    d['admissions'][h] = add(['tuple', [add(['tuple', [nat[x] for x in r]]) for r in t]]); return d
R = T['red']; L = json.loads
def ch(*cells):
    t = L(json.dumps(R)); [t[i].__setitem__(j, v) for i, j, v in cells]; return t
def k4(q, bg, c): 
    t = [[(R[i][j] if bg else int(i != j)*(1-c)) for j in range(17)] for i in range(17)]
    for i, j in itertools.permutations(q, 2): t[i][j] = c
    return t
cases = {'red table': R, 'blue table': T['blue'], 'one entry flipped': ch((3, 9, 1-R[3][9])), 'a pair flipped': ch((0, 1, 0), (1, 0, 0)), 'diagonal one': ch((5, 5, 1)), 'entry 2': ch((0, 1, 2), (1, 0, 2)),
  'K4 red planted': k4((2, 5, 11, 16), 1, 1), 'K4 blue planted': k4((0, 1, 2, 3), 1, 0), 'all zero': [[0]*17]*17, '16 rows': [r[:16] for r in R[:16]], 'long row': [R[0]+[0]]+R[1:]}
for n, t in cases.items():
    r = refrun.run(ref, build(t)); print('selfcheck', n, '->', r.get('result'), r.get('ending'), r['W'], r['C'], r.get('error', ''))
