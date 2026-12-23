"""Cheaper ways for all six tasks on the author's 2,040 inputs (written after the author's files were read).
Usage: rivals.py panel.jsonl [e4.mjs]. No literal table has more than 1056 slots, a tuple used twice counted once."""
from my_programs import *
from collections import defaultdict
from statistics import median
import sys
inn = lambda i: G(V('in'), i)

def pieces(src, name, n):               # cut a number below 2^n into digits of base 16, by divmod
    if n <= 4: return [], [V(src)]
    k = 8 if n > 8 else 4; d = name+'d'
    ps, out = [(d, O('divmod', V(src), 1 << k)), (d+'l', G(V(d), 1)), (d+'h', G(V(d), 0))], []
    for part, m in ((d+'l', k), (d+'h', n-k)):
        p, o = pieces(part, part, m); ps += p; out += o
    return ps, out
tab2 = lambda f, k=16: tuple(tuple(f(a, b) for b in range(k)) for a in range(k))
at2 = lambda t, a, b: G(G(L(t), a), b)
PAR = tuple(bin(z).count('1') % 2 for z in range(256)); HI = tuple(max(0, z.bit_length()-1) for z in range(256))

def sets_with(n): return lets([('x', inn(0)), ('y', inn(1)), ('i', O('and', V('x'), V('y'))), ('u', O('or', V('x'), V('y')))], ('tup', [V('i'), V('u'), O('sub', V('u'), V('i'))]))
def sets_without(n):
    if n <= 4: return at2(tab2(lambda a, b: (a & b, a | b, a ^ b)), inn(0), inn(1))
    p, xs = pieces('x', 'x', n); q, ys = pieces('y', 'y', n); e = None
    for i, (a, b) in enumerate(zip(xs, ys)):
        t = at2(tab2(lambda u, v: (u & v) << 4*i), a, b); e = t if e is None else O('add', e, t)
    return lets([('x', inn(0)), ('y', inn(1))]+p+q+[('i', e), ('u', O('sub', O('add', V('x'), V('y')), V('i')))], ('tup', [V('i'), V('u'), O('sub', V('u'), V('i'))]))
def code_with(n):
    a = O('and', inn(0), inn(1))
    if n <= 8: return G(L(PAR), a)
    return ('let', 'z', a, at2(((0, 1), (1, 0)), G(L(PAR), O('shr', V('z'), 8)), G(L(PAR), O('and', V('z'), 255))))
def code_without(n):
    p, xs = pieces('x', 'x', n); q, ys = pieces('y', 'y', n); s = None
    one = tab2(lambda u, v: PAR[u & v]); two = (one, tab2(lambda u, v: 1-PAR[u & v]))
    for a, b in zip(xs, ys): s = at2(one, a, b) if s is None else G(G(G(L(two), s), a), b)
    return lets([('x', inn(0)), ('y', inn(1))]+p+q, s)
def reach(n, step):
    ps, m = [], inn(0)
    for r in range(n-1):
        for j in range(n): ps.append((f'm{r}_{j}', m)); m = step(V(f'm{r}_{j}'), j)
    return lets(ps, m)
reach_with = lambda n: reach(n, lambda m, j: ('if0', O('and', m, 1 << j), m, O('or', m, inn(j+1))))
reach_without = lambda n: reach(n, lambda m, j: at2(tab2(lambda a, r: a | r if a >> j & 1 else a, 1 << n), m, inn(j+1)))
def highest(x, lo, hi):                 # greatest i in lo..hi with x >= 2^i, by halving
    if lo == hi: return L(lo)
    mid = (lo+hi+1)//2; return ('if0', O('sub', x, 2**mid-1), highest(x, lo, mid-1), highest(x, mid, hi))
P2 = tuple(1 << i for i in range(9))
def scale(n, ops):
    top = G(L(HI), V('x')) if n <= 8 else ('if0', V('q'), G(L(HI), V('x')), G(L(tuple(8+t for t in HI)), V('q'))) if ops else highest(V('x'), 0, n-1)
    if ops: body = [('x', inn(0)), ('k', inn(1)), ('z', O('shl', V('x'), V('k')))]+([('q', O('shr', V('x'), 8))] if n > 8 else []); back = O('shr', V('z'), V('k'))
    else: body = [('x', inn(0)), ('k', G(L(P2), inn(1))), ('z', O('mul', V('x'), V('k')))]; back = G(O('divmod', V('z'), V('k')), 0)
    return lets(body, ('tup', [V('z'), back, top]))
WAYS = [('sets', sets_with, sets_without), ('code parity', code_with, code_without), ('reachability', reach_with, reach_without),
        ('sieve', lambda n: sieve_with(n, 'sub'), sieve_tables), ('pack/unpack', pack_with, lambda n: pack_table(n) if n == 4 else pack_without(n)), ('scale/highest', lambda n: scale(n, True), lambda n: scale(n, False))]
if __name__ == '__main__':
    built, rows, checked, tool = {}, defaultdict(list), 0, sys.argv[2] if len(sys.argv) > 2 else None
    for line in open(sys.argv[1]):
        r = json.loads(line); t, n = r['task'], r['n']; v = tuple(r['v']) if t != 3 else r['v'][0]; row = [r['arms']['full']['W'], r['arms']['none']['W']]
        want = eval(r['arms']['full']['expected'])
        for w in (1, 2):
            e = built.setdefault((t, n, w), WAYS[t][w](n)); g, W, C, ev, log = model(e, v)
            if g != want: raise SystemExit(f'WRONG ANSWER task {t} n {n} way {w} input {v}: {g}, expected {want}')
            row.append(W)
            if tool and len(rows[t, n]) == 3:
                got = e4(document(e, v), tool); checked += 1
                if got != (g, W, C, ev): raise SystemExit(f'EVALUATOR DIFFERS task {t} n {n} way {w}: {got} against {(g, W, C, ev)}')
        rows[t, n].append(row)
    print('median W | author with | author without | ratio | mine with | mine without | ratio | inputs where mine without <= author with')
    for (t, n), rs in sorted(rows.items()):
        a, b, c, d = (median(x[i] for x in rs) for i in range(4))
        print(f'{WAYS[t][0]} {n} | {a} | {b} | {b/a:.1f} | {c} | {d} | {d/c:.2f} | {sum(x[3] <= x[0] for x in rs)} of {len(rs)}')
    al = [x for rs in rows.values() for x in rs]; print('inputs', len(al), '| all answers right | mine without <= author with:', sum(x[3] <= x[0] for x in al), '| mine without < mine with:', sum(x[3] < x[2] for x in al), '| evaluator runs equal in answer, W, C, events:', checked)
