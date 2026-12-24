# Why the evidence of A is enough

One page. The idea stood in [01-EXPECTED.md](../01-EXPECTED.md) before I opened the delivery; this text was written after I had seen the author's THEOREM.md. SOURCE for what Lean checked: `Shelf4/Inequalities/Math.lean` in the patch.

m rows in n unknowns. Row i says aᵢ·x ≤ bᵢ, aᵢ·x < bᵢ or aᵢ·x = bᵢ.

**A point.** Put it in. If the point is w/d with d > 0 and row i is stored as D·aᵢ, D·bᵢ with D > 0, then aᵢ·x ∘ bᵢ exactly if (D·aᵢ)·w ∘ d·(D·bᵢ), for each of ≤, <, =, because Dd > 0. d = 0 must be refused: with w = 0 every row ≤ or = would hold.

**None.** Let y be numbers with yᵢ ≥ 0 for each row with ≤ or <, Σ yᵢaᵢ = 0, and r = Σ yᵢbᵢ. Suppose x solves all rows. Then yᵢ(aᵢ·x) ≤ yᵢbᵢ for each i: for = whatever the sign of yᵢ, for ≤ and < since yᵢ ≥ 0. Adding up, 0 = (Σ yᵢaᵢ)·x ≤ r. So r < 0 is impossible. If moreover some row with < has yᵢ > 0, that one inequality is strict, so 0 < r, and r = 0 is impossible too. A row with < and yᵢ = 0 gives nothing. Only sums, products and order are used, so there is no solution in real numbers either.

**The best value.** Claim: v is the largest value of c·x. Evidence: a solution x₀ with c·x₀ = v, and k > 0 and y as above with Σ yᵢaᵢ = k·c and Σ yᵢbᵢ ≤ k·v. For each solution x: k·(c·x) = Σ yᵢ(aᵢ·x) ≤ k·v; divide by k. The multipliers alone give only a bound: from x < 1 follows x ≤ 1, and no x reaches 1. The delivery adds the row −c·x < −v and refutes it; that is the same evidence, k being the multiplier of the new row. k = 0 would refute the old rows alone, which the point x₀ excludes.

**Borders.** No unknowns: all sums on the left are 0, and the proofs hold as they stand. No rows: r = 0 and there is no row with <, so nothing is refuted, and every point solves. Then c·x has a largest value only for c = 0.

**There always is evidence** for one of the first two (T. S. Motzkin; with ≤ alone J. Farkas). Write each equation as two rows with ≤. Take the last unknown t. Rows with coefficient 0 stay. Each row with a coefficient p > 0 bounds t from above, each with −q < 0 from below; for each such pair keep q times the first plus p times the second, with < if one of the two has it. The new system lacks t. If it has a solution, then each lower bound for t is below each upper bound (≤, or < where one is strict), so there is a t between the highest lower and the lowest upper bound: the middle, or one more or less where one side has no bound. If it hasn't, then by induction some sum of its rows is impossible, and its rows are sums of the old ones with multipliers above 0. With no unknown left, a system without solution has a row 0 ≤ negative or 0 < v with v ≤ 0.

**And for the best value**, if x₀ reaches it: rows and −c·x < −v have no solution, so by the last paragraph there is y with a multiplier k for the new row. k > 0, since the old rows have the solution x₀. Fractions become whole numbers by a common denominator above 0, which changes no sign.

## The author's proof

THEOREM.md is **right, and the same idea**, with the strict case done properly: "a strict row with zero weight cannot contribute strictness". What it leaves out:

- That evidence always exists. It says so ("no completeness claim"), but it is what a visitor asks next.
- Its best value is joined from two runs by the reader. No theorem says that the two inputs belong to the same system and that the added row is the right one.
