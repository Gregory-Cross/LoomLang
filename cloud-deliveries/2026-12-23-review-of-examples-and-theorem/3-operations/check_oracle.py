"""Own oracle against the answers in the ledgers of 0316: all rows, old and new. argv: optional plant name."""
import sys, collections, json
import starts as S, oracle as O
if len(sys.argv) > 1 and sys.argv[1] == 'plant':
    def trunc(a, b):                       # truncating instead of Euclidean division
        if b == 0: return 0, a
        q = abs(a) // abs(b) * (1 if (a < 0) == (b < 0) else -1)
        return q, a - b * q
    O.divide = trunc
b = S.bank(); c = collections.Counter(); bad = []
for (k, key), r in b.items():
    if k == 'prime': continue
    a = O.answer(k, S.payload(r)); exp = str(r['expected'])
    got = {'expected': exp}
    if k != 'gcd':
        for arm in ('old', 'new'):
            if arm in r and 'answer' in r[arm]: got[arm] = str(r[arm]['answer'])
    for arm, x in got.items():
        c[k, arm, x == a] += 1
        if x != a: bad.append((k, key, arm, x[:60], a[:60]))
for k, v in sorted(c.items()): print(*k, v)
print('disagreements', len(bad), bad[:4])
