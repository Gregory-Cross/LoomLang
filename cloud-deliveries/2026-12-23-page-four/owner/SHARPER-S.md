# The constructions that a division can have

INFERENCE. Letters as on the page: n ÷ d with d > 0, a = bits(n), b = bits(d), a ≥ b ≥ 2, K = a−b+1, R = a+4, c = 3+bits(q)+bits(r).

**Claim.** The set of c, over all n and d of these widths, is every number from max(5, a−b+4) to R, but for a = 3, b = 2, where 7 = R doesn't occur.

**Lower end.** c ≥ 3+1+1 = 5. If a > b, then n ≥ 2^(a−1) and d < 2^b, so n/d > 2^(a−1−b), so q ≥ 2^(a−b−1) and bits(q) ≥ a−b. With bits(r) ≥ 1 this gives c ≥ a−b+4.

**Upper end.** The page proves c ≤ R.

**Every number between occurs.**

*K = 1 (a = b).* The numbers are 5 to b+4.
- 5: n = d, so q = 1, r = 0.
- 4+j for j = 2 to b: n = d+r with d = 2^(b−1) and r = 2^(j−1) for j < b. Then r < d and n < 2^b, q = 1. For j = b take n = 2^(b−1), d = n+1, which has b digits since b ≥ 2: q = 0, r = n.

*K ≥ 2.* The numbers are K+3 to K+b+3.
- K+3: a division with bits(q) = K−1 and bits(r) = 1. For K = 2 take d = 2^b−1, q = 1, r = 1: n = 2^b has a = b+1 digits, and r < d. For K ≥ 3 take d = 2^b−1, q = 2^(K−1)−1, r = 0: n = 2^a−2^(K−1)−2^b+1 is below 2^a. With s = 2^(K−1) ≥ 4 and t = 2^(b−1) ≥ 2 it is at least 2^(a−1) = st, since st−s−2t+1 = (s−2)(t−1)−1 ≥ 1.
- K+3+j for j = 1 to b−1: d = 2^(b−1), q = 2^(K−1), r with j digits, r < d. n = 2^(a−1)+r has a digits.
- K+b+3 = R: bits(q) = K and bits(r) = b, so q ≥ s, r ≥ t and d ≥ t+1. The least such n is s(t+1)+t = st+s+t. It has a digits exactly if s+t < st, that is (s−1)(t−1) > 1. This fails only for s = t = 2, so K = 2, b = 2, a = 3. ∎

**Checked by counting** all n below 2^10 and all d below 2^8 (`../checks/exact.py`): 52 pairs of widths, one exception, (3, 2). With today's lower end 5, the set isn't exact for 29 of the 42 pairs with b ≥ 2.
