# Why the evidence of A is enough

My page, written before I read the author's THEOREM.md and compared with it afterwards. INFERENCE from school algebra; the same statements are checked by Lean in `Shelf4/Linear/Math.lean` of the patch.

m equations in n unknowns, whole numbers: a(i,1)·x1 + … + a(i,n)·xn = b(i).

**A solution.** Given whole numbers w1 … wn and d > 0 with Σj a(i,j)·wj = d·b(i) for every i. Divide by d: xj = wj/d solves each equation. d > 0 is needed only as d ≠ 0. With d = 0 and w = 0 every equation would pass.

**None.** Given whole numbers y1 … ym with Σi yi·a(i,j) = 0 for every j, and r = Σi yi·b(i) ≠ 0. If x solved all equations, then

r = Σi yi·b(i) = Σi yi·Σj a(i,j)·xj = Σj (Σi yi·a(i,j))·xj = Σj 0·xj = 0.

Contradiction. Only sums, products and their order were used, so x can't be found in any field that contains the fractions, real or complex. Modulo p it can: r may be 0 there.

**One of the two exists** (often called Fredholm's alternative). By induction on n, for all right sides at once. Say b is *made* of columns if it is a sum of multiples of them.
n = 0: b is 0 everywhere, or b(i) ≠ 0 for some i; then take y = 1 at i, else 0.
n + 1: let c be the last column. If c is made of the first n, then b is made of all exactly if it is made of the first n, and a y for those n also gives 0 on c. If c isn't, there is u with 0 on the first n and u·c ≠ 0. Put b′ = b − (u·b / u·c)·c. If b′ is made of the first n, b is made of all. If not, take y for b′ and z = y − (y·c / u·c)·u: z gives 0 on the first n and on c, and z·b = y·b′ ≠ 0. Fractions become whole numbers by a common denominator.

**Empty cases.** No equation: everything solves, y is empty and r = 0, so no false no. No unknown: 0 = b(i), and the proof above covers it.

## The author's proof

SOURCE THEOREM.md. **Right, and the same idea**; it treats the empty cases correctly. What it leaves out:

- That one of the two always exists: it says this isn't needed, which is true for the answers, but it is what a visitor asks next.
- `d` for "none" is checked and plays no part. The common denominator `D` of the whole system is checked for being above 0 and plays no part either: the program can't know from which fractions the whole numbers came. Its page reads as if it did.
