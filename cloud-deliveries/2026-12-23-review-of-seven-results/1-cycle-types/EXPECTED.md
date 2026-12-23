# 0329: what I expect, written after reading only Construct.lean

Convention. A permutation p of {1..n} is the list w = [p(1),...,p(n)].

## What `Target` says (INFERENCE from Construct.lean, before opening any proof)
For every n > 0 and every list `parts` of positive integers with sum n, the explicit list `witness parts`
- has length n, no repetition, all entries in 1..n: it is a permutation;
- has `cycleType` equal to `parts` up to reordering (List.Perm keeps multiplicities, so repeated parts count);
- has `inversionNumber` = `majorIndex`.
This is the theorem, and more: the permutation is given by a program.

Special cases.
- n = 0 is excluded by `0 < n`. The omitted case is empty = empty and must follow by evaluation. I will prove it.
- `parts = []` with n > 0 is impossible since the sum is n. So the premise is not vacuous: [n] satisfies it for all n > 0.
- A part 0 is excluded by `IsPartition`. Without that premise the statement must be false ([0,1] has no cycle of length 0).
- `parts` need not be sorted. This makes the statement stronger, not weaker.

## Each definition agrees with the ordinary one, by hand
Let w be a permutation list of length n.
1. `value w i = w[i-1]?.getD 0`: for 1 <= i <= n the position exists, so the value is p(i), in 1..n.
   The default 0 is used only for i > n. (i = 0 gives p(1), by cut-off subtraction; it never occurs.)
   By induction `iter w k i` = p^k(i), in 1..n.
2. `isCycleRep w i`: i <= p^k(i) for all k < n. An orbit has at most n elements and k = 0..n-1 visits them all.
   So this holds exactly when i is the least element of its cycle: one representative per cycle.
3. `cycleLen w i`: the first k in 1..n with p^k(i) = i. The orbit length is such a k and is at most n,
   so the search never returns `none`; the default 0 is never used.
4. `cycleType` thus lists the cycle lengths, one per cycle, fixed points included as 1, in the order of the least elements.
5. `inversionNumber`: by induction, the number of pairs i < j with w_i > w_j (pairs with i = head, plus the rest).
6. `majorIndex`: `majScan none 0` meets w_(i+1) with counter i and previous value w_i. It adds i exactly if w_i > w_(i+1).
   So it is the sum of the 1-based descent positions. The first entry adds nothing.
`IsPermutation` : n distinct values in {1..n} are all of them.
The defaults (`getD 0`) could matter only for a list that is NOT a permutation, and the first conjunct excludes this.

## My own idea of the proof
- `intervalWord` appends, one at a time, a new maximum (bit false) or a new minimum (bit true).
  Appending at place j: a new maximum adds no inversion and no descent. A new minimum adds j-1 inversions and a descent
  at place j-1, which adds j-1 to the major index. Hence inv = maj for EVERY bit list, and the permutation property is clear.
- So only the cycle type is hard. In the last word the false places carry increasing values and the true places
  carry the lower values, decreasing. The inverse is decreasing and then increasing. The claim becomes:
  every cycle type occurs for a "V-shaped" permutation. I expect a proof that orders the points of the desired cycles
  by the `key` and shows that the successor map is monotone on each of the two blocks, where sorted rank is the relabelling.

## Checks and planted faults
A. Python: my transcription of the definitions against separately written ordinary ones, all permutations n <= 7.
   Faults: major index counted from 0; `<=` for inversions; representatives by k < n-1; search 1..n-1 in cycleLen;
   parts of size 1 dropped.
B. Lean evaluates the definitions on all permutations of small n; compare with Python.
C. Python witness for all partitions n <= 12: permutation, cycle type, inv = maj. Fault: one changed key sign.
D. Own build of all modules from the sources, own axiom check. Faults: a changed definition; a planted `sorry`.
E. Own restatement in Lean with independent definitions, derived from `Target`.
F. Text search and an environment walk for shortcuts (axioms, `unsafe`, `partial`, `extern`, `implemented_by`, macros).
