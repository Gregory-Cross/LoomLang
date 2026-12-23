"""python3 order_of_rules.py FOLDER_OF_STARTS : the four rules for names compared on drawn programs, on calls in turn, and the parts of the peak for three programs of the shelf."""
import sys, json, collections; sys.dont_write_bytecode = True
from pathlib import Path; from note import program, document; from count import count; from draw import draw
G = {'W': 450, 'C': 10**6, 'L': 10**6}; t = collections.Counter(); ratio = []
for s in range(1500):
    d = document(*draw(80000 + s), G, 'a4-live'); m = {k: count(d, last=k) for k in (False, 'rules', 'tail', True)}
    for a, b in ((True, 'tail'), (True, 'rules'), ('tail', False), ('rules', False)): t['%s above %s' % (a, b)] += any(x[1] + x[2] > y[1] + y[2] or x[3] > y[3] for x, y in zip(m[a].checks, m[b].checks)) or len(m[a].checks) != len(m[b].checks)
    ratio.append(m[False].largest / max(1, m[True].largest))
ratio.sort(); print('1500 drawn', dict(t), 'scope/last median %.2f most %.1f' % (ratio[750], ratio[-1]))
mutual = "main(x) = a(x)\na(n) = case cmp(n,0) of order {1(e) -> 0} else b(n-1)\nb(n) = case cmp(n,0) of order {1(e) -> 1} else a(n-1)"
for n in (10, 100, 400): print('a and b in turn', n, {str(k): count(document(program(mutual), n, {'W': 10**7, 'C': 10**7, 'L': 10**7}, 'a4-live'), last=k).largest for k in (False, 'tail', True)})
for w in ('08', '10', '12'):
    f = sorted(Path(sys.argv[1]).rglob(w + '*input-%s.start.json' % ('2' if w == '12' else '1')))[0]; d = json.loads(f.read_text()); d['grant'] = {'W': 10**9, 'C': 10**9, 'L': 10**9}
    print(f.name[:28], {str(k): (m.largest, 'values %d calls %d' % m.peak_at, 'depth %d' % m.depth) for k in (False, 'tail', True) for m in [count(d, last=k)]})
