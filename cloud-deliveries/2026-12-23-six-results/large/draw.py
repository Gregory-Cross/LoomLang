"""draw.py IMAGE STARTS DIR0423 DIR0426 OUT: 16 of the 104 whole runs of 0426 and 8 of the completed runs of 0423, drawn with seed 20261223 (records above 1.3 GB are run apart)."""
import sys, json, random, pathlib
sys.dont_write_bytecode = True; image, sd, A, B, out = sys.argv[1:6]; sys.path.append(A)
import checkers as ch, runs
J = lambda p: [json.loads(l) for l in open(p)]; rnd = random.Random(20261223); P = pathlib.Path
R = {r['key']: r for r in J(P(B)/'RUNS.jsonl')}; bad = 0; f = open(out, 'w', buffering=1)
runs.image, runs.sd = image, sd
def show(k, r, t, digest):
    global bad
    same = dict(document=r['doc'] == t['doc_sha256'], answer=r['answer'] == t['result'], price=r['WC'] == [t['W'], t['C']], events=r['events'] == t['E'], record=r['record'] == t['record_sha256'], bytes=r['bytes'] == t['record_bytes'])
    ok = all(v for a, v in same.items() if digest or a not in ('record', 'bytes')); bad += not ok
    s = f"{'ok ' if ok else 'BAD'} {k}: answer {r['answer']} W,C {r['WC']} E {r['events']} bytes {r['bytes']} record {r['record'][:16]} "+('digest equal' if same['record'] else f"digest differs (theirs {t['record_bytes']} bytes)"); f.write(s+'\n'); print(s, flush=True)
for k in rnd.sample(sorted(k for k in R if R[k]['record_bytes'] < 13e8 and k != '0423-petersen-full'), 16): show(k, runs.go(k), R[k], True)
M = {(r['name'], r['key']): r for r in J(P(A)/'MODEL.jsonl')}; N = [r for r in J(P(A)/'NATIVE.jsonl')+J(P(A)/'SUPPLEMENT.jsonl') if r['status'] == 'RETURN']; C = ch.certificates()
for t in rnd.sample(N, 8):
    n, k = t['name'], t['key']; v = C[n]; j = ch.duties(n)
    if k.startswith('prefix'): j = j[:int(k[6:])]
    elif k == 'pair01': j = [(1, 0, 1)]
    elif k == 'area': j = [(2, 0, 0)]
    elif k.startswith('partition'): a, b = map(int, k.split('-')[1:]); j = j[a:b]
    elif k.startswith('pair-rich'): m = int(k.split('-')[2]); j = j[ch.N[n]:ch.N[n]+m]
    elif k.startswith('bad-duty'):
        v = ch.wrongs(n, v)[int(k[8:])]; q = [next(x for x in j if __import__('price').run(ch.document(n, v, [x], 'y'))[0] != 1)]; j = q
    d = ch.document(n, v, j, k, grant=dict(W=t['W'], C=t['C'])); key = f'x-{n}-{k}'; P(sd, key+'.json').write_bytes(ch.enc(d)); show('0423/'+n+'/'+k, runs.go(key), t, False)
print('BAD', bad); f.write(f'BAD {bad}\n')
