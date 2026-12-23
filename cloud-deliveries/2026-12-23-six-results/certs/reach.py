"""reach.py: which primes have a certificate of the 0435 form at all: n = kq+1, q reachable, k < q (i.e. n < q*q), from q = 2.
A witness always exists (a primitive root), so this divisor condition alone decides. Counts by exact enumeration."""
from sympy import primerange, factorint
import math
N = 10**6; R = {2}; first = []
for p in primerange(3, N):
    q = max(factorint(p-1))
    if q*q > p and q in R: R.add(p)
    elif len(first) < 14: first.append(p)
P = list(primerange(2, N))
print('smallest primes without a certificate of this form:', first)
for m in (100, 1000, 10**4, 10**5, 10**6): a = sum(p < m for p in P); b = sum(p < m for p in R); print(f'below {m}: {a} primes, {b} reachable, {100*b/a:.1f} %')
