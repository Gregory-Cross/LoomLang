"""Start documents of growing questions, and the time of each run. large.py TREE CHECKER.json NEW_FOLDER EVALUATOR"""
import json, subprocess, sys, time
from pathlib import Path
from types import SimpleNamespace
sys.path.insert(0, str(Path(sys.argv[1]) / 'examples')); import run, ask
t = json.loads(Path(sys.argv[2]).read_text()); out = Path(sys.argv[3]); out.mkdir()
def mul(a, b):
    c = [0] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        for j, y in enumerate(b): c[i + j] += x * y
    return c
Q = {'mod3-deg5': ([-1, -1, 0, 0, 0, 1], ask.M((3, [2, 2, 0, 0, 0, 1]))), 'mod2-deg6': ([1, 1, 0, 0, 0, 0, 1], ask.M((2, [1, 1, 0, 0, 0, 0, 1]))),
     'mod5-deg4': ([2, 0, 0, 0, 1], ask.M((5, [2, 0, 0, 0, 1]))), 'mod7-deg3': ([2, 0, 0, 1], ask.M((7, [2, 0, 0, 1]))), 'mod5-deg5': ([-1, -1, 0, 0, 0, 1], ask.M((5, [4, 4, 0, 0, 0, 1]))),
     'mod3-deg6': ([2, 1, 0, 0, 0, 0, 1], ask.M((3, [2, 1, 0, 0, 0, 0, 1]))), 'mod7-deg6': ([2, 2, 1, 0, 0, 0, 1], ask.M((7, [2, 2, 1, 0, 0, 0, 1])))}
for n in (20, 50, 100, 200): Q[f'eis-deg{n}'] = ([2] + [0] * (n - 1) + [1], ask.E(2, 0))
for n in (10, 20): Q[f'eis-shift-deg{n}'] = ([2] + [0] * (n - 1) + [1], ask.E(2, 0)) if 0 else ([1] * 11 if n == 10 else [1] * 21, ask.E(7, 1))
for n in (10, 20, 40):
    g, h = [(3 * i * i + 1) % 19 - 9 for i in range(n)] + [1], [(5 * i * i + 2) % 23 - 11 for i in range(n)] + [1]
    Q[f'product-{n}-{n}'] = (mul(g, h), ask.P(g, h))
for name, (f, c) in Q.items():
    run.adapt = lambda kind, data: ((ask.poly(f), c), None)
    doc, b, _ = run.make_start(t, 'raw', {'data': 0, 'grant': {'W': 10**9, 'C': 10**9}}, 'a4-pair')
    (out / (name + '.json')).write_bytes(b); began = time.time(); size = 0; last = b''
    p = subprocess.Popen(['timeout', '60', sys.argv[4], doc['batch'] + '/' + doc['start'], 'ordinary', 'program-stdin', str(len(b))], stdin=subprocess.PIPE, stdout=subprocess.PIPE)
    p.stdin.write(b); p.stdin.close(); paid = None; tail = b''
    while z := p.stdout.read(1 << 20): size += len(z); tail = (tail + z)[-60000:]
    rc = p.wait(); lines = tail.splitlines(); res = json.loads(lines[-1]) if rc == 0 else {}
    for l in lines:
        if b'"committed_pair"' in l:
            try: paid = json.loads(l)['committed_pair']
            except ValueError: pass
    print(name, '|', res.get('projection', {}).get('result', f'stopped after 60 s' if rc == 124 else rc), paid if rc == 0 else '', f'{time.time() - began:.1f} s, record {size / 1e6:.0f} MB', flush=True)
