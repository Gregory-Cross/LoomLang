"""report_numbers.py DELIVERY REF: the report's numbers recomputed from the delivered tables; the 121 selected starts run again."""
import sys, json, glob, os, collections, hashlib, subprocess
from fractions import Fraction as Q
import own, native
DEL, REF = sys.argv[1:3]; rows = []
for f in sorted(glob.glob(DEL+'/RUN-TABLE-*.tsv')):
    L = open(f).read().splitlines(); h = L[0].split('\t'); rows += [dict(zip(h, l.split('\t'))) for l in L[1:]]
J = lambda s: None if s in ('None', '') else json.loads(s)
print('rows', len(rows), 'distinct', len({r['id'] for r in rows}), 'random seeds', sorted({int(r['seed']) for r in rows if r['bank'] == 'random'})[::2999])
print(collections.Counter(r['native_status'] for r in rows))
c = collections.Counter(); mx = collections.defaultdict(lambda: (Q(0), '')); odd = []
for r in rows:
    p, lo, hi, w = J(r['native_paid_WCN']), J(r['prefix_lower']), J(r['prefix_upper']), J(r['native_width']); rw = J(r['return_width_interval'])
    c['inside'] += all(a <= b <= d for a, b, d in zip(lo, p, hi)); b = r['bank']
    c[b+' triple exact'] += lo == hi == p; c[b+' upper exact'] += hi == p; c['funded'] += r['funded'] == 'True'
    c['model = native'] += J(r['model_paid_WCN']) == p and r['model_width'] == r['native_width']
    for i, k in enumerate('WCN'):
        c[k+' interval'] += lo[i] == hi[i] == p[i]; c[k+' upper'] += hi[i] == p[i]; c[k+' actual 0, U>0'] += p[i] == 0 < hi[i]
        if p[i]: mx[k] = max(mx[k], (Q(hi[i], p[i]), r['id']))
    if w is not None: c['width interval'] += rw == [w, w]; c['width upper'] += rw[1] == w; c['returns'] += 1
    c['certificate valid'] += r['certificate_valid'] == 'True'; c['hand prediction ok'] += r['hand_model_prediction_ok'] == 'True'; ideal = J(r['ideal_interval'])
    if r['bank'] == 'hand' and (ideal[0] != ideal[1] or rw and rw[0] != rw[1]): odd.append(r['id'])
    c['rank max'] = max(c['rank max'], J(r['proof_rank']) or 0); c['rows max'] = max(c['rows max'], int(r['proof_rows']))
    c['random starts whose ideal or width interval is wider than a point'] += r['bank'] == 'random' and (ideal[0] != ideal[1] or bool(rw) and rw[0] != rw[1])
print(dict(c)); print({k: (str(v[0]), v[1]) for k, v in mx.items()}); print('hand starts with any interval wider than a point:', odd)
S = json.load(open(DEL+'/FAULT-SUMMARY.json')); print('faults', len(S), 'refused by checker', sum(f['checker_refused'] > 0 for f in S), 'separated by native', sum(f['native_price_violations'] > 0 for f in S), 'trials', sum(f['checked'] for f in S))
print('refused == bound changed, every fault:', all(f['checker_refused'] == f['changed_bounds'] for f in S), '| largest and least refusals', max((f['checker_refused'], f['fault'][0]) for f in S), min((f['checker_refused'], f['fault'][0]) for f in S)); print('not separated:', [(f['fault'][0], f['checker_refused']) for f in S if not f['native_price_violations']])
L = [l.split('\t') for l in open(DEL+'/FAULT-MATRIX-01.tsv').read().splitlines()][1:]
print('matrix agrees with the summary:', all(m[2].count('V') == f['native_price_violations'] and sum(m[1].count(x) for x in 'VR') == f['checker_refused'] for m, f in zip(L, S)), len(L))
T = {r['id']: r for r in rows}; k = collections.Counter()
for f in sorted(glob.glob(DEL+'/selected-docs/*.json')):
    i = os.path.basename(f)[:-5]; b = open(f, 'rb').read(); d = json.loads(b); r = T[i]; n = native.native(REF, d); k['starts'] += 1
    k['price and width as in the table'] += [*n[1]] == J(r['native_paid_WCN']) and (n[2] if n[0] == 'return' else None) == J(r['native_width'])
    k['stdout hash as in the table'] += hashlib.sha256(subprocess.run([REF, d['batch']+'/'+d['start'], 'ordinary', 'program-stdin', str(len(b))], input=b, capture_output=True).stdout).hexdigest() == r['native_stdout_sha256']
    k['own model agrees'] += own.run(d)[1] == n[1]
print(dict(k)); print('lines of code that are not blank or comment:', {f: sum(1 for l in open(DEL+'/'+f) if l.strip() and l.strip()[0] != '#') for f in ('bounds.py', 'calculator.py', 'checker.py', 'certify.py')})
