"""Plant a fault in one definition of the program; some question or wrong evidence must notice. plant.py TREE EVALUATOR PROGRAM.json"""
import copy, json, subprocess, sys, tempfile
from pathlib import Path
import ask
from ask import E, M, P
run, go = ask.setup(*sys.argv[1:3]); t = json.loads(Path(sys.argv[3]).read_text())
def lit(d, o, new): return lambda t: t['program']['definitions'][d]['sites'].__setitem__(o, new)
F = [('a number with a divisor counts as prime', lit('f_nodiv', 'n30', ['literal', 'one']), [-4, 0, 1], E(4, 0), 'no'),       # where d*d = p
     ('the same, where d*d < p', lit('f_nodiv', 'n15', ['literal', 'one']), [-36, 0, 1], E(36, 0), 'no'),
     ('the product of the parts is not compared', lambda t: t['program']['definitions']['f_nlist_eq'].update(root='s4', sites={'s4': ['literal', 'one']}), [-1, 0, 1], M((3, [1, 0, 1])), 'no'),
     ('a part that can be split passes', lambda t: t['program']['definitions']['f_irdegrees'].update(root='z', sites={'z': ['literal', 'one']}), [-1, 0, 1], M((3, [2, 0, 1])), 'no'),
     ('f and the product are not compared', lambda t: t['program']['definitions']['f_eq'].update(root='z', sites={'z': ['literal', 'one']}), [2, 0, 1], P([1, 1], [1, 1]), 'no'),
     ('the remainder is the quotient', lit('q_rem', 'n4', ['literal', 'zero']), [2, 0, 1], E(2, 0), 'yes')]
seen = 0
for name, plant, f, c, want in F:
    u = copy.deepcopy(t); plant(u); before, after = (go(p, (ask.poly(f), c), 'a4-pair')[0] for p in (t, u))
    yes = lambda r: str(r[1]).startswith('answer.'); ok = yes(before) == (want == 'yes') and yes(after) != yes(before); seen += ok
    print('noticed    ' if ok else 'NOT NOTICED', name, '|', before[1], '->', after[1])
print(f'{seen} of {len(F)} noticed')
