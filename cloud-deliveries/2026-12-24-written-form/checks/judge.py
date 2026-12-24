"""judge.py EVALUATOR PROGRAM(1|2) DOCUMENT: a trial program on 40 inputs that its writer did not see; grant raised."""
import json, math, pathlib, random, subprocess, sys
exe, which, path = sys.argv[1], sys.argv[2], sys.argv[3]; r = random.Random(142); doc = json.loads(pathlib.Path(path).read_text())
def label(pool, v):
    if type(v) is int: body = v
    else: body = ['tuple', [label(pool, x) for x in v]]
    for k, b in pool.items():
        if b == body: return k
    k = f'judge_{len(pool)}'; pool[k] = body; return k
def cases():
    if which == '1':
        for a, b in [(1, 1), (1, 9), (9, 1), (7, 7), *((r.randint(1, 60), r.randint(1, 60)) for _ in range(36))]: yield (a, b), math.gcd(a, b)
    else:
        fixed = [((), 0), ((0,), 1), ((0,), 0), ((5,), 5), ((3, 3), 9), ((1, 2, 3), 3), ((1, 2, 3), 4), ((0, 1), 2)]
        for _ in range(32): t = sorted(r.sample(range(20), r.randint(1, 6))); r.random() < .3 and r.shuffle(t); fixed.append((tuple(t), r.randint(5, 24)))
        for t, m in fixed: yield (t, m), f'truth.{int(all(a < b for a, b in zip(t, t[1:])) and all(x < m for x in t))}(⟨⟩)'
bad = n = 0
for v, want in cases():
    d = json.loads(json.dumps(doc)); d['admissions'] = {d['offered'][0]: label(d['pool'], v)}; d['grant'] = {'W': 60000, 'C': 9000}
    b = json.dumps(d, ensure_ascii=False).encode(); p = subprocess.run([exe, d['batch'] + '/' + d['start'], 'ordinary', 'program-stdin', str(len(b))], input=b, capture_output=True)
    got = json.loads(p.stdout.splitlines()[-1])['projection'].get('result') if p.returncode == 0 else p.stderr.decode()[:90]; n += 1
    if got != want: bad += 1; bad < 3 and print('  ', v, 'want', want, 'got', got)
print(pathlib.Path(path).name, n - bad, 'of', n, 'right')
