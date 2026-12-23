# The theorem from Thibon's enumerator, and without it

Written before I opened ../short-proof/SHORT-PROOF.md. Programs: thibon.py, thibon.log.

**Finding (INFERENCE).** The derivation in 0324/LITERATURE.md is right, given Thibon's formula. The formula agrees with brute force for every partition of n = 1..14. I could not open Thibon's paper, so the wording and the numbers "Theorem 1.1, Corollary 1.2" rest on 0324 alone. Section 3 proves the same result without citation, so nothing depends on that paper.

## 1. What I could and could not read

| Source | State here |
|---|---|
| J.-Y. Thibon, The Cycle Enumerator of Unimodal Permutations, 2001, arXiv math/0102051 | NOT OPENED. curl: "CONNECT tunnel failed, response 403 (this session's network settings don't allow this host)"; page reader: host not found. |
| T. Gannon, The Cyclic Structure of Unimodal Permutations, arXiv math/9906207 | NOT OPENED (same host). |
| I. Gessel, C. Reutenauer, JCTA 64 (1993) 189-215 | NOT OPENED. |
| A. Weiss, T. D. Rogers, on orientation reversing cycles in the quadratic map | NOT OPENED; no text found. |
| K. Archer, S. Elizalde, Cyclic permutations realized by signed shifts, arXiv 1304.7790 | NOT OPENED (same host). |
| W. Y. C. Chen, N. J. Y. Fan, T. X. S. Li, arXiv 1004.3202, cited by 0324 | NOT OPENED; not needed. |

SECONDARY, summaries of a web search only (2026-12-23), not the papers:
- Thibon gives a generating function by cycle type; his Corollary 1.2 counts transitive unimodal permutations of S_n as (1/n) sum over odd d | n of mu(d) 2^(n/d-1). This agrees with 0324.
- A later paper (arXiv math/0102105) restates, as Gannon's, this theorem: let s_1, s_2, ... be the shapes of transitive unimodal permutations; the number of unimodal permutations with n_i cycles of shape s_i is 2^(l-1), l the number of i with n_i > 0. If that is the exact statement, existence for every cycle type is one line away: each length k has a shape, so take any multiplicities. The search found no sentence that says "every cycle type occurs". That is NOT FOUND, not "new".

## 2. The derivation

SOURCE (0324/LITERATURE.md, "opened and read" by its author, not by me): unimodal means increasing to the maximum, then decreasing, and
1 + 2 sum over nonempty alpha of u_alpha p_alpha = prod over k >= 1 of ((1+p_k)/(1-p_k))^(c_k), c_k = (1/k) sum over d | k, d odd, of mu(d) 2^(k/d-1),
with u_alpha the number of unimodal permutations of cycle type alpha and p_alpha the product of the p_k over the parts.

Conventions. The empty partition gives 1, not 2, so n = 0 stands outside the factor 2. The one-point word is unimodal and u_(1) = 1. The product runs over all k >= 1.

Test: for n = 1..14, all 507 partitions, u_alpha counted over the 2^(n-1) unimodal words equals half the coefficient; 0 mismatches. For n <= 8 those words were compared with the definition over all n! words. c_1.. = 1,1,1,2,3,5,9,16,28,51,93,170,315,585 equals the counted transitive ones. Faults seen: c_4 = 1 gives 139 mismatches; no factor 2 gives 507; all divisors in place of the odd ones is not integral.

Step 1, each c_k >= 1. c_k counts the unimodal k-cycles, and 2,3,...,k,1 is one (for k = 1: the word 1). If one doubts the corollary: compare the coefficient of p_k in the formula. On the right it is 2c_k, on the left 2u_(k), so c_k = u_(k) >= 1 follows from the theorem itself.
Step 2, positivity. (1+p)/(1-p) = 1 + 2p + 2p^2 + ... has only positive coefficients. A product of c >= 1 such series does too. In the variables p_1, p_2, ... the coefficient of p_1^(m_1) p_2^(m_2)... is the product of one coefficient per k, hence positive. So u_alpha > 0 for every alpha.
Step 3, reversal. Let r(i) = n+1-i and v = r u r. Then v(i) = n+1-u(n+1-i), so v is decreasing, then increasing (a valley). It is conjugate to u, so has the same cycle type.
Step 4, inverse. w = v^(-1) has the cycle type of v. w(j) is the place of the value j in v. The places of the values 1..j are {i : v(i) <= j}. Because v decreases then increases, this set is an interval (if a < b < c and v(a), v(c) <= j, then v(b) <= max(v(a), v(c)) <= j). So each prefix of w is a set of consecutive integers.
Step 5, inv = maj. Let the set {w(1..j)} be an interval for each j. Then w(j+1) is just above or just below the interval of the first j. Above: no new inversion, no descent at j. Below: j new inversions, and a descent at j, since w(j) lies in the interval; it adds j to maj. Both statistics start at 0 and always grow alike. So inv(w) = maj(w).

The reversal in step 3 cannot be dropped: for n = 6, 24 of the 32 inverses of increasing-then-decreasing words have inv different from maj. Steps 3-5 were run on all 4,095 words for n <= 12; for n <= 8 the image is exactly the set of all words with interval prefixes.

## 3. A proof with no citation

Let T(x) = 1 - |1-2x| on [0,1]: strictly increasing on [0,1/2], strictly decreasing on [1/2,1].

Orbits. O_1 = {0}. O_2 = {2/3}, a fixed point with 2/3 > 1/2. For k >= 3, O_k = the orbit of a = 2/(2^k-1). With N = 2^k-1, in numerators over N: 2, 4, ..., 2^(k-1), then 2N - 2^k = 2^k - 2 (since 2^(k-1) > N/2), then 2N - 2^(k+1) + 4 = 2. The k numbers are distinct: the powers 2..2^(k-1) increase, and 2^(k-1) < 2^k - 2 for k >= 3. Exactly two, 2^(k-1) and 2^k - 2, are above N/2. No point is 1/2, since N is odd (and 2/3, 0 are not 1/2). Orbits for different k are disjoint: points of O_k have least period k for k >= 3; the points 0 and 2/3 are fixed and different.

Copies. Let the partition have m_k parts equal to k. Give each point of O_k the copies (x,0), ..., (x,M-1), M = m_k, but M = 2m_2 for k = 2. Order all pairs first by x, then by the copy. Let f(x,j) = (T(x), j) if x < 1/2, and (T(x), M-1-j) if x > 1/2.
f is a bijection. It is increasing on the pairs with x < 1/2 and decreasing on those with x > 1/2: for different x because T is, for equal x by the choice of the copy. The first group comes before the second. So f, read in this order, is increasing, then decreasing (one group may be empty). 
Cycles. k = 1: m_1 fixed points. k = 2: j goes to 2m_2-1-j on one point, with no fixed copy, so m_2 cycles of length 2. k >= 3: k steps reverse the copies twice, so return each to itself, and fewer steps do not return x; m_k cycles of length k. So f has the wished cycle type. Steps 3-5 finish the proof. QED

The program builds this permutation for every partition of n <= 22 and five larger ones (4,512 in all), and checks type, shape, intervals and inv = maj. Faults seen, among the 138 partitions of n <= 10: copies not reversed, 79 fail; the honest 2-cycle {2/5, 4/5} in place of the doubled point 2/3, 30 fail (it has one decreasing point, so its copies join in 4-cycles).

The cost is a sort of n pairs: no search and no table. This is what a Lean proof or a Loom program should formalize.
