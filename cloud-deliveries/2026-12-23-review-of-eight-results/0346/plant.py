"""Plants. usage: plant.py DELIVERY gates I/N | plant.py DELIVERY real
gates: each gate (a truth analysis with else-answer false) made to go on whatever its test says, one at a time, on the interpreter. Only starts
 that this gate refuses in the unchanged program can show the plant, so up to 250 of them are run, spread over the families.
real: one literal of wordPrior changed (false -> true) on the evaluator: a table that is no group must then be accepted, and the unchanged program must refuse it."""
import sys, json, copy, random
what = sys.argv[2:]; sys.argv[2:] = ['none']
from lib import *
import attack; from collections import defaultdict
PROG = attack.PROG
def small(x): return not (ist(x) and x and ist(x[0]) and x[0] and ist(x[0][0]) and len(x[0][0]) > 4)
if what[0] == 'gates':
    i, N = map(int, what[1].split('/')); at = defaultdict(lambda: defaultdict(list)); pick = {}
    for f, x in attack.F: pick.setdefault((f, truth(x)), []).append(x)
    rnd = random.Random(3); n = 0
    for (f, t), xs in pick.items():
        if t != 'refuse' or f in ('all loops n=5', 'two-sided-inverse loops n=6', 'all bijections n=6'): continue
        for x in rnd.sample(xs, min(len(xs), 1500)):
            if small(x) or f == 'hidden fault':
                g = set(); run_model(PROG, x, gates=g); n += 1
                for a in g: at[a][f].append(x)
    G = [(d, s) for d, D in PROG['definitions'].items() for s, n1 in D['sites'].items() if n1[0] == 'case_of' and n1[2] == 'truth' and D['sites'][n1[3][0][1]] == ['literal', 'false']]
    print('starts traced', n, 'gates', len(G), 'slice', what[1])
    for d, s in G[i::N]:
        Q = copy.deepcopy(PROG); c = Q['definitions'][d]['sites'][s]; c[3][0][1] = c[3][1][1]
        fam = [list(v) for v in at[d, s].values()]; run = 0; hit = None
        while fam and run < 250 and not hit:
            for v in list(fam):
                x = v.pop(); run += 1
                if not v: fam.remove(v)
                try: k = kind(run_model(Q, x)[0])
                except RecursionError: k = 'endless'
                if k != 'refuse': hit = (k, str(x)[:150]); break
        print(d, s, 'refusing starts', sum(map(len, at[d, s].values())), 'run', run, 'SEEN' if hit else 'NOT SEEN', *(hit or ()), sep='\t')
else:
    Q = copy.deepcopy(PROG); st = Q['definitions']['wordPrior']['sites']
    site = [s for s, n in st.items() if n[0] == 'case_of' and st[n[3][0][1]] == ['literal', 'false']][0]; lit = st[site][3][0][1]; st[lit] = ['literal', 'true']
    x = next(x for f, x in attack.F if f == 'hidden fault')
    a, b = run_real(PROG, x), run_real(Q, x)
    print('changed wordPrior.' + lit, 'table', x[0][0], 'is a group:', is_group(x[0][0], 6)); print('unchanged', *a); print('planted', *b)
    sys.exit(not (kind(a[0]) == 'refuse' and kind(b[0]) == 'iso'))
