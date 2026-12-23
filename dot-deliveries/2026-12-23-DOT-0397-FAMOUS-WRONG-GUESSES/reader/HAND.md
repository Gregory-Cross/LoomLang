# Card 0397 — independent hand refutations
No author's delivery or program read; I used the task's stated two mathematical claims/witnesses. The historical attribution, formulation and date (including whether the Erdős–Graham–Spencer hypothesis allows repeated denominators and how strict the threshold is) require the author's independent opened-source verification. This hand evidence confirms the mathematical statements below, not the history, installed checker, or cost. SOURCE: card 0397 asks for finite refutations and proper example domains; concrete witnesses and formulation supplied in the coordinator assignment. INFERENCE: exact arithmetic/proofs below.

## 1. Fermat numbers all prime
The proposed universal claim is: for every nonnegative integer m, F_m=2^(2^m)+1 is prime. Take m=5, a natural in the domain; 2^5=32; 2^16=65536, and 65536²=4294967296. Thus F_5=4294967297.

Use a=641 and b=6700417. Both are natural and strictly between 1 and F_5. Check by repeated doubling: 6700417×8=53603336; times 8 again=428826688; hence times 640=4288266880. Add 6700417: 4294967297 exactly. A composite natural is certified by a proper factorization; no primality proof for factors needed. This one m disproves the universal primality statement.

Near miss: (m,a,b)=(5,641,6700416). Both factors remain proper natural candidates, but product is F_5−641=4294966656, so this certificate does not refute the conjecture (it is not a factorization of the target number). Separate false-certificate control: (5,1,F_5) has correct product but no proper factors; reject as an improper factor witness. m<0 would be outside the statement; m=5 itself is valid. An implementation must check both the exponent domain and factor bounds/product, not merely check equality.

## 2. Reciprocal partition threshold
Proposed universal claim: for every positive integer n and finite sorted list of positive integer denominators d_i (repetition allowed), if the sum of reciprocals is below n−1/30 then the indexed terms can be partitioned into n groups, each with reciprocal sum at most 1. At n=2, take ten terms [2,3,3,4,11,11,11,11,11,11]. All are positive, nondecreasing, and repeated positions have independent multiplicity. The least common denominator 132=4×3×11 makes exact integer weights 66,44,44,33, and six 12s. Total 66+88+33+72=259, so sum=259/132. Threshold 59/30, and 259×30=7770 < 59×132=7788. Equivalently difference is 1/220, strictly positive. Thus example meets even strict threshold.

A partition into two groups each ≤1 corresponds to a subset whose weight lies in inclusive [259−132,132]=[127,132], since its complement has total 259 minus that subset. Includes empty subsets as cases. For any subset its weight has form 66a+44b+33c+12k where a,c∈{0,1}, b∈{0,1,2}, k∈{0,…,6}. Exhaust the twelve possible base values B=66a+44b+33c:

- B=0,33,44 cannot reach 127 even with k=6 (upper 72,105,116).
- B=143,154,187 exceed 132 even at k=0.
- For all remaining bases the reachable neighboring sums around the target are:

| B | greatest under 127 | smallest above 132 |
|--:|--:|--:|
|66|126 (k5)|138 (k6)|
|77|125 (k4)|137 (k5)|
|88|124 (k3)|136 (k4)|
|99|123 (k2)|135 (k3)|
|110|122 (k1)|134 (k2)|
|121|121 (k0)|133 (k1)|

Because consecutive attainable weights from a base differ by 12, and none lie in [127,132], no subset meets both group capacities. This rejects every partition, not merely greedy packings. Therefore the witness refutes the stated universal claim on its exact domain.

Near miss that still satisfies the hypothesis: replace one 11 by 12, keeping sorted list [2,3,3,4,11,11,11,11,11,12]. The scale stays 132; last weight11 replaces12, total258<259 and still below threshold. Construct a partition: group A denominators [2,11,11,11,11,11], weight66+60=126≤132; group B [3,3,4,12], weight44+44+33+11=132 exactly. So valid example, not a refutation. A threshold-invalid near miss: replace one 11 by 10 (sorted): reciprocal total rises by 1/110, exceeding 59/30 by 1/220, so it fails the hypothesis, regardless of later packing test. A repeated-denominator membership checker must not collapse multiplicities or use strict group capacity <1 (the near miss's group B attains 1 exactly).

## Frozen model checks
Before executing plain exact Python model, expect correct Fermat product and off-by-641 miss, all 12 base cases as above, no feasible subset among 2^10=1024 indexed subsets of first list, at least one feasible subset of the changed list, and strict threshold failure for the 10 replacement. This tests our hand derivation only, not the author program, history, reference tariff or compiled path. Child cap 1 GiB; tiny finite calculation. NOT RUN: actual Loom checkers or historical source verification by this reader.
