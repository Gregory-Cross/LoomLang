"""usage: native_confirm.py AUTHOR guards.log...   (1) every false claim behind a guard loss the author's inputs miss, on the
reference evaluator: the program refuses, the program without the guard accepts. (2) prices of the own evaluator against
the reference on a sample of the battery, one of each ending and class at least. (3) smallest set of inputs that sees all losses."""
import collections
from guards import *
L = [json.loads(l) for f in sys.argv[2:] for l in open(f) if l[0] == '[']
byt = {text(v): (v, e) for v, e in BAT}; bad = n = 0; P0 = machine()
def nat(prog, v): return native(start(prog, POOL, DECL, v, 10**6, 10**6))
miss = [r for r in L if len(r) > 4 and r[4] == 'NOT SEEN' and r[3] in ('unsound', 'lax', 'incomplete')]
for r in miss:
    if r[3] != 'unsound': continue
    v, e = byt[r[6][0]]; a, b = nat(PROG, v), nat(mutate(*r[:3]), v); n += 1
    ok = 'form' not in a[1] and b[1] == f'form.{r[6][1]}(⟨⟩)' and decide(matrix(v)) != r[6][1]; bad += not ok
    print(*r[:3], text(v), '| true class', decide(matrix(v)), '| with guard', a[1], '| without', b[1], 'ok' if ok else 'FAULT')
print('unsound losses confirmed', n - bad, 'of', n)
c = collections.Counter(); pick = [x for x in BAT if x[1] is not None][::3] + [x for x in BAT if x[1] is None][::331]
for v, e in pick:
    x = P0.run(v); y = nat(PROG, v); ok = (x[0], show(x[1]), *x[2:]) == tuple(y); c[y[1], ok] += 1
print('own evaluator against reference (answer, work, construction, events equal):', dict(c))
cand = {r[6][0] for r in miss}; sees = {}
for i, r in enumerate(miss):
    P = machine(mutate(*r[:3]))
    for t in cand:
        if answer(run(P, byt[t][0])) != byt[t][1]: sees.setdefault(t, set()).add(i)
left = set(range(len(miss))); print('losses not seen by the author:', len(miss), collections.Counter(r[3] for r in miss)); print('greedy set of inputs that sees them all:')
while left:
    t = max(sorted(sees, key=len), key=lambda t: len(sees[t] & left)); print('  ', t, 'rules', byt[t][1], 'sees', len(sees[t] & left)); left -= sees[t]
