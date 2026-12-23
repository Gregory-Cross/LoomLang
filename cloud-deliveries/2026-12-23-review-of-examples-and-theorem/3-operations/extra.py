"""Three checks that the bank of 0316 lacks.  usage: extra.py PATCHED_EXE BASE_EXE
1 old libraries on the unpatched evaluator (feefe95b), selected panel rows: answer, price, input hash, own oracle.
2 linear systems with a wrong certificate or malformed input: old and new library against the oracle (the 500 panel rows all answer true).
3 both gcd programs on the grid 0..20 x 0..20, zeros included (the bank has no zero)."""
import sys, json, hashlib, subprocess, collections, random
from math import gcd
import starts as S, oracle as O
new, base = sys.argv[1:3]; b = S.bank()
def run(exe, doc):
    d = json.loads(doc); p = subprocess.run([exe, d['batch'] + '/' + d['start'], 'ordinary', 'program-stdin', str(len(doc))], input=doc, capture_output=True, timeout=60)
    L = p.stdout.splitlines(); j = json.loads(L[-1]); last = next(e for e in map(json.loads, reversed(L[:-1])) if e['kind'] == 'private-event')
    return str(j['projection'].get('result')), last['committed_pair'] + [last['committed_prefix_after']]
c = collections.Counter()
for (k, key), r in b.items():
    if 'old' not in r or hashlib.sha256(key.encode()).digest()[0] % 10 != 3 or r['cohort'].startswith('env') or r['old']['price'][2] > 30000: continue
    doc = S.start16(S.program(k, 'old'), S.payload(r), *r['old']['price'][:2], f'{k}-{key}', 'a3b-pair')
    a, p = run(base, doc)
    c[k, 'hash', S.sha(doc) == r['old']['sha256'], 'answer', a == O.answer(k, S.payload(r)), 'price', p == r['old']['price']] += 1
print('1', dict(c))
rnd = random.Random(20261223); c = collections.Counter()
def edit(v, path, f): return f(v) if not path else v[:path[0]] + (edit(v[path[0]], path[1:], f),) + v[path[0] + 1:]
def signed(n): return ('c', 'signed', int(n < 0), abs(n))
rowsS = [r for r in b.values() if r.get('kind') == 'system' and r['payload'][0] == 'tuple' and not r['key'].startswith('dense') and min(r['payload'][1:3]) > 0]
for r in rnd.sample(rowsS, 40):
    v = S.payload(r); cert = v[5]; bump = lambda x: signed(O.ds(x) + rnd.choice([-1, 1]))
    m, n = v[1], v[2]; vecpath = (5, 3, 2) if cert[2] == 0 else (5, 3); size = n if cert[2] == 0 else m
    edits = {'one entry of the witness': edit(v, vecpath + (rnd.randrange(size) + 1,), bump), 'one entry of b': edit(v, (4, rnd.randrange(m) + 1), bump),
             'one entry of A': edit(v, (3, rnd.randrange(m) + 1, rnd.randrange(n) + 1), bump), 'witness too short': edit(v, vecpath, lambda t: t[:-1]),
             'negative zero in b': edit(v, (4, 1), lambda x: ('c', 'signed', 1, 0)), 'other kind of certificate': edit(v, (5, 2), lambda j: 1 - j)}
    if cert[2] == 0: edits['denominator 0'] = edit(v, (5, 3, 1), lambda x: 0)
    else: edits['zero witness'] = edit(v, (5, 3), lambda t: ('t', *[signed(0)] * m))
    for e, w in edits.items():
        want = O.answer('system', w); got = [run(new, S.start16(S.program('system', a), w, 10**7, 10**7, 'neg', q))[0] for a, q in (('old', 'a3b-pair'), ('new', 'a4-pair'))]
        c[e, want, 'both agree' if got == [want] * 2 else 'both return none, not false' if got == ['option.0(⟨⟩)'] * 2 else f'FAULT {got}'] += 1
print('2'); [print('  ', *k, n) for k, n in sorted(c.items())]
bad = 0; n = 0
for x in range(21):
    for y in range(21):
        for arm in (0, 1):
            a, _ = run(new, S.start16(S.program('gcd'), ('t', arm, x, y), 10**6, 10**6, 'g')); n += 1; bad += a != str(gcd(x, y))
print('3 gcd grid', n, 'wrong', bad)
