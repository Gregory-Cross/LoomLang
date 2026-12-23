# dot/0444: a hundred digits of five numbers

**Verdict: PASS WITH NITS.** All 20 stated values are right and the bounds hold. One condition stands only in the text: with scale S = 0 every program certifies the digits 0.

Statements are SOURCE (read or run by me) unless marked.

## The claim
- **The contributor's:** "five hundred-place outputs actually verified", with "mathematical inclusion proofs and exact digit floor checks" (REPORT.md, first lines).
- **Mine:** for sqrt 2, pi, ln 2, e and the golden ratio a program computes two integers l and h with l/S ≤ x ≤ h/S and shows that both ends have the same first 100 decimals. The proof of the bounds is on paper; the equality of the digits is computed.
- **Too large?** No. The report says truncated, not rounded, and says what was not run. **Known mathematics:** bisection, Machin's formula, the series of atanh and exp, interval arithmetic with outward rounding. **Nothing new.**

## The bounds by hand
Let S = 2^448. Each term t of a series becomes r = floor(S·t), so r ≤ S·t < r+1. A sum of i terms is therefore too low by less than i units.

**e.** Terms 1/k!. The first one that rounds to 0 has k! > S. ln(88!) = 309.2 gives 88! ≈ 2^446, and 89! ≈ 2^452.5. So the terms k = 0..88 count: i = 89.
The rest is below 1/S · (1 + 1/90 + 1/90² + …) < 2/S. So e lies in [l, l+89+2]/S. Width 91; the delivery has 91.

**pi** = 16 atan(1/5) − 4 atan(1/239).
- For 1/5 the terms m·5^m ≤ 2^448 are m = 1, 3, …, 189, since 189 gives 2^446.4 and 191 gives 2^451.1. That is 95 terms. For 1/239: m = 1, …, 55, that is 28 terms.
- Positive and negative terms are summed apart, each with its own upper end. The rest of an alternating series is smaller than its first left-out term, so below 1 unit in either direction. The program subtracts 1 below and adds 1 above. Width of each atan: number of terms + 2.
- The lower end of pi takes the upper end of atan(1/239), and the reverse. Width 16·97 + 4·30 = 1672; the delivery has 1672.

By the same count ln 2 has 2·(139+2) = 282. `second.py` checks the predicted width for all 20 values.

## Where a rounding could hide
1. **In a sum:** no. The widths above count every floor.
2. **In the last step to decimals:** no. floor(D·l/S) ≤ floor(D·x) ≤ floor(D·h/S), so equal ends leave no choice. If the ends differ, the answer is "undecided".
3. **In the reader's eye:** yes, a little. The digits are cut, not rounded. For pi (next digits 8214…) and the golden ratio (8475…) rounding to nearest would raise the 100th place by one.
4. **In the scale:** yes. Neither S nor D = 10^d is in the answer. With S = 0 every division is one by zero, both floors are 0 and the flag says "certified": the input ⟨0, 10^100, 0, 1⟩ "proves" sqrt 2 = 0, on the evaluator too (`attack.txt`). PROOFS.md does demand S > 0.
   - `words.patch` says this in the report. `scale-zero.patch` makes the program refuse it, for 3 more events (192 more work at 25 places); then all tables must be made again.

## Second source
`second.py` computes the digits by other formulas in integers: Chudnovsky's series for pi, three atanh terms (26, 4801, 8749) for ln 2, one fraction over m! for e, integer square roots at the decimal scale. mpmath is the third source. **20 values, no difference.** With one digit changed all 20 are reported.

## Wrong and right certificates
- 153,270 brackets for sqrt 2 and the golden ratio: scales up to 40, every pair of ends up to scale 12 and a grid above. None is wrongly certified, and no valid one is called invalid.
- 2,995 producer runs at scales that are no power of two: every interval holds its number, and no certified digit is wrong.
- **Right but not certified:** 1,293 tightest possible brackets at those small scales stay "undecided". That is honest: the scale is too coarse.

## Prices
- The table gives measured prices. The formula claims are only O(d³) work and O(d²) construction. INFERENCE: true for all d under the draft's prices, since there are O(d) steps on numbers of O(d) digits and one product or division costs O(d²).
- "About 52 times less work" to check a root than to find it is right at 100 places (51.9) and grows with d. It is no constant.
- The undecided price of `and`, `or`, `xor` does not enter: no program here uses them.
- Runs: see the 16 drawn starts in `../certs/draw.txt`. The runs at 50 and 200 places that the report calls NOT RUN are in `../certs/rest.txt`.
