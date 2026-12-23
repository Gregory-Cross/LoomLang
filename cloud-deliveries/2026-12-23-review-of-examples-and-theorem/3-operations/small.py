"""Hand prices against the run, and the digit ranges of mul with a zero factor in three programs.
usage: small.py PATCHED_EXE PEER_SECOND_TEXT.mjs PEER_THIRD_TEXT.mjs"""
import sys, json, subprocess
import starts as S
exe, p2, p3 = sys.argv[1:4]
def doc(op, x, y, W, C, prof='a4-pair'):
    pool = {'zero': 0}
    if x: pool['x'] = x
    if y and y != x: pool['y'] = y
    lab = lambda v: 'zero' if v == 0 else 'x' if v == x else 'y'
    return S.dump({'batch': 'R3', 'start': f'{op}-{x}-{y}', 'context': S.ctx('A', 'M', 'B', 'K0', 'H0', prof, 'P'), 'pool': pool, 'admissions': {'input': 'zero'},
        'offered': ['input'], 'grant': {'W': W, 'C': C}, 'declarations': [], 'program': {'entry': 'main', 'definitions': {'main': {'parameters': ['arg'], 'root': 's0',
        'sites': {'s0': ['prim', op, ['s1', 's2']], 's1': ['literal', lab(x)], 's2': ['literal', lab(y)]}}}}, 'selection': ['main', 's0', 1], 'builtin_pool': []})
def patched(d): return subprocess.run([exe, 'R3/' + json.loads(d)['start'], 'ordinary', 'program-stdin', str(len(d))], input=d, capture_output=True, timeout=30)
def lines(out): return [json.loads(l) for l in out.splitlines()]
def total(L):
    ev = [l for l in L if l.get('kind') == 'private-event' and l['phase'] == 'Commit']
    return ev[-1]['committed_pair'] + [len(ev)], L[-1]['projection'], ev[-1]
HAND = {('mul', 6, 13): ([95, 7, 4], '78'), ('mul', 0, 9): ([63, 1, 4], '0'), ('divmod', 9, 0): ([12, 3, 4], '⟨0,9⟩'), ('divmod', 5, 20): ([72, 7, 4], '⟨0,5⟩'),
        ('divmod', 100, 7): ([215, 9, 4], '⟨14,2⟩'), ('and', 12, 5): ([43, 3, 4], '4'), ('shl', 5, 3): ([43, 6, 4], '40'), ('shr', 40, 9): ([35, 1, 4], '0')}
for (op, x, y), (h, r) in HAND.items():
    a, pr, e = total(lines(patched(doc(op, x, y, 1000, 1000)).stdout)); print(op, x, y, 'hand', h, 'run', a, 'result', pr['result'], 'route', e['primitive'].get('route'), 'EQUAL' if a == h and str(pr['result']) == r else 'DIFFERENT')
    # exact grant is enough, one unit less of work or construction stops
    for W, C, want in ((h[0], h[1], False), (h[0] - 1, h[1], True), (h[0], h[1] - 1, True)):
        L = lines(patched(doc(op, x, y, W, C)).stdout); assert ('stop' in L[-1]['projection']) == want, (op, W, C)
print('exact grants suffice; one unit less of either stops: 8 starts x 3')
print('\nDigit ranges [operand, first, last]: size pass | Stage')
def ranges(e):
    f = {q['phase']: q.get('digit_ranges') for q in e['fragments']}
    return ' | '.join(str([[t['position'], t['first'], t['last']] for t in f[k]]) for k in ('SizePass', 'Stage')), next(q['reference'] for q in e['fragments'] if q['phase'] == 'Stage')
for x, y in ((0, 2), (2, 0), (0, 0), (0, 9), (1, 2), (5, 2)):
    d = doc('mul', x, y, 1000, 1000); one = json.loads(d)
    outs = {'patched': patched(d).stdout}
    for n, p in (('peer, second text', p2), ('peer, third text', p3)):
        outs[n] = subprocess.run(['node', p, 'ordinary'], input=d, capture_output=True, timeout=30).stdout
    for n, o in outs.items():
        try: a, pr, e = total(lines(o)); print(f'mul({x},{y})', n.ljust(18), a, pr['result'], *ranges(e))
        except Exception as ex: print(n, 'no record', repr(ex)[:80], o[:200])
