"""Recount of the numbers in both reports from the ledgers alone."""
import collections, json, hashlib, os, glob
import starts as S
C = collections.Counter; D = S.D16
panel = S.rows(D, 'panel-*.jsonl'); curves = S.rows(D, 'curves-*.jsonl'); ref = S.rows(D, 'SYSTEM-REFINEMENT.jsonl'); g = S.rows(D, 'gcd-[0-9]*.jsonl')
print('panel', C(r['kind'] for r in panel), 'curves', len(curves), C(r['cohort'] for r in curves), 'refinement', len(ref), 'gcd', len(g))
for k in ('integer', 'fraction', 'system', 'polynomial'):
    R = [r for r in panel if r['kind'] == k]; s = lambda a: '/'.join(str(sum(r[a]['price'][i] for r in R)) for i in range(3))
    w = C('less' if r['new']['price'][0] < r['old']['price'][0] else 'equal' if r['new']['price'][0] == r['old']['price'][0] else 'more' for r in R)
    print(k, len(R), 'old', s('old'), 'new', s('new'), dict(w), 'answers equal', sum(r['old']['answer'] == r['new']['answer'] == r['expected'] or str(r['old']['answer']) == str(r['new']['answer']) == str(r['expected']) for r in R),
          'prior price equal', sum(r['prior'] == r['old']['price'] for r in R if r.get('prior')), 'of', sum(bool(r.get('prior')) for r in R))
    print('   answers by kind', C(str(r['expected']).split('(')[0] if '.' in str(r['expected'])[:12] else 'number ' + str(r['expected'])[:1] if k != 'integer' else 'number' for r in R).most_common(7))
print('system panel: cohort x certificate x answer', C((r['cohort'], r['payload'][-1][2] if r['payload'][0] == 'tuple' else '-', r['expected']) for r in panel if r['kind'] == 'system'))
fam = collections.defaultdict(list)
for r in curves + ref: fam[r['kind'], r['key'].rsplit('-', 1)[0]].append((int(r['key'].rsplit('-', 1)[1]), r['old']['price'], r['new']['price']))
for k, v in fam.items():
    v = sorted({x[0]: x for x in v}.values()); print(k, len(v), 'sizes', [x[0] for x in v] if len(v) < 26 else '...', 'new W < old W at', sum(n[0] < o[0] for _, o, n in v), '| last with W<=1e7 old', max((x for x in v if x[1][0] <= 10**7), default=None), 'new', max((x for x in v if x[2][0] <= 10**7), default=None))
    if k[1].startswith('mul-0') or k[1].startswith('mul-1') or k[1].startswith('div'): print('    first', v[0])
print('zero-first family formula 6w+27+8bits(2(w+3)):', all(n == [6*w + 27 + 8 * (2 * (w + 3)).bit_length(), 3, 18] and o == [48, 4, 19] for (k, f), v in fam.items() if f == 'mul-1' for w, o, n in v))
T = {(r['width'], r['family'], r['arm']): r['price'] for r in g}
for f in ('equal', 'fib', 'near', 'one', 'powtwo'):
    print('gcd', f, '1024:', T[1024, f, 0], T[1024, f, 1], '| widths where shifting has less W:', [w for w in sorted({k[0] for k in T}) if T[w, f, 1][0] < T[w, f, 0][0]], '| less C+E both:', [w for w in sorted({k[0] for k in T}) if T[w, f, 1][1] < T[w, f, 0][1] or T[w, f, 1][2] < T[w, f, 0][2]])
print('\nnative 0316'); P = {}; old = C()
for r in S.rows(D, 'NATIVE-RUNS-*.jsonl') + S.rows(D, 'CONTINUATION-RUNS-*.jsonl') + S.rows(D, 'PRIORITY-RUNS-*.jsonl'):
    if r['arm'] == 'old': old[r.get('outcome'), r.get('passed')] += 1
    else: P[r['kind'], r['key']] = r
print('old', dict(old), 'E4 keys', len(P)); cat = {(r['kind'], r['key']): 'panel' for r in panel}
t = C(((k[0], cat.get(k, 'curve')), str(r.get('outcome')), r.get('passed', False)) for k, r in P.items())
for k, v in sorted(t.items(), key=str): print('  ', *k, v)
print('\n0323'); L = S.rows(S.D23, 'PATCHED-RUNS-*.jsonl'); print(len(L), C(r['outcome'] for r in L), C(r['matched'] for r in L), 'distinct', len({(r['kind'], r['key'], r['observer']) for r in L}))
for k in ('integer', 'fraction', 'system', 'polynomial', 'prime', 'gcd', 'primitive'):
    R = [r for r in L if r['kind'] == k]; print('  ', k, len(R), 'peer', sum(bool(r['peer_pass']) for r in R), 'matched', sum(r['matched'] for r in R), dict(C(r['outcome'] for r in R if not r['matched'])))
M = [r for r in L if r['matched']]; print('matched and actual = expected, paid+events = expected price', sum(str(r['actual']) == str(r['expected']) and r['paid'] + [r['events']] == r['expected_price'] for r in M), 'peer success and matched', sum(bool(r['peer_pass']) for r in M), 'new', sum(not r['peer_pass'] for r in M))
print('raw bytes equal to the peer', [r['key'] for r in M if r['peer_pass'] and r['peer_sha'] == r['stdout_sha']], 'panel matched', C(r['kind'] for r in M if r['category'] == 'panel'))
print('capped', [(r['key'], r['stdout_bytes'], r['exit']) for r in L if r['outcome'] == 'incomplete'], 'largest matched record', max((r['stdout_bytes'], r['key']) for r in M))
pr = [r for r in L if r['kind'] == 'prime']; print('prime answers', C(str(r['actual']) for r in pr if r['observer'] == 'ordinary'), 'linked', sum(r['observer'] != 'ordinary' for r in pr))
rd = [json.loads(l) for l in open(glob.glob(S.D23 + '/reader/replay.jsonl')[0])]; print('reader rows', len(rd), 'keys', list(rd[0])[:14])
