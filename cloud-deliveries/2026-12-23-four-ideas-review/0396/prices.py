"""Check 1. The study's six self-call programs and the reader's own on the reference evaluator, then all 18 and
the reader's own programs in model.py. usage: E3_IMAGE=... prices.py STUDY_FOLDER"""
import json, sys, resource
resource.setrlimit(resource.RLIMIT_AS, (2**30, 2**30))
from pathlib import Path
from model import run, key, Run
from ref import ref
from hand import sum_, fib
S = Path(sys.argv[1]); bad = 0
table = {}
for l in (S/'METRICS.tsv').read_text().splitlines()[1:]:
    c = l.split('\t'); table[c[0], c[1]] = tuple(map(int, c[7:10]))
A = lambda *a: list(a); v = lambda x: ['var', x]; L = lambda x: ['lit', x]
def names(ev): return [(n, w, c) for n, w, c in ev]
def same_events(m, r): return [e[1:] for e in m.ev] == [e[1:] for e in r[4]]
def check(tag, ok, *more):
    global bad; bad += not ok; print('ok ' if ok else 'BAD', tag, *more)
print('# study programs: reference evaluator (self) and model.py against METRICS.tsv')
for (t, m), row in table.items():
    d = json.loads((S/'programs'/f'{t}-{m}.json').read_text()); x, defs = d['input'], d['definitions']
    q = run(defs, x); ok = key(q)[1:] == row; note = ''
    if m == 'self':
        r = ref(defs, x); ok = ok and r[:4] == key(q) and same_events(q, r); note = f'reference {r[0]} {r[1]}/{r[2]}/{r[3]}'
    check(f'{t}-{m}', ok, *key(q), f'peak {q.peak}', note)
    f = {'sum': sum_, 'fib': fib}.get(t)
    if f: check(f'  hand {t}-{m}', f(x, m) == row)
print('# the unused argument "limit" taken out of A and C')
def strip(e):
    if isinstance(e, list) and e and e[0] == 'call' and e[1] in ('drive', 'inner'): return ['call', e[1], strip(e[2])]
    return [strip(y) for y in e] if isinstance(e, list) else e
tot = {}
for t in ('sum', 'power', 'euclid', 'search', 'fib', 'nested'):
    for m in ('self', 'while'):
        d = json.loads((S/'programs'/f'{t}-{m}.json').read_text())
        defs = {f: {'params': [p for p in q['params'] if p != 'limit'], 'body': strip(q['body'])} for f, q in d['definitions'].items()}
        q = run(defs, d['input']); tot[t, m] = key(q)
        if m == 'self': r = ref(defs, d['input']); check(t + '-self no limit, reference', r[:4] == key(q))
    check(t + ' A = C', tot[t, 'self'] == tot[t, 'while'], *tot[t, 'self'])
print('# reader\'s own, no carried pair where none is needed')
K = lambda e, j, yes, no: ['choose', e, 'order', [[j, yes]], no]
own = {}
own['sum', 'self'] = {'g': {'params': ['n', 'a'], 'body': K(['compare', v('n'), L(0)], 2, ['call', 'g', ['sub', v('n'), L(1)], ['add', v('a'), v('n')]], v('a'))},
    'main': {'params': ['x'], 'body': ['call', 'g', v('x'), L(0)]}}, 4
own['sum', 'count'] = {'main': {'params': ['x'], 'body': ['for', 'i', 'a', ['add', v('x'), L(1)], L(0), ['add', v('a'), v('i')]]}}, 4
own['fib', 'self'] = {'g': {'params': ['n', 'a', 'b'], 'body': K(['compare', v('n'), L(0)], 2, ['call', 'g', ['sub', v('n'), L(1)], v('b'), ['add', v('a'), v('b')]], ['tuple', v('a'), v('b')])},
    'main': {'params': ['x'], 'body': ['call', 'g', v('x'), L(0), L(1)]}}, 5
own['fib', 'count'] = {'main': {'params': ['x'], 'body': ['for', 'i', 's', v('x'), ['tuple', L(0), L(1)], ['tuple', ['get', v('s'), L(1)], ['add', ['get', v('s'), L(0)], ['get', v('s'), L(1)]]]]}}, 5
rem = {'params': ['a', 'b'], 'body': K(['compare', v('a'), v('b')], 0, v('a'), ['call', 'rem', ['sub', v('a'), v('b')], v('b')])}
own['euclid', 'self'] = {'rem': rem, 'g': {'params': ['u', 'w'], 'body': K(['compare', v('w'), L(0)], 2, ['call', 'g', v('w'), ['call', 'rem', v('u'), v('w')]], v('u'))},
    'main': {'params': ['p'], 'body': ['let', 'x', ['get', v('p'), L(0)], ['let', 'y', ['get', v('p'), L(1)], ['call', 'g', v('x'), v('y')]]]}}, [6, 4]
own['euclid', 'while'] = {'rem': rem, 'main': {'params': ['p'], 'body': ['get', ['while', 's', v('p'), ['compare', ['get', v('s'), L(1)], L(0)], 'order', 2,
    ['tuple', ['get', v('s'), L(1)], ['call', 'rem', ['get', v('s'), L(0)], ['get', v('s'), L(1)]]]], L(0)]}}, [6, 4]
want = {'sum': '10', 'fib': '⟨5,8⟩', 'euclid': '2'}
for (t, m), (defs, x) in own.items():
    q = run(defs, x); ok = q.result == want[t]; note = ''
    if m == 'self': r = ref(defs, x); ok = ok and r[:4] == key(q) and same_events(q, r); note = 'reference agrees'
    check(f'own {t}-{m}', ok, *key(q), f'peak {q.peak}', note)
print('# planted faults')
d = json.loads((S/'programs'/'sum-self.json').read_text()); q = run(d['definitions'], 4, plant='compare'); r = ref(d['definitions'], 4)
check('compare one too low is seen by the reference', not (r[:4] == key(q) and same_events(q, r)))
d = json.loads((S/'programs'/'sum-count.json').read_text()); q = run(d['definitions'], 4, plant='index')
check('index digit left out is seen by the hand formula', key(q)[1:] != sum_(4, 'count'))
print('faults:', bad); sys.exit(bool(bad))
