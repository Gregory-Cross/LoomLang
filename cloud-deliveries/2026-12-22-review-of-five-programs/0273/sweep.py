"""G(n,p) sweep beyond n=17: raw, truth-raw (E3), B (best of the report's arms) and D (cursor), own meter. Cap raised to n."""
import sys, copy, time; sys.path.insert(0, '.')
from meter import Meter; from graphs import *; from progs import *
def prog(arm, n):
    if arm in ('raw', 'truth'):
        d = copy.deepcopy(RAW if arm == 'raw' else truth_raw()); d['pool']['17'] = 1000; return d
    return mask_prog('B', cap=1000) if arm == 'B' else cursor_prog(cap=1000) if arm == 'D' else bsearch_prog(top=32 if n > 32 else 16, cap=1000)
def run(arm, A):
    d = prog(arm, len(A))
    rows = 'truth' if arm == 'truth' else 'matrix' if arm == 'raw' else 'mask'
    d = with_graph(d, upper(A) if arm in 'DE' else A, rows=rows)
    m = Meter(d, extra_ops=True); return m.run(), m
ARMS = ('raw', 'truth', 'D', 'E') if len(sys.argv) < 2 or sys.argv[1] != 'B' else ('raw', 'truth', 'B', 'D', 'E')
if sys.argv[1:2] == ['B']: sys.argv.pop(1)
grid = [(float(a), int(b)) for a, b in (x.split(':') for x in sys.argv[1:])]
for p, n in grid:
    A = gnp(n, p, 1000*n+int(100*p)); out = {}
    for arm in ARMS:
        t = time.time(); r, m = run(arm, A); out[arm] = (r, m.W, m.paid)
    assert len({v[0] for v in out.values()}) == 1
    Q = None
    print('p=%.2f n=%d max=%d ' % (p, n, out['raw'][0]) + ' '.join('%s W=%d' % (a, v[1]) for a, v in out.items()) +
          '  best number/raw=%.2f' % (min(out['D'][1], out['E'][1])/out['raw'][1]), flush=True)
