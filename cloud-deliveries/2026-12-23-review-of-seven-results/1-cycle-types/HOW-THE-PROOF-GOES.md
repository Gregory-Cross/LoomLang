# How the Lean proof of 0329 goes

INFERENCE, from reading the Lean files. Names in `code` are Lean lemmas. A permutation is written w(1)…w(n). inv counts the pairs i<j with w(i)>w(j), maj is the sum of the j with w(j)>w(j+1).

**Points.** Give each part m its own m points, linked in a cycle:
- m = 1: one fixed point F.
- m ≥ 3: A → B → Z(m−2) → Z(m−3) → … → Z(1) → A.
- m = 2: two points T. All 2k points T together are paired first with last, second with last but one, and so on: k cycles of length 2.

`peak_exact_part_period` : a point that belongs to a part m returns for the first time after exactly m steps. So the successor map is a bijection (`peak_image_injective`, `peak_permutation`): a point is found back from its successor by going round.

**Order.** Put the points in the order F, Z, A, T, B. Z goes by falling r, then falling m; A by falling m; B by rising m. Equal parts are told apart by their number, in opposite directions for A and B. Call F and Z positive, A, T and B negative. The successor map rises on the positive points (`peak_positive_rank_mono`) and falls on the negative ones (`peak_negative_rank_mono`). Numbered in this order it is a permutation p that rises and then falls.

**The word.** Put r(i) = n+1−i and w = r p⁻¹ r. Its cycle lengths are those of p. Reading w from left to right, each new letter is above all earlier ones or below all of them, according to the sign of the predecessor of a point. Lean defines `witness` straight from these signs: "true" shifts the earlier letters up and appends 1, "false" appends the next number. The link with p is `witness_peak_conjugate`. It rests on `peak_bit_equal` (a sorted list without repetition is fixed by its set of entries) and `bit_conjugate` (induction on the signs).

**inv = maj.** Let j letters stand already. A new greatest letter adds nothing to inv or maj. A new least letter adds j to both. So inv = maj for every list of signs (`interval_equal`), and each such word is a permutation (`witness_permutation`).

**Cycle type.** By the conjugacy, among 1..n exactly m·(number of parts m) places have first return m (`witness_period_count`). In any permutation this number is m·(number of m-cycles) (`orbit_count_law`: each cycle has one least element and m places). Cancel m (`target_from_count_law`). ∎

## Compared with SHORT-PROOF.md of the previous review

**It is the same proof in other clothes, and the same permutation.**
- Measured: the two words agree for all 272 partitions of n ≤ 12, n = 0 included (`defs.out`, C).
- Proved for all n: read the order above backwards. B(m) is the point 1/N of the short proof, N = 2^m−1; T is ⅓; A(m) is (2^(m−1)−1)/N = ½ − 1/(2N); Z(m,r) is 1 − 2^(m−1−r)/N; F is 1.
  - 1/N falls with m. ½ − 1/(2N) rises with m. 2^(m−1−r)/N = 2^(−1−r)·2^m/N, and 1 < 2^m/N ≤ 8/7, so 1 − 2^(m−1−r)/N rises with r, and for equal r with m. This is the order above, backwards.
  - The map |2x−1| sends these points as the successor does. Within blocks of equal points both reverse below ½ and keep the order above ½. So v = r p r and w = v⁻¹ in both.

| | 0329 | short proof |
|---|---|---|
| order of the points | a table of keys, each pair of groups compared | the order of fractions; monotony of one map gives all pairs at once |
| needs | whole numbers only | fractions, and that the cycles are disjoint |
| reflection r | yes (p rises, then falls) | no (v falls, then rises) |
| inverse | rebuilt from signs, then linked to p | taken directly; prefixes are intervals |
| result | also a program that needs no search for an inverse | existence |

On paper the short proof is much shorter. In Lean the gap is smaller, since most lines are bookkeeping that both need.

## Where the 155 modules go (my grouping, `count.py`)

| step | modules | lines | theorems |
|---|---|---|---|
| word is a permutation, inv = maj | 13 | 325 | 21 |
| points, sorting, ranks | 21 | 385 | 35 |
| cycles of the successor | 29 | 730 | 48 |
| successor rises, then falls | 27 | 518 | 37 |
| word = reflected inverse | 13 | 313 | 19 |
| first returns carried to the word | 18 | 317 | 21 |
| counting cycles by least elements | 26 | 385 | 30 |
| statement, end | 3 | 140 | 3 |
| used by nothing | 5 | 97 | 9 |

What could go:
- Not needed by `FullProof` at all: 7 modules, 140 lines: Orbit, OrbitConj, OrderDefs, OrderArithmetic, OrderZero and, from the fourth row, PointClass and ActualPointClass.
- PROPOSED: order the points backwards from the start, so that p falls and then rises. The reflection, with its two modules and the reflected labels, disappears.
- PROPOSED: state the cycle type as "m·(parts m) places have first return m". The 385 lines on least elements are then not needed. But `cycleType` as a list is the statement a reader expects, so I would keep them. They are general and can be used again.
- PROPOSED: one module per step. The splitting served a memory limit of 1 GiB, not the mathematics.
