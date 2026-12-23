"""grid.py OUT.tsv : my own operands. One line per pair: kind, x, y (decimal). kind s = also for the Lean functions, w = only prices and evaluator."""
import random, sys
r = random.Random(20261223); s = []; w = []
s += [(x, y) for x in range(9) for y in range(9)]
edge = [2**k + e for k in (4, 5, 8, 16) for e in (-1, 0, 1)]
s += [(x, y) for x in edge for y in (0, 1, 2, 3, 15, 16, 17)]
def num(b): return r.randrange(2**(b-1), 2**b) if b > 1 else r.randrange(2)
for _ in range(120): s.append((num(r.randint(1, 60)), num(r.randint(1, 60))))
for _ in range(60): s.append((num(r.randint(1, 60)), num(r.randint(1, 7))))
for a in (31, 32, 33): s += [(2**a-1, 2**(b-1)) for b in (1, 2, 16, a)]          # every quotient digit is 1
for a, b in ((400, 200), (200, 400), (1500, 3), (3, 1500), (700, 700), (257, 256), (256, 257), (1024, 1), (1, 1024), (500, 10), (900, 11), (1025, 11)):
    w += [(num(a), num(b)), (2**a-1, 2**(b-1)), (2**(a-1), 2**b-1)]
w += [(5, 2**k+1) for k in range(11, 30)]                                         # shl near the grant and the certified stop
seen = set()
with open(sys.argv[1], 'w') as f:
    for k, l in (('s', s), ('w', w)):
        for p in l:
            if p not in seen: seen.add(p); print(k, *p, sep='\t', file=f)
print(len(seen), 'pairs')
