"""Hunt for a yes to something false: polynomials with factors, and evidence of kinds 1 and 2 made to look right: each part of a wrong claim is
taken from a careless checker that forgets one of the tests. wrong_yes.py TREE EVALUATOR PROGRAM.json"""
import json, sys
from pathlib import Path
import ask
from ask import E, M, P
run, go = ask.setup(*sys.argv[1:3]); t = json.loads(Path(sys.argv[3]).read_text())
S = [ # every polynomial here has factors, but for the last three, where the claim is a product; in front stands the test that a careless checker would leave out
 ('p prime (4)', [-4, 0, 1], E(4, 0)), ('p prime (9)', [-9, 0, 1], E(9, 0)), ('p prime (25)', [-25, 0, 1], E(25, 0)), ('p prime (15)', [-15 * 15 + 0, 0, 1], E(15, 0)),
 ('p prime (6): x^2 + 5x + 6 at 6', [6, 5, 1], E(6, 0)), ('p prime (6): (x+36)(x-6)', [-216, 30, 1], E(6, 0)), ('p*p', [4, 4, 1], E(2, 0)), ('p*p after the shift', [0, 0, 1, 1], E(2, 1)),
 ('p prime (10): (x+2)(x+5) = x^2 + 7x + 10 at 10', [10, 7, 1], E(10, 0)), ('p prime (6): (x+12)(x+18)', [216, 30, 1], E(6, 0)), ('p prime (6): (x+2)(x+3)(x+1)', [6, 11, 6, 1], E(6, 0)),
 ('every coefficient but the last', [2, 3, 1], E(2, 0)), ('shift is 0 or 1', [6, 5, 1], E(2, 3)), ('mod 4 no field: x^2 - 1', [-1, 0, 1], M((4, [3, 0, 1]))), ('mod 9', [0, 0, 1], M((9, [0, 0, 1]))),
 ('a part tested for roots only: x^4 + x^2 + 1 mod 2', [1, 0, 1, 0, 1], M((2, [1, 0, 1, 0, 1]))), ('a part that is not split: x^4 + 4 mod 3', [4, 0, 0, 0, 1], M((3, [1, 0, 0, 0, 1]))),
 ('the product of the parts', [-1, 0, 1], M((2, [1, 1, 1]))), ('a part 1', [-1, 0, 1], M((3, [1], [2, 0, 1]))), ('a part 0', [-1, 0, 1], M((3, [0]))), ('the last coefficient of a part', [-1, 0, 1], M((3, [2, 0, 2], [2]))),
 ('all rows count, not one', [-1, 0, 1], M((2, [1, 1], [1, 1]), (2, [1, 1], [1, 1]))), ('degree 1 left out: x^3 - 1 mod 2', [-1, 0, 0, 1], M((2, [1, 1], [1, 1, 1]))), ('degrees add up: 1 + 1', [4, 0, 0, 0, 1], M((5, [1, 1], [2, 1], [3, 1], [4, 1]))),
 ('a constant', [7], E(7, 0)), ('a constant, no rows', [7], M()), ('a zero at the end', [2, 0, 1, 0], E(2, 0)), ('last coefficient 2', [1, 3, 2], M((2, [1, 1]))), ('last coefficient 4, Eisenstein 3: 4x^2 - 9', [-9, 0, 4], E(3, 0)),
 ('product with a constant', [2, 0, 1], P([2, 0, 1], [1])), ('product with -1', [2, 0, 1], P([-2, 0, -1], [-1])), ('product of irreducible x^2 + 2 off by one', [2, 0, 1], P([1, 1], [1, 1]))]
bad = 0
for name, f, c in S:
    r = go(t, (ask.poly(f), c), 'a4-pair')[0]; ok = r[0] == 'result' and str(r[1]) in ask.no; bad += not ok
    print('ok   ' if ok else 'A YES', name, r[1])
print(f'{len(S) - bad} of {len(S)} refused'); sys.exit(bad > 0)
