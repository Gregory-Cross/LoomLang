"""What do the author's documents answer to tables that are not the intended one? usage: malformed.py REF RED BLUE [OTHER.json ...]
(for an OTHER document, one table goes in for both colours)"""
import sys, json, itertools as I
sys.path.insert(0, sys.path[0] + '/../shared'); import refrun, interp
ref, *fs = sys.argv[1:]; ds = [json.load(open(f)) for f in fs]; R = interp.pool(ds[0])['graph']; B = interp.pool(ds[1])['graph']
def mod(t, ch): t = [list(r) for r in t]; [t[u].__setitem__(v, x) for (u, v), x in ch.items()]; return t
Q = (0, 5, 11, 16); up = {(a, b): 1 for a, b in I.combinations(Q, 2)}; lo = {(b, a): 1 for a, b in I.combinations(Q, 2)}
z = [[0] * 17 for _ in range(17)]
cases = [('red table', R), ('blue table', B), ('all zero', z), ('all one off the diagonal', [[int(i != j) for j in range(17)] for i in range(17)]),
 ('K4 0,5,11,16 planted, symmetric', mod(R, {**up, **lo})), ('same K4 only above the diagonal', mod(R, up)), ('same K4 only below the diagonal', mod(R, lo)),
 ('lower half all ones', [[1 if j < i else R[i][j] for j in range(17)] for i in range(17)]), ('diagonal all ones', [[1 if j == i else R[i][j] for j in range(17)] for i in range(17)]),
 ('entries 1 -> 7', [[7 * x for x in r] for r in R]), ('entry (0,1) = 2', mod(R, {(0, 1): 2, (1, 0): 2})),
 ('one pair changed 1->0', mod(R, {(0, 1): 0, (1, 0): 0})), ('one pair changed 0->1', mod(R, {(0, 3): 1, (3, 0): 1})),
 ('two rows swapped', [R[1], R[0]] + list(R[2:])), ('first 16 rows of red', R[:16]), ('first 3 rows of red', R[:3]), ('empty tuple', []),
 ('18 rows, empty graph', [[0] * 18 for _ in range(18)]), ('17 rows of 18 zeros', [[0] * 18 for _ in range(17)]), ('17 rows, last row short', list(R[:15]) + [R[15][:16], R[16]]),
 ('row 3 of length 4', list(R[:3]) + [R[3][:4]] + list(R[4:])), ('row 16 is the number 0', list(R[:16]) + [0]), ('row 5 is the number 0', list(R[:5]) + [0] + list(R[6:])), ('the number 17', 17)]
for name, t in cases:
    out = []
    for d in ds[:1] if len(ds) == 2 else ds[2:]:
        e = interp.put(d, t); a = refrun.run(ref, e); m = interp.run(e); r = m['result']; same = [a['W'], a['C'], a['paid']] == [m['W'], m['C'], m['paid']] and (a.get('result') == r or r == interp.NONE and 'option' in str(a.get('result')))
        out.append(f"{a.get('result', a.get('error'))} W={a['W']} C={a['C']} mine {'agrees' if same else 'DIFFERS ' + str(r) + str(m['paid'])}")
    print(f'{name:36s}', ' || '.join(out), flush=True)
