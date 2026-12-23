"""Tables, record and evaluator. usage: check_run.py REF RED BLUE"""
import sys, json, subprocess, itertools as I, collections
sys.path.insert(0, sys.path[0] + '/../shared'); import refrun, interp
ref, *fs = sys.argv[1:]; R, B = (json.load(open(f)) for f in fs); T = {}
S = {x for x in range(1, 17) if pow(x, 8, 17) == 1}   # Euler's criterion
for n, d in ('red', R), ('blue', B): T[n] = interp.pool(d)['graph']
want = tuple(tuple(int((v - u) % 17 in S) for v in range(17)) for u in range(17))
comp = tuple(tuple(int(u != v and not want[u][v]) for v in range(17)) for u in range(17))
print('S', sorted(S), 'red table intended', T['red'] == want, '| blue table intended', T['blue'] == comp)
print('same program', R['program'] == B['program'], '| keys that differ', [k for k in R if R[k] != B[k]])
def cliques(t, k): return [Q for Q in I.combinations(range(17), k) if all(t[a][b] for a, b in I.combinations(Q, 2))]
for n, d in ('red', R), ('blue', B):
    t = T[n]; m = interp.run(d)
    # closed count of edge looks: one per pair in the candidate list of each clique
    L = sum(len([1 for a, b in I.combinations([w for w in range(max(Q, default=-1) + 1, 17) if all(t[q][w] for q in Q)], 2)]) for k in range(5) for Q in cliques(t, k))
    print(n, 'cliques', [len(cliques(t, k)) for k in range(5)], 'looks', len(m['looks']), 'counted from cliques', L, '| mine', m['result'], m['W'], m['C'], m['paid'])
    raw = json.dumps(d, ensure_ascii=False, separators=(',', ':')).encode()
    p = subprocess.run([ref, d['batch'] + '/' + d['start'], 'ordinary', 'program-stdin', str(len(raw))], input=raw, stdout=subprocess.PIPE)
    ev = collections.Counter(); w = c = 0; seen = {}; order = []; row = None; res = None
    for l in p.stdout.splitlines():
        r = json.loads(l)
        if r['kind'] == 'public-projection': res = r['projection']
        if r['kind'] != 'private-event': continue
        ev[r['event']] += 1; w += r['event_debit'][0]; c += r['event_debit'][1]
        if r['event'] == 'get' and r['definition'] == 'edge':
            f = [x for x in r['fragments'] if x['phase'] == 'PositionCheck'][0]; i = f['accesses'][0]['value']
            if r['occurrence'] == 's2': assert f['tuple'] == 'graph'; row = i; assert f['tuple'] == 'graph'
            else:
                st = [x for x in r['fragments'] if x['phase'] == 'Stage'][0]['reference']
                val = 0 if st == ['canonical', 'natural-zero'] else d['pool'][st]; order.append((row, i, val)); seen.setdefault((row, i), val); assert seen[row, i] == val
    kinds = {k: v for k, v in ev.items()}
    print('  evaluator', res['result'], w, c, sum(ev.values()), 'by kind', dict(sorted(kinds.items())))
    print('  same kinds as mine', {k: v for k, v in kinds.items()} == dict(m['events']), '| same looks in same order', order == m['looks'])
    # the record itself as certificate: every 4-set must hold a pair that the RECORD read as 0
    def bad(z): return sum(not any(z.get(e) == 0 for e in I.combinations(Q, 2)) for Q in I.combinations(range(17), 4))
    z = dict(seen); print('  different pairs in record', len(seen), 'all u<v', all(a < b for a, b in seen), '| 4-sets without a recorded 0:', bad(z))
    e = next(k for k, v in seen.items() if v == 0 and sum(not any(x != k and z.get(x) == 0 for x in I.combinations(Q, 2)) for Q in I.combinations(range(17), 4)))
    z[e] = 1; print('  planted fault: record entry', e, 'changed 0->1, 4-sets without a recorded 0:', bad(z))
