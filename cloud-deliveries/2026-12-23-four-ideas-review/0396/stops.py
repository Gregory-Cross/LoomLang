"""Check 3. Order, stops, count 0, wrong count, huge count, failure, nesting, and what is alive. usage: E3_IMAGE=... stops.py"""
import sys, resource
resource.setrlimit(resource.RLIMIT_AS, (2**30, 2**30))
from model import run
bad = 0
v = lambda x: ['var', x]; L = lambda x: ['lit', x]; one = lambda b: {'main': {'params': ['n'], 'body': b}}
def at(tag, defs, x, W, C, kind, paid, last=None, **kw):       # expected values typed by hand from the tariff
    global bad; m = run(defs, x, W=W, C=C, **kw); ok = (m.kind, m.w, m.c) == (kind, *paid) and (last is None or (m.cut or (m.result,))[0] == last)
    bad += not ok; print('ok ' if ok else 'BAD', tag, m.kind, f'{m.w}/{m.c}', m.cut or m.result, f'turns {m.turns}'); return m
cnt = one(['for', 'i', 's', v('n'), L(7), ['add', v('s'), L(1)]]); big = 10**9
at('count 0: only entry, bound, seed', cnt, 0, 3, 0, 'return', (3, 0), '7')
at('count 1', cnt, 1, 39, 5, 'return', (39, 5), '8')
at('stop at the turn', cnt, 1, 4, 5, 'stop', (3, 0), 'turn')
at('stop in the body after a paid turn', cnt, 1, 5, 5, 'stop', (5, 1), 'local')
at('no construction for the index', cnt, 1, 99, 0, 'stop', (3, 0), 'turn')
at('no construction for the new value', cnt, 1, 99, 4, 'stop', (7, 1), 'add')
at('count 2^100, W=3', cnt, 2**100, 3, 0, 'stop', (3, 0), 'turn')
at('count 2^100, body s, W=99', one(['for', 'i', 's', v('n'), L(7), v('s')]), 2**100, 99, big, 'stop', (99, 60), 'turn')
at('count a tuple, DESIGN 16.6 (Q-ForNone)', cnt, [], 99, 99, 'return', (3, 0), 'option.0(⟨⟩)')
at('count a tuple, study (CANDIDATES.md line 11)', cnt, [], 99, 99, 'return', (5, 0), 'option.0(⟨⟩)', q0=False)
at('same start, W=4: DESIGN returns', cnt, [], 4, 99, 'return', (3, 0))
at('same start, W=4: study stops', cnt, [], 4, 99, 'stop', (3, 0), 'for.wrong', q0=False)
f = {'params': ['p'], 'rules': [{'patterns': [['con', 'option', 1, [['var', 'x']]]], 'body': v('x')}]}
at('no rule fits in turn 0', {**one(['for', 'i', 's', v('n'), L(7), ['call', 'f', v('s')]]), 'f': f}, 2, big, big, 'failure', (7, 1))
at('no rule fits, count 0', {**one(['for', 'i', 's', v('n'), L(7), ['call', 'f', v('s')]]), 'f': f}, 0, big, big, 'return', (3, 0))
T = ['caseLit', 'order', 2]
at('while true, body s: 3 work a turn, never free', one(['while', 's', L(7), T, 'order', 2, v('s')]), 0, 302, 0, 'stop', (302, 0))
at('self call for ever: 3 work a turn', one(['choose', T, 'order', [[2, ['call', 'main', v('n')]]], v('n')]), 7, 301, 0, 'stop', (301, 0))
at('while test of another kind: none, carried value gone', one(['while', 's', L(7), L(7), 'order', 2, v('s')]), 0, 99, 0, 'return', (3, 0), 'option.0(⟨⟩)')
nest = one(['for', 'i', 's', v('n'), L(0), ['for', 'j', 't', v('i'), v('s'), ['add', v('t'), L(1)]]])
m = run(nest, 5); print('nested in one definition, 0+1+2+3+4 =', m.result, 'turns', m.turns); bad += (m.result, m.turns) != ('10', 15)
print('# what is alive: peak cells for a growing count (15.13 rule as proposed)')
one_ = ['choose', ['compare', v('n'), L(0)], 'order', [[2, ['call', 'g', ['sub', v('n'), L(1)]]]], v('n')]
A = {'main': {'params': ['x'], 'body': ['call', 'g', v('x')]}, 'g': {'params': ['n'], 'body': one_}}
B = one(['for', 'i', 's', v('n'), ['tuple', L(0), L(1)], ['tuple', ['get', v('s'), L(1)], ['get', v('s'), L(0)]]])
D = one(['while', 's', ['add', v('n'), L(0)], ['compare', v('s'), L(0)], 'order', 2, ['sub', v('s'), L(1)]])
for tag, d in (('self countdown', A), ('count, carried pair', B), ('while countdown', D)):
    q = [run(d, n) for n in (4, 64, 1024)]; print(tag, 'peaks', [z.peak for z in q], 'construction', [z.c for z in q], 'open calls', [z.maxdepth for z in q]); bad += q[2].peak > 40
print('# planted: old value kept to the end of the loop must raise the peak')
import model
class Leak(model.Run):
    def loop(s, x, env):
        keep = s.drop; s.drop = lambda u: None if u.size == 3 else keep(u)
        try: return super().loop(x, env)
        finally: s.drop = keep
a, b = run(B, 64).peak, None
z = Leak(B); z.pay('entry', 1); z.call('main', [z.own(model.start(64))]); b = z.peak
print('peak', a, 'with the leak', b, 'caught' if b > a else 'MISSED'); bad += b <= a
print('# order in the older reference loop (b13-pair, reading A): bound, then seed, then the unpriced turn')
import json, os, subprocess
for n, W, want in ((0, 9, ['entry', 'local', 'literal', 'result 7']), (1, 9, ['entry', 'local', 'literal', 'turn']), (1, 2, ['entry', 'local', 'refused literal'])):
    d = {'batch': 'B13', 'start': 'X', 'fixture_key': 'B13/X@0', 'reading': 'A', 'statement': None, 'context': {'admission': 'A0', 'admission_map': 'A01',
      'build': 'B0', 'descriptors': {'canonical': 'K0', 'hash': 'H0', 'profile': 'b13-pair'}, 'export': 'b', 'program': 'P', 'schedule': 'no-external-interruption',
      'scope': 'serial-root'}, 'pool': {'n': n, 's': 7}, 'admissions': {'h0': 'n'}, 'offered': ['h0'], 'grant': {'W': W, 'C': 9}, 'declarations': [],
      'program': {'entry': 'd0', 'definitions': {'d0': {'parameters': ['p0'], 'root': 'n0', 'sites': {'n0': ['for', 'n1', 'n2', 'n3'], 'n1': ['local', 'd0.p0'],
      'n2': ['literal', 's'], 'n3': ['local', 'd0.n0.y']}}}}, 'selection': ['d0', 'n1', 1]}
    b = json.dumps(d).encode(); p = subprocess.run([os.environ['E3_IMAGE'], 'B13/X@0/A', 'ordinary', 'program-stdin', str(len(b))], input=b, capture_output=True, timeout=30)
    got = []
    for r in map(json.loads, p.stdout.splitlines()):
        if r['kind'] == 'private-event': got.append(r['event'] if r['phase'] == 'Commit' else 'refused ' + r['event'])
        if r['kind'] == 'unpriced-boundary': got.append(r['event'])
        if r['kind'] == 'public-projection' and 'result' in r['projection']: got.append(f"result {r['projection']['result']}")
    print('ok ' if got == want else 'BAD', f'count {n}, W {W}:', got); bad += got != want
print('faults:', bad); sys.exit(bool(bad))
