# Every cycle type has a permutation with inv = maj: a short proof

INFERENCE. The proof is complete and uses no table, no computer and no cited theorem. It isn't claimed to be new: see the sources at the end.

For a word w = w(1)…w(n), inv(w) is the number of pairs i < j with w(i) > w(j), and maj(w) is the sum of the j with w(j) > w(j+1).

**Theorem.** Let n ≥ 1 and let m₁, m₂, … ≥ 0 satisfy Σ k·m_k = n. Some permutation w of {1,…,n} has exactly m_k cycles of length k for each k, and inv(w) = maj(w).

**Step 1: a valley permutation v of the cycle type.** Call v a *valley* if, for some c with 0 ≤ c ≤ n, it decreases on {1,…,c} and increases on {c+1,…,n}. Let g(x) = |2x−1| on [0,1]. It decreases on the left half x < ½ and increases on the right half x > ½. Take these finite sets, each permuted by g in one cycle:

- O₁ = {1}, a fixed point in the right half;
- O₂ = {⅓}, a fixed point in the left half;
- for k ≥ 3, with N = 2^k−1: O_k = {1 − 2^i/N : 1 ≤ i ≤ k−1} ∪ {1/N}.

For O_k: g(1/N) = 1 − 2/N. If 1 ≤ i ≤ k−2, then 1 − 2^i/N > ½ and g(1 − 2^i/N) = 1 − 2^(i+1)/N. Last, 1 − 2^(k−1)/N = (2^(k−1)−1)/N < ½, and g sends it to 1/N. The k points are distinct: the k−1 points 1 − 2^i/N decrease strictly to (2^(k−1)−1)/N, which exceeds 1/N as k ≥ 3. So O_k is one cycle of length k, and exactly two of its points, 1/N and (2^(k−1)−1)/N, lie in the left half. Different O_k are disjoint, since the length of the g-cycle of a point tells k for k ≥ 3, and 1 ≠ ⅓. No point is ½.

Replace each point of O_k (k ≠ 2) by a block of m_k consecutive places, and the point ⅓ by a block of 2m₂ places, with the blocks in the order of the points on the line. There are Σ k·m_k = n places; number them 1,…,n. Let v send the block of x to the block of g(x), reversing the order if x < ½ and keeping it if x > ½. Since g is injective on the chosen points, v is a permutation. It decreases on the places left of ½ and increases on those right of ½, both within a block and between blocks, so v is a valley.

Its cycles: the block of 1 gives m₁ fixed places. The block of ⅓ is reversed onto itself; its length is even, so it gives m₂ cycles of length 2. For k ≥ 3, going once round O_k reverses a block twice, so v^k is the identity on these blocks and they give m_k cycles of length k.

**Step 2: w = v⁻¹.** It has the same cycle type. For each j, {w(1),…,w(j)} is the set of places where v takes a value ≤ j. As v is a valley, this set is an interval. So for j ≥ 2 the letter w(j) is either larger than all earlier letters or smaller than all of them. In the first case w(j) adds 0 to inv, and j−1 is no descent. In the second it adds j−1 to inv, and j−1 is a descent. Summing over j gives inv(w) = maj(w). ∎

**Example.** Type (3,2,1): the points are 1/7 < 1/3 < 3/7 < 5/7 < 1, with blocks of 1, 2, 1, 1, 1 places. So v = 5 3 2 1 4 6, w = 4 3 2 5 1 6, and inv(w) = maj(w) = 1+2+4 = 7.

**What is known.** The result isn't new in substance. SOURCE (0324/LITERATURE.md, which read the paper): it follows from Thibon's count of unimodal permutations by cycle type (2001). Periodic orbits of one-humped maps are the usual way to describe such permutations. The papers could not be opened in this review: see `../4-cycle-types/THIBON.md`.
