# Program 17: the statements that I'd want

Written after reading the report of 0609, before opening any of its Lean files. (The report's prose I had seen; no definition and no theorem as Lean writes it.)

Words that I define myself, from numbers and lists alone, with no word of the delivery:

- *digit i of a*: `a / 2^i % 2`.
- *right question*: ⟨n, rows, kind, w⟩, all natural numbers, every row below 2^(n+1), kind 0 with w < 2^n, or kind 1 with w < 2^m, m the number of rows.
- *x solves row r*: the sum over i < n of (digit i of r)·(digit i of x), modulo 2, is digit n of r.
- *w picks 0 = 1*: for every i < n the number of rows j with digit j of w = 1 and digit i of row j = 1 is even, and for i = n it is odd.

Then:

1. **Yes 0, both ways.** For every value v: some run on v ends in `linear.0(⟨⟩)` **if and only if** v is a right question of kind 0 and w solves every row. The run may have any allowance and any schedule for "only if", and there is one without schedule for "if".
2. **Yes 1, both ways.** The same with `linear.1(⟨⟩)`, kind 1 and "w picks 0 = 1".
3. **What yes 1 says.** If w picks 0 = 1, no x < 2^n solves every row.
4. **The missing converse.** If the rows are below 2^(n+1) and no x < 2^n solves them all, there is a w < 2^m that picks 0 = 1. So "no solution" always has a certificate, and by 2 it gets its yes.
5. **The no.** On a right question the answer is a yes or `truth.0(⟨⟩)`, nothing else.
6. **The allowance.** A formula F(n, m, b) in elementary arithmetic, b with n ≤ 2^b, so that for every right question every allowance k ≥ F, in both parts, gives a run that returns, and all runs with k and no schedule are this one.
7. **The counterexample.** For one written-out right question, with the earlier formula 10·k and 4·k, k = (m + 1)(b + 2)(n + 40): a run with this allowance, and no run with it returns an answer. "Some bound is violated" isn't enough: the run itself must stop.
8. For 7 the b must be the least with 2^b ≥ n. For n = 1 that is 0.

What would be too weak: 1 or 2 for "some allowance" that is hidden in the premise; 4 with a w that isn't bounded; 6 only for questions that get a yes; 7 as a statement about a sum of prices without a run.
