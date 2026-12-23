"""Static marks against every way through an activation. Counts by kind; planted faults must be caught.
   python check.py small | random | faults"""
import sys, random, time, collections
from names import *
from gen import trees, build, rprog
def compare(g, marks, C, first):
    """C counts by kind; first keeps the smallest example of each fault"""
    for d, z in g['definitions'].items():
        try: ts = traces(d, z)
        except OverflowError: C['definition skipped, over 4000 ways'] += 1; continue
        C['definitions'] += 1
        for t, (e, last) in zip(ts, ends_by_runs(ts)):
            C['ways'] += 1; got, bad = ends_by_marks(marks, d, t)
            if bad: C['FAULT names a binder not begun'] += bad; first.setdefault('not begun', z)
            for b, m in e.items():
                C['bindings'] += 1; x = got.get(b)
                if x != m:
                    k = 'FAULT missing' if x is None else 'FAULT too early' if x < m else 'FAULT too late'
                    C[k] += 1; n = len(z['sites'])
                    if k not in first or len(first[k][0]['sites']) > n: first[k] = (z, b[0], t)
                    continue
                mo = t[m][0]; mo = 'its beginning' if m == b[1] else 'the last read' if mo == 'read' and last.get(b) == m else 'the choice of a rule (hidden parameter)' if mo == 'start' else mo
                C['ends at ' + mo + ('' if b in last else ', never read on this way') + (', after its last read' if b in last and last[b] < m else '')] += 1
def small(n):
    for k in range(1, n + 1):
        for t in trees(k, 1): yield {'definitions': {'f': build('f', ['x'], [t])}}
def rand(n, seed):
    r = random.Random(seed)
    for _ in range(n): yield rprog(r)
def report(title, C, first):
    print(title); [print('   %-62s %d' % (k, C[k])) for k in sorted(C)]
    for k, v in first.items():
        if k != 'not begun': print('   smallest', k, ':', v[1], v[0].get('root'), v[0].get('rules'), v[0]['sites'])
if __name__ == '__main__':
    what = sys.argv[1]; t0 = time.time()
    src = {'small': lambda: small(6), 'random': lambda: rand(6000, 377), 'faults': lambda: itertools.chain(small(5), rand(700, 1))}[what]
    jobs = [('draft rule', draft), ("author's method, one mark a site (text)", lambda g: author(g, 'text')), ("author's method, keys of mark.py (JSON, model)", lambda g: author(g, 'points'))]
    if what == 'faults': jobs = [('planted: ' + f, lambda g, f=f: draft(g, f)) for f in ('unread', 'let', 'children', 'same child', 'one branch', 'select', 'no select', 'no outside', 'hidden')]
    J = [(n, m, collections.Counter(), {}) for n, m in jobs]; progs = 0
    for g in src():
        progs += 1
        for n, m, C, first in J: compare(g, m(g), C, first)
    print(what, 'programs', progs)
    for n, m, C, first in J:
        if what == 'faults': 
            f = {k: v for k, v in C.items() if k.startswith('FAULT')}; print(n, 'CAUGHT' if f else 'NOT CAUGHT', f)
        else: report(n, C, first)
    print('seconds %.0f' % (time.time() - t0))
