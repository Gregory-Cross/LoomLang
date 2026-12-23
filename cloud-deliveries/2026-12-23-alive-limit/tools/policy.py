"""policy.py LAST [IMAGE of the 'call' rule] : the four sizes of an open call on drawn programs; the 'call' rule in the real evaluator."""
import sys, json, collections, statistics, multiprocessing
sys.dont_write_bytecode = True
from gen import gen; from alive import Run, big; import e3
def one(a):
    i, exe = a; res = []
    def go():
        d = gen(i); p = {k: Run(d, k).run()['peak'] for k in ('path', 'one', 'call', 'held')}; same = None
        if exe:
            r = Run(d, 'call').run(); same = True
            for L in (None, p['call'], p['call'] - 1):
                q = {**d, 'L': L}; m = Run(q, 'call').run(); x = e3.call(exe, e3.start(q), True, L)
                same &= (m['peak'], m['outcome']) == (x['peak'], x['end']) and [[e['V'], e['R'], e['g']] for e in m['events'] if e['outcome'] not in ('work', 'construction')] == [l[2:5] for l in x['live']]
        res.append((p, same))
    big(go); return res[0]
if __name__ == '__main__':
    with multiprocessing.Pool(4) as pool: R = pool.map(one, [(i, sys.argv[2] if len(sys.argv) > 2 else None) for i in [*range(int(sys.argv[1])), *range(5000, 5000 + int(sys.argv[1]) // 4)]])
    n = len(R); print(n, 'programs'); print('call rule, image against alive.py, three limits each:', collections.Counter(s for _, s in R))
    for k in ('one', 'call', 'held'):
        q = [p['path'] / p[k] for p, _ in R]; print('peak(path)/peak(%s): median %.2f, largest %.2f; path smaller %d, equal %d' % (k, statistics.median(q), max(q), sum(p['path'] < p[k] for p, _ in R), sum(p['path'] == p[k] for p, _ in R)))
    print('one <= call <= held on', sum(p['one'] <= p['call'] <= p['held'] for p, _ in R), '; call <= path on', sum(p['call'] <= p['path'] for p, _ in R), '; held <= path on', sum(p['held'] <= p['path'] for p, _ in R))
