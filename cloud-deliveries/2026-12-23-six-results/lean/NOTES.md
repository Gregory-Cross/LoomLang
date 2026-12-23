# The digit algorithms and their prices in Lean (dot/0416, dot/0420): PASS WITH NITS

I found no wrong theorem. For all sizes, the results and widths of the seven operations are proved, and so is a hand-placed count of
steps with its bound gamma. **Not proved: the whole price.** Two of its four parts, alpha and T, are only copied.
**One price differs from the evaluator:** a short division costs a+4 steps in the new row and 2(a+4) in the evaluator.

Words: a, b are the widths of the operands. A price is alpha + R + T + gamma: reading the operands, room for the result, working
space, steps. "The evaluator" is main with the seven operations.

## 1. The claim
- **Theirs** (SOURCE, 0420 REPORT.md:1): "counted digit schedules and their price bounds kernel-checked; one explicit near-SHR price/grouping gap, machine refinement open".
- **Mine:** for all canonical digit lists, seven functions on lists of bits return the right number within the room R. A counter that the
  author put into the same recursions equals gamma (and, or, xor, product, short and zero division) or is at most gamma (shifts, long division).
- **Is theirs larger?** A little, in "price bounds": only gamma and R are bounded. The body says so (REPORT.md:5 and its room section).
- **Known mathematics:** school multiplication by columns (product scanning, Comba), restoring binary division, Horner's rule for the
  amount, subtraction with borrow. Counting with a counter returned beside the result is the usual "tick" method. INFERENCE: nothing is
  new mathematically. New for Loom: gamma of all seven rows is tied to a run, for every size.

## 2. Replay (SOURCE, my own commands, Lean 4.8.0)
- All 13 right files compile (21 s). The 7 wrong files fail, each because `decide` finds the statement false.
- The 11 modules hold 779 constants: none unsafe, extern, opaque, `implemented_by` or an axiom. All theorems together use only propext,
  Classical.choice, Quot.sound. No sorry, native_decide, notation, macro or option in the text. The five files in both deliveries are equal.
- 83 and 232 theorems are printed, as they say (77 of them are in both).
- **My faults** (`faults.txt`) are in the definitions. Their wrong files test one small value each, and WrongCount420 only subtracts 1 from
  a finished count. Nine of my twelve are refused, by the general theorems. **The other three pass:** alpha := 0, T := 0 in
  and/or/xor/shifts, T := 0 in division.

## 3. What the main theorems say
| Theorem | In words | Judgement |
|---|---|---|
| `band_correct` ... `product_correct`, `euclidean` (0416) | the value is that of Nat's own operation; n = dq+r, r < d | not vacuous. `euclidean` needs d > 0 and canonical d |
| `boolean_price`, `left_price`, `right_price`, `product_count`, `div_count` (0416) | arithmetic with a formula such as R-c+1+c | **counts no algorithm.** 0416 says so itself; 0420 replaces them |
| `and_price`, `or_price`, `xor_price` (0420 Prices.lean:45-59) | the recorded visits number exactly R+1 | real. Canonical is more than needed: width ≥ 1 is enough (`and_wide`) |
| `left_price_quote` (:60) | shl: steps ≤ b+1+R, width ≤ R | real. For a ≥ 2 never reached, at least 1 too high (`shl_slack`) |
| `right_price_quote` (:65) | shr: 1 step if far, else ≤ b+R | real and reached. Canonical y is needed |
| `mul_price_quote` (:70) | exactly 2(ab+a+b) | real. A total width ≥ 1 is enough |
| `div_sized_price_quote` (:153) | long: steps ≤ 2B+2K(3B+1)+2b+3 | real. Reached by 2^a-1 over 2^(b-1): I ran all b ≤ a ≤ 24 |
| `div_short_price_quote` (:79) | exactly a+4 | the copy of a digits is counted; the 4 is a literal (DivCounted.lean:282) |
| `div_zero_price_quote` (:84) | exactly 1 | **true by definition**: the 1 is written in `zeroRun` (:283) |
| `bool_field`, `left_fields`, `right_fields` | one number up to the bound fits in p digits | no number of fields, so T is not proved |

- **Same algorithm for result and count: yes.** Each function returns both. For the product and long division a sizing pass and a clipped
  second pass are proved equal to the simple version.
- **Result, room and count never stand in one theorem.** They fit: I proved the joined statements (`Mine.lean`; proposed in `1-whole.patch`).
- **Hypotheses can be met**; examples are in `Mine.lean`. Without canonical y, shr and long division give wrong results (examples there).

## 4. What the counter doesn't see
- **Padding the divisor** (`load B y`, DivCounted.lean:187, 201) is computed and its count is dropped. Counted, it adds 2(b+1), and gamma
  would be exceeded where it is reached now. The evaluator makes no such copy (program.ml:3610), so its price is not in doubt.
- **The constants** 1 (zero), 4 (short) and 3 (long) are literals. REPORT.md:5 says "rather than independently assigned formulas".
- `leftRun` tests `value x=0` over all of x and counts one test only for width 1. Harmless: a canonical zero has width 1.
- **The open point on shr** (an extra zero test, 3 steps against 2 at x=1, y=0) concerns the C code. The evaluator's shr has no such test.

## 5. The prices against the evaluator (SOURCE, `prices.txt`)
411 of my own pairs, 7 operations: 2,877 runs, all with exit 0. Pairs: 0 to 8 all, borders, random to 60 digits, wide to 1,500 digits.

| Row | Quotes | alpha, R, T, gamma of Prices.lean |
|---|---:|---|
| and, or, xor | 1,233 | equal, with R+1. **Undecided:** with 2(max+1) all 1,233 differ |
| shr | 411 | equal |
| shl | 289 | equal. In 122 more the grant can't pay and the evaluator gives no price; Lean has no such case |
| product | 411 | R and gamma equal. **Lean has no alpha and T.** a+b and 8p are right: proposed row `mulReview` |
| long division | 256 | equal |
| **short division** | 130 | alpha, R, T equal. **gamma differs in all 130: Lean's new row a+4, evaluator 2(a+4)** (program.ml, `make Short`). Lean's `divShortOld` agrees in all |
| division by zero | 25 | equal |

- Every paid result equals Python's integers: 2,746 results. Every debit is the quoted work and the measured size (division by zero not compared).
- The Lean functions themselves, run on 356 pairs (2,390 rows): results, price rows, sizes and counts all agree with my Python.
- **The evaluator's own steps are fewer in places:** its second product pass stops at the last digit, and its division loads b-1 digits,
  not b+1. My own step count by its source never exceeds gamma (2,390 rows). So "exactly" is true of the Lean model, "at most" of the evaluator (INFERENCE).
- **The checker was seen to fail** with a wrong price, result and count and with the other and/or/xor price. With 2(a+4) all differences go away.

## 6. Proposed
1. `1-whole.patch` (Lean): the full product row, three joined theorems, a comment that alpha and T are copied. It applies, `Prices.lean`,
   `Faults420.lean` and `Axioms420.lean` compile, and 235 theorems are printed.
2. `2-text.patch` (REPORT.md): the same limits in the title and at two sentences, and the evaluator's price of a short division.
   Both change bound files, so the digests in OUTPUT_BINDINGS.json must be made again.
3. **For the owner, together with and/or/xor:** is a short division a+4 or 2(a+4)? The proof supports a+4 as exact for the counted steps. Both cover them.

## NOT RUN
The C code nat7.c, its table C-TABLE.md and the price pages 0293, 0389-R1, 0401: they were not in my material, so every sentence "as in
the C code" is unchecked. Their REPLAY.sh. Whether alpha and T are the right size. Grants one unit short. Left shifts beyond a grant of 10^5.

## To run again (LEAN 4.8.0; SRC = the Lean files; OK = folder for .olean files, compiled in the order of FILES in `faults.py`, then `LEAN_PATH=OK`)
`python3 -I grid.py grid.tsv` ; `GRID=grid.tsv OUT=lean.tsv LEAN Mine.lean` ; `python3 -I prices.py EVALUATOR grid.tsv lean.tsv [price|result|count|short|bool]` ;
`python3 -I faults.py LEAN SRC OK NEWDIR`. Each takes 5 to 25 s.
