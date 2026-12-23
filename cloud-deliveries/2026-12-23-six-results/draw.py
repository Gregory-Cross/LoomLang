"""draw.py X_DIR IMAGE SEED COUNT: draws starts from 0435 (seven operations) and 0444, runs them on my evaluator and compares
answer, W, C, number of events, and, where the contributor gives it (0436 CERTS, 0444 NATIVE), bytes and SHA-256 of the record."""
import sys, json, random, pathlib, concurrent.futures as cf; from stream import go
X, IM, seed, count = pathlib.Path(sys.argv[1]), sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
pr = lambda x: '⟨' + ','.join(map(pr, x)) + '⟩' if isinstance(x, list) else str(x)
J = lambda f: [json.loads(l) for l in open(X/f)]
rec = {r['name']: r for r in J('0436/CERTS.jsonl')}; rec.update({r['case']: r for f in ('0444/NATIVE.jsonl', '0444/NATIVE-100.jsonl') for r in J(f)})
pool = [(r['name'], X/f"0435/starts/{r['name']}-a4-pair.json", r) for f in ('RESULTS', 'SUPPLEMENT') for r in J(f'0435/{f}.jsonl') if r['profile'] == 'a4-pair' and not r['name'].startswith(('matrix32', 'matrix64', 'prime200'))]
pool += [(r['kind'] + str(r['digits']), X/f"0444/starts/{r['kind']}{r['digits']}.json", r) for r in J('0444/RESULTS.jsonl') if r['W'] < 10**9]
pick = random.Random(seed).sample(sorted(pool, key=lambda t: t[0]), count); print('seed', seed, 'pool', len(pool), 'drawn', count)
def one(t):
    n, f, r = t; g = go(IM, f); same = (pr(r['result']), r['W'], r['C'], r['events']) == (str(g['result']), g['W'], g['C'], g['E'])
    q = rec.get(n); dig = None
    if q and q.get('terminal', True): dig = (q.get('record_sha256') or q.get('sha256')) == g['sha256'] and q['bytes'] == g['bytes']
    return f"{n:16} {'equal' if same else 'DIFFERENT':9} W {g['W']} C {g['C']} E {g['E']} record {g['bytes']} {g['sha256'][:16]} {'equal' if dig else 'none given' if dig is None else 'DIFFERENT'} {g['seconds']}s"
with cf.ThreadPoolExecutor(2) as T: print('\n'.join(T.map(one, pick)))
