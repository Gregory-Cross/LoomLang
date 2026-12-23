"""Does the 100,000 walk limit refuse canonical at n=6? The offered input is handed to the evaluator with a tiny grant: admission decides, the run stops at once.
Then smaller parts of A bracket the limit. usage: walk.py"""
import sys; sys.path[:0] = ['.', '../shared']; from common import *; import refrun, time
n, P, R, A = valid('canonical', 6)
def go(name, x):
    d = with_input('canonical', x, 60); s = len(json.dumps(d, separators=(',', ':'))); t = time.time(); r = refrun.run(REF, d)
    sz = lambda v: 1 + sum(map(sz, v)) if type(v) == tuple else 1
    print(name, 'document bytes', s, 'offered walk', sz(x), '->', r.get('ending'), 'exit', r['exit'], r.get('error', '')[:300], '%.1fs' % (time.time() - t), flush=True)
go('n=6 full A', (n, P, R, A))
for k in 5000, 5210, 5215, 5220, 6000: go(f'n=6 first {k} rows of A', (n, P, R, A[:k]))
go('n=6 empty A', (n, P, R, ()))
for arm in 'burnside', 'certify':
    P7, R7 = catalogue(7); x = (7, P7, R7) + (((0,) * 21,),) * (arm == 'certify'); d = with_input(arm, x, 60); r = refrun.run(REF, d)
    print('n=7', arm, 'tables alone' if arm == 'burnside' else 'tables and one graph', 'document bytes', len(json.dumps(d, separators=(',', ':'))), '->', r.get('ending'), 'exit', r['exit'], r.get('error', '')[:200])
