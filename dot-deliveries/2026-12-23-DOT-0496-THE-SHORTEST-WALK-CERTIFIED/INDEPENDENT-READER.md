# Independent statement reader — 0496

**Disposition: PASS for the mathematical statement; conditional for the Shelf finite-result link.** This assessment uses only the final statement supplied for independent reading. No implementation or other documents inspected.

Let `other` be an arbitrary finite valid directed edge-list walk from s to t in the same directed multigraph G. Write its vertices in order as `v_0=s,...,v_n=t`, and its edges as `e_i : v_(i-1) -> v_i` with signed weights `w_i`. The walk need not be simple. By forward closure and S(s), induction over its edges gives S(v_i) for every i. By backward closure and T(t), reverse induction gives T(v_i) for every i. In particular, each *individual edge of this walk*, including whichever parallel edge was selected, has both endpoints in S∩T. The assumed inequality therefore holds for each i:

```
P(v_i)-P(v_(i-1)) <= w_i.
```

Addition in the usual ordered additive group of signed weights/potentials gives

```
P(t)-P(s) = sum_i (P(v_i)-P(v_(i-1))) <= sum_i w_i = cost(other).
```

The certified walk es has cost exactly P(t)-P(s), hence cost(es) <= cost(other). All statements apply to the same graph with weights on the actual edges, not merely the ordered vertex pairs. No minimum existence theorem or negative-cycle exclusion assumption is needed; es itself attains the lower bound. Graph finiteness is stronger than necessary for this inequality on finite walks.

**Adversarial readings tested.** An isolated negative cycle outside S∩T is harmless: no s-to-t walk can use it. A reachable negative cycle on an s-to-t walk cannot satisfy the potential inequalities there (sum its inequalities to obtain 0 <= its negative cost), so does not break the implication. Self-loops and repeated edges obey the same inequalities every time used. An empty walk is permitted only when s=t; all sums are then zero. Parallel edges are safe because the statement quantifies over every edge, including a cheaper parallel edge that the certified walk did not take. A shorter or lower-cost valid competitor contradicts the telescoping inequality; no counterexample satisfies the written premises.

**Operational link not established by this statement.** A finite result produced by a named helper is not itself evidence that the theorem's premises hold. To apply the lemma to Shelf, independently establish that its relevant successful return, in the same graph and with the same endpoint/weight conventions and exact arithmetic, entails S(s), T(t), closure over all actual edges, the potential inequalities on S∩T, validity of the returned ordered edge list, and its summed-cost equality to the potential difference. Do not infer any of these from the return tag alone. The lemma neither establishes those helper-return implications nor says anything about noPath or negative-result branches. This is a paper reader disposition, not a kernel-checked or operational test.
