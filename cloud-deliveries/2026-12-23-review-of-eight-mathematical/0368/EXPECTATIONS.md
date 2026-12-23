# Expectations, written before opening the proofs and programs

Time (clock, UTC): 2026-12-23T12:08:23Z

Known so far: only the file names and the task text.

1. A telescoping certificate proves a sum for all n only if three things hold: the termwise identity as an identity of
   rational functions, no pole of the certificate inside the range, and the right boundary terms.
   Expected gap: poles at k = n+1 (factor n+1-k), division by n+1, and the first value n = 0.
2. A run on one number n can show at most the sum at that n, unless the program expands polynomials.
   Expected gap: the text lets a "1" stand for the theorem for all n.
3. If polynomials are compared by coefficients: truncation of the tuple (length) or a degree bound may be missing.
   If compared at points: enough points for the degree?
4. The claimed right side: if the input carries both the claim and the certificate, a zero certificate or a zero
   multiplier may pass everything (0 = 0). Is the multiplier of the recurrence checked to be nonzero?
5. Subtraction stops at 0. Signs are therefore the first place for a false acceptance.
6. Wrong kinds: none compared with none, tuples in number places. Extra fields may be ignored.
7. Guards that no test input of the author notices.
8. Price formulas: exact ones must hold beyond the author's sizes; look at steps of the bit lengths.
