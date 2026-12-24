"""Program C carries a table: the rows of three circles, and one set of five points with its mirror image. What if an entry were wrong?
usage: table_c.py EVALUATOR"""
import copy, json, sys
from concurrent.futures import ThreadPoolExecutor
import drawn, loom

t = json.loads((drawn.HERE / 'programs/c-circle.json').read_text()); full = 2 ** 43 - 1
name = {v: k for k, v in t['pool'].items() if type(v) is int}
rep, neg = (sum(1 << i for i in p) for p in ([0, 1, 2, 22, 23], [0, 42, 41, 21, 20]))
rows = drawn.flipped(43, drawn.SIXTEEN)
questions = {   # each with what is true of its graph
    'the 42 points':                      [43, full - 1, rows, drawn.SIXTEEN],
    'the circle of 43, unchanged':        [43, full, drawn.circle(43), []],
    'point 0 back, the 16 changes kept':  [43, full, rows, drawn.SIXTEEN],
    'without the change 11-32':           [43, full - 1, drawn.flipped(43, drawn.SIXTEEN[:-1]), drawn.SIXTEEN[:-1]]}
def entry(old, new): u = copy.deepcopy(t); assert old in name; u['pool'][name[old]] = new; return u
def base_row():      # one join missing in the table's circle of 43, on both sides
    u = copy.deepcopy(t); r = drawn.circle(43)
    for i, j in ((0, 1), (1, 0)): assert r[i] in name; u['pool'][name[r[i]]] = r[i] ^ 1 << j
    return u
tables = {'as delivered': t, 'mirror image = 42 of the 43 points': entry(neg, full ^ 8), 'one point too many in the mirror image': entry(neg, neg | 1 << 7),
          'one point wrong in the five': entry(rep, rep ^ 1 << 23 ^ 1 << 24), 'one join missing in the circle': base_row()}
jobs = [(a, b) for a in tables for b in questions]
with ThreadPoolExecutor(4) as ex: said = list(ex.map(lambda j: loom.run(sys.argv[1], loom.start(tables[j[0]], questions[j[1]]))[0].strip(), jobs))
false_yes = 0
for (a, b), r in zip(jobs, said):
    x = json.loads(json.dumps(questions[b])); v = drawn.judge_c(x, r)
    if v == 'WRONG': v = 'WRONG: a false yes' if r == 'ramsey.0(⟨⟩)' else 'WRONG: a false refusal' if r.startswith('truth') else 'WRONG'
    false_yes += v.endswith('yes') and v != 'yes'; print(f'{a:42}| {b:36}| {r:24}| {v}')
print(false_yes, 'false yes')
def fives(rows, k, red):     # every set of k points all of one colour, by plain search
    out = []
    def go(c, s):
        if len(s) == k: out.append(s); return
        while c: i = (c & -c).bit_length() - 1; c &= c - 1; go(c & (rows[i] if red else ~rows[i]), s + [i])
    go(2 ** len(rows) - 1, []); return out
for p, k in ((5, 3), (17, 4), (43, 5)):
    r, b = (fives(drawn.circle(p), k, c) for c in (True, False)); turns = {frozenset((i + t) % p for i in (0, 1, 2, 22, 23)) for t in range(p)}
    print(f'circle of {p}: {len(r)} sets of {k} all joined, {len(b)} all apart; the table has', 'all of them' if not b and ({frozenset(s) for s in r} == turns if p == 43 else not r) else 'NOT ALL')
