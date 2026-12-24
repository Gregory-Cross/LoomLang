# Eight measured writing rules

Each sentence is scoped to the measured workloads, not a theorem of
globally optimal Loom syntax (A4 is unchanged old source on E4).

1. If a remainder or base-digit loop subtracts a divisor many times, then obtain divmod once (digits10, gcd); counterexample known quotient1: at x9,y8 the table charges sub42/1 vs divmod85/5 before reads/calls, so use the cheaper sufficient operation under that premise.
2. If modular powering repeats a product at each exponent step, then halve the exponent and square the base (powmod n32 16898/1236→1949/132); no counterexample within this grid, but exponent1 needs no squaring.
3. If square root is tiny, then subtract consecutive odd numbers before paying for a binary search (sqrt n4–16); counterexample n32 binary search wins 6584/677→5396/457.
4. If the caller needs dense popcount, then prefer tuple accumulation over shrinking one-bit shifts, or measure grouping with ready masks (ones, readerones); counterexample n16 grouped W1600 beats tuple1799 but raises C132→188, so W/C objectives differ.
5. If the set is small and known or already indexed, then compare the fixed members or direct-index its bitmap before paying for packed arithmetic (membership and readermember); counterexample late scan n32 W2024 versus packed137, but early scan85 versus packed204.
6. If an already packed row needs a bit test/update or parity, then shift/mask or XOR-fold rather than reconstructing every bit (testset, parity); counterexample parity n32 C322 versus tuple288 and caller packing cost unmeasured.
7. If the binary list length and most-significant-first encoding are fixed, then compare the packed naturals directly (lex); counterexample unequal-length [1] and [0,1] both pack to1 but are different lists.
8. If ordinary list reversal or maximum needs no new numerical primitive, then keep the clear old tail fold (reverse, max); counterexample to treating all list loops alike is dot product, where native multiplication cuts the bill roughly half.

None implies that converting an existing representation or generating
masks is free; that is a different computation and must be charged.
