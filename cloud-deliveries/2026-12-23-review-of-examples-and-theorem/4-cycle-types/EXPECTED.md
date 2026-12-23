# Expected answers, reader 4 (results 0318, 0324)
Written Wed Dec 23 07:03:40 UTC 2026 after reading the task and the two REPORT.md files only.

Statement: for each n >= 1 and each partition of n there is a permutation w of 1..n with that cycle type and inv(w) = maj(w), maj = sum of i with w(i) > w(i+1).

1. The theorem: expected TRUE. My own reason, before opening any proof:
   (a) if each prefix of w is a set of consecutive values, each new letter at place j is a new maximum (adds 0 to inv and to maj) or a new minimum (adds j-1 to both), so inv = maj;
   (b) these w are the inverses of the "decreasing, then increasing" permutations;
   (c) those have every cycle type: take finite sets of periodic points of the tent map x -> 1-|1-2x|, thicken each point to several copies, in reversed order where the map decreases. An orbit with an even number of points on the decreasing side gives m equal cycles.
   k = 1: the point 0; k = 2: the point 2/3 with 2m copies; k >= 3: the orbit of 2/(2^k-1). So a proof of half a page needs neither Thibon nor a table. To be tested by program.
2. Thibon: generating function prod ((1+p_k)/(1-p_k))^{c_k}, c_k = (1/2k) sum over odd d | k of mu(d) 2^{k/d}. Expected values c = 1,1,1,2,3,5,9,16. Risk: the constant term and a factor 2 (for n = 1 the coefficient of p_1 is 2, but there is one permutation). Positivity: true, because c_k >= 1 for all k.
3. Certificate of 0318: probably right. Risks: a gap between "the count formula" and real permutations; the last cycle of an operation must contain the extreme labels; parity cases; fixed points.
4. Certificate of 0324 (original): probably right; 30 rows.
5. Lean: Target should say the theorem; finite files prove facts about lists of integers only. Risk: a boolean check that is weaker than the reader would think; no link to permutations.

Checks and pass criteria
- Thibon coefficient test for n <= 8: equality for every partition. Fault: c_4 replaced by 1 must fail.
- Own construction for all partitions of n <= 20: type and inv = maj right. Fault: no reversal must fail.
- Layer identity: exact equality on random and exhaustive inner words of several sizes. Fault: one map constant changed must fail.
- 0318 graph: all roots, 197 edges, goals, and all partitions of n <= 14 reached. Faults: removed state, changed edge, wrong constant, each must be refused.
- 0324 graph: same as far as the data permits.
- Lean definitions translated literally, compared for all permutations of n <= 6: 0 differences. Fault: 0-based maj must differ.
- Lean compile if the release can be downloaded: exit 0, axiom lists, no sorry / native_decide.
