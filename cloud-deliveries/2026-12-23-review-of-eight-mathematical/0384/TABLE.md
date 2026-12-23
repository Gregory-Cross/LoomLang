# The thirty rows, one by one

Notation as in CATALOGUE.md: q(e) = price of e where it stands, r = (1,0), Δ = old − new. SOURCE: prices of the examples from the reference evaluator (`examples.log`), instances from `rules.log`. INFERENCE: the proofs.

**Two words that the preamble needs.** (1) *Total* must mean: gives a value. A run in which no rule fits also ends, and then row 2, 5, 7, 8, 14–17, 20–22, 25–27 turn a failure into a value. Smallest: `let o = f(0) in 0` with the only rule f(option.1(v)) = v. Old: failure, 3/0. New: 0, 2/0. (2) *B14 after the change*: rows 1, 4, 6, 7, 8, 26 can put a case_of straight into an operand of prim, length or get. The new text is then refused. The preamble says it, five of these six rows don't.

**Lemma used for each row.** Prices and choices depend on values only, never on where a value came from. So if old and new part give the same value in the same environment, everything outside the part costs the same, and Δ is the difference of the two parts. Lets and case_of cost nothing. Pure total parts may be computed in another order.

| # | Verdict | Proof in a line, or the smallest breaking example | Correction |
|---|---|---|---|
| 1 | holds as written | The one read is saved. Trap: `add(let o = A in o, 1)` with A a case_of returns 3 for 33/2; `add(A, 1)` is refused | say B14 in the row |
| 2 | holds as written | e runs once and is not read; total = gives a value | – |
| 3 | holds as written | the let reads y once; each read of x costs what a read of y costs, also for no read | – |
| 4 | holds as written | call and read saved. B14 trap: `add(id(A), 1)` 34/2, then refused | say B14 in the row |
| 5 | holds as written | both texts read one literal | – |
| 6 | holds as written | the arguments run in the same order, only the call goes. B14 trap when f's body is a case_of and f(…) an operand | say B14 in the row |
| 7 | **holds with a stated extra condition** | f(p) = case_of option.0(⟨⟩) {1: p; else 5}, f(compare(0,0)): 30/2 → 3/0, saves 27/2, the row says 2/0. f(p) = add(s,s), s one read of p, f(add(0,0)): 54/2 → 77/3, saves **−23/−1**, the row says 2/0 | the parameter is *read* exactly once on the run; otherwise row 8 |
| 8 | holds as written | q + 1 + k against k·q; also k = 0 (29/2 → 2/0 with q = 26/2). k counts reads on the run. Can raise construction: f(p) = ⟨p,p⟩, f(⟨⟩): 10/4 → 8/5 | – |
| 9 | holds as written | q + q against q + 2. A loss if q has work 1, even at 2 | – |
| 10 | holds as written | kq against q + k | – |
| 11 | holds as written | x + 0 = x; literal and addition saved. Without "natural": x = ⟨⟩ gives none, not ⟨⟩ | – |
| 12 | holds as written | the same; the literal has no effect on the order | – |
| 13 | holds as written | x − 0 = x | – |
| 14 | holds as written | Numbers only. "Identical expressions" are enough for *equal*, not for *number*: x = ⟨⟩ gives none (6/0), new 0 (2/0) | clearer: "x a total number, written twice" |
| 15 | holds as written | 0 ∸ x = 0; the literal 0 stays | – |
| 16 | holds as written | (x + y) ∸ y = x | – |
| 17 | holds as written | x ≥ y gives (x − y) + y = x | – |
| 18 | holds as written, often **not a saving** | both sides are max(x − y − z, 0); order x, y, z is kept. 0,0,0: Δ = −1/0. 2,0,0: 3/1. 8,1,2: −1/1. 8,2,6: 2/**−1** | – |
| 19 | holds as written, often **not a saving** | associativity. 1,1,0: 4/1. Up to 60 bits no case with less work and more construction | – |
| 20 | holds as written | numbers x ≤ y: 0 | – |
| 21 | holds as written | numbers: order.1 | – |
| 22 | holds as written | numbers: the order is known | – |
| 23 | **holds with a stated extra condition** | value right for all kinds, saving only for numbers. Three tests of compare(x,0), x = ⟨⟩: 23/4 → 16/4, saves 7/0, the row says **49/4** | "natural"; other kinds: 2(q(x)+q(y)+(h(x)+h(y)+1, 0)) − 3r |
| 24 | holds as written, never a saving | one more read. Trap: a subject of another choice runs no arm: `case_of x option {0: …compare(0,0)…; 1: …compare(0,0)…}` at x = 0 costs 2/0, new 28/2 | name this path in the row |
| 25 | holds as written | fields, tuple and length go, one literal comes; also j = 0 | – |
| 26 | holds as written | the literal index costs r, the get 2 + bits(i): both are in the row | – |
| 27 | holds as written | the literal costs 1, the get h(tuple) + h(i) + 1 = 2 + bits(i), the new literal 1 | – |
| 28 | holds as written | the payload is bound for nothing in both texts, so it may be read 0, 1 or more times: x = 7, 0 reads 8/2 → 3/0, 2 reads 18/5 → 13/3 | – |
| 29 | **holds with a stated extra condition** | access on a branch not taken: 8/2 → 5/0, saves 3/2, the row says 7/2. If f itself is changed, its other callers are refused (argument count) | access reached once *on the run* and i < j; reached m times: T(v) + m(r + G(i)); keep f for other callers |
| 30 | **formula false for the usual loop** | loop(n,a,s) = if n = 0 then s else loop(n−1, a, s + e(a)) with q(e) = 8/2. 1 turn: 118/8 → 120/8, Δ = −2/0, the row says −1/0. 2 turns: 4/2, the row says 5/2. With q(e) = 4/0 and 2 turns: 199/10 → 199/10, no saving, the row says 1/0. Argument add(x,0) bound first, 2 turns: 3/2, the row says 5/2 | Δ = (n−1)q(e) − (n + J + x)r; J = jumps made, x = arguments that e needs and that are not names or literals. The row's formula is the case J = n − 1, x = 0: every turn computes e, the last one too |

Counts: 26 hold as written (among them 24, never a saving, and 8–10, 18, 19, saving only under an inequality), 3 need an extra condition (7, 23, 29), 1 has a false formula (30). No row changes a value under its condition.

**Always less work under the condition** (INFERENCE from the formulas): 1–7, 11–17, 20–23, 25–29, with the corrections. **Less work and more construction at once**: 8 (only when e has work 1 or 2 and builds an empty tuple, since k ≥ 2 needs W(e) < (k+1)/(k−1)) and 18. Not 9, 10, 30 (they compute e less often), not 24. For 19 none among all widths up to 60; no proof for all widths.

**The same grants** (a theorem, INFERENCE). A step is paid if and only if both totals after it stay within the grant, and no price is negative. So a run that returns with totals (W,C) returns under a grant (w,c) if and only if w ≥ W and c ≥ C; the smallest grant is (W,C). Hence: if ΔW ≥ 0 and ΔC ≥ 0, the new text returns under every grant under which the old one returns. If one of them is negative, the new text stops under the smallest grant of the old one. Checked on all 36,000 instances, 720 of them in the reference. Example: 8,2,6 in row 18 returns 0 under 81/4, the new text stops for construction. Nothing is said about where a stop comes: under a grant too small for both, the two runs may stop at different places and on different axes.
