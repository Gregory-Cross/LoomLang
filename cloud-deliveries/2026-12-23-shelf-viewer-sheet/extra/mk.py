"""mk.py EVALUATOR REPO OUTDIR: run every E3 start under both observers; keep start bytes, stdout, exit code."""
import json, subprocess, sys
from pathlib import Path
ev, repo, out = sys.argv[1], Path(sys.argv[2]), Path(sys.argv[3]); out.mkdir(exist_ok=True)
C = lambda d: json.dumps(d, ensure_ascii=False, separators=(',', ':')).encode()
S = [('a%02d' % i, C(d)) for i, d in enumerate(json.loads((repo/'reference/ocaml/a3b-program-starts.json').read_bytes()))]
base = json.loads(S[0][1])
for f in sorted((repo/'compiler/m2/editions/E3').glob('*/*.json')):
    b = f.read_bytes()
    if b'"batch"' in b and b'"selection"' in b: S.append((f.parent.name + '-' + f.stem, b))
def shared(k, W=10**6):
    s = {'n0': ['literal', 'e']}
    # let-chain: x_{i+1} = tuple(x_i, x_i)
    for i in range(k):
        s[f'l{i}'] = ['let', 'n0' if i == 0 else f't{i}', f'l{i+1}' if i < k-1 else 'z']
        if i: s[f't{i}'] = ['tuple', [f'a{i}', f'b{i}']]; s[f'a{i}'] = s[f'b{i}'] = ['local', f'd.l{i-1}']
    s['z'] = ['tuple', ['za', 'zb']]; s['za'] = s['zb'] = ['local', f'd.l{k-1}']
    d = json.loads(json.dumps(base)); d['grant'] = {'W': W, 'C': W}; d['start'] = f'sh{k}'
    d['program'] = {'entry': 'd', 'definitions': {'d': {'parameters': ['p'], 'root': 'l0', 'sites': s}}}; d['selection'] = ['d', 'z', 1]
    return d
for k in (1, 2, 4, 8, 12, 15): S.append((f'sh{k}', C(shared(k))))
for W in range(12): S.append((f'cut{W}', C(shared(3, W))))
d = shared(2); d['start'] = 'é\u4e00λ-long-name'; S.append(('uni', b' \n' + json.dumps(d, ensure_ascii=False, indent=1).encode() + b'\n\t'))
d = shared(2); d['nonsense'] = 1; S.append(('toolerr', C(d)))
d = shared(2); del d['grant']['C']; S.append(('noC', C(d)))
rc = {}
for n, b in S:
    try: d = json.loads(b); key = d['batch'] + '/' + d['start']
    except Exception: continue
    for o in ('ordinary', 'linked-exact'):
        try: p = subprocess.run([ev, key, o, 'program-stdin', str(len(b))], input=b, capture_output=True, timeout=20)
        except subprocess.TimeoutExpired: print('TIMEOUT', n, o); continue
        t = f'{n}.{o[0]}'; (out/(t+'.start')).write_bytes(b); (out/(t+'.rec')).write_bytes(p.stdout); rc[t] = p.returncode
(out/'rc.json').write_text(json.dumps(rc))
from collections import Counter
kinds = Counter()
for t in rc:
    L = (out/(t+'.rec')).read_bytes().splitlines()
    kinds[(rc[t], json.loads(L[-1])['kind'] if L else 'none',
           '/'.join(sorted(json.loads(L[-1]).get('terminal', {})) if L and isinstance(json.loads(L[-1]).get('terminal'), dict) else []))] += 1
print(len(S), 'starts', len(rc), 'streams'); [print(k, v) for k, v in sorted(kinds.items())]
