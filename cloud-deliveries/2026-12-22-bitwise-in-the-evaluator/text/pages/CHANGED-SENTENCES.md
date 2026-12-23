# The changed sentences of the evaluator pages

**PROPOSED.** No page is changed by this delivery. The old sentences are quoted from `docs/spec/evaluator/` at commit 9485e685. `changes.py` checks that each one stands there exactly once.

**Scope.** The new sentences are the rule of a4-pair. The old ones stay the rule of b8-pair and of the other trial profiles, whose kept records rely on them. No page is edited: the descriptors of E2 and E3 cite lines of WRONG-KIND, and the digests of these pages are recorded. Every sentence of a page holds for a4-pair too, except where this list gives another one. For every other profile, E1 to E3 included, the page holds as it stands.

**Not touched.** ADD, SUB, COMPARE and CASE speak of contents that are "already interned" only to say that the price does not depend on it. That stays true. Their record forms for a4-pair are in [EDITION.md](../EDITION.md). [CASES-DIVMOD-COMPARE](../../../../docs/spec/evaluator/CASES-DIVMOD-COMPARE.md) has only inputs, so no sentence of it changes. The answers of five of its starts do, see [DIVISION-PRICE.md](../division/DIVISION-PRICE.md), part 4. IMPORTS and the coverage pages tell the history of the earlier trials and stay.

## DIVMOD.md

**1.** Decision 3: the exact count.

- Old: Use α=a+b, result R, workspace T=b+1+8p, and work schedule γ=8a(b+1)+2R.
- New: Use α=a+b, result R, workspace T=b+1+8p, and with B=b+1 the work schedule γ=2B+2K(3B+1)+2b+3.

**2.** Decision 2.

- Old: The b=1 positive divisor is one.
- Stays, and is followed by: Every value formed by the event takes the next number of the run: the quotient, the remainder, then the tuple.

**3.** The schedule that the new price counts.

- Old: Bring a dividend digit x into a rolling remainder s with 0≤s<d.
- New: Load the first b−1 digits of the dividend into the rolling remainder s at once: as a number they are below 2^(b−1)≤d, so their quotient digits are zero. Then bring in each of the other K digits x, with 0≤s<d before it.

**4.** The same.

- Old: A pass clears the B-digit buffer, visits a rounds and measures or writes at most L low remainder positions.
- New: A pass sets the B digits of the buffer, the two highest to zero and the others to the first b−1 digits of the dividend, makes K rounds and visits the b low remainder positions.

**5.** The count is exact, not a bound.

- Old: Since B+a(3B+1) ≤ 4aB+1 and R≥L+4, each pass uses at most 4aB+R reference actions.
- New: So a pass has exactly B+K(3B+1)+b reference actions, reserved subtractions included, and the two passes with the three tuple cells have exactly γ.

**6.** Follows from the schedule.

- Old: With a proved O(p) digit/cursor step, the funded division arm uses O((a(b+1)+R)p) bit operations and a live output shape bounded by R plus T scratch.
- New: With a proved O(p) digit/cursor step, the funded division arm uses O((K(b+1)+R)p) bit operations and a live output shape bounded by R plus T scratch.

**7.** Decision 3.

- Old: Ds is the selected positive-division rate for both arms.
- New: The rate of the arm a≥b is the exact count of the page on the price of division. Ds stays the rate of the arm a<b.

**8.** Decision 1.

- Old: Any scheduled intervention follows its supplied stage, with the reservation, origins, committed pair and release recorded by the shared contract.
- Stays, and is followed by: The size pass and the emission of the arm a≥b each record the ranges dividend a−1..0, divisor b−1..0 of the compare sweeps and, if q>0, divisor 0..b−1 of the subtract sweeps. The arm a<b records dividend a−1..0 for its emission.

## DIVMOD-ZERO.md

**9.** Decision 2.

- Old: Attach the quotient slot to the admitted zero, the canonical zero identity the descriptor fixes, and preserve the reached divisor's producer separately.
- New: Attach the quotient slot to the standing constant zero, which the descriptor names and which exists even when no zero was admitted or formed. It is not a value of the run and takes no number. Preserve the reached divisor's producer separately.

**10.** Fault 2 of the review.

- Old: The obtained tags, the zero divisor classified by the identity route, and the validated widths a,b.
- New: The obtained tags, the divisor's zero mark, and the validated widths a,b.

**11.** The same.

- Old: No digit read, exact size pass or emission of a natural is required: the identity route classifies the zero divisor at quote.
- New: No digit read, exact size pass or emission of a natural is required: the zero mark in the divisor's header classifies it at quote.

**12.** The same.

- Old: M uses the descriptor-fixed canonical zero on the identity route.
- New: The quotient slot uses the standing constant zero. The divisor's own name plays no part.

## B8-RECORDS.md

**13.** A formed zero is value k, so its name cannot carry the test.

- Old: **PROPOSED · Divisor classification by identity.** For divmod, b≥2 certifies a positive divisor.
- New: **PROPOSED · Divisor classification by a mark.** For divmod, b≥2 certifies a positive divisor.

**14.** The same.

- Old: At b=1 the quote compares a bounded number of bits of the divisor's admitted identity encoding with the canonical zero identity that the descriptor fixes, which exists even when no zero node was admitted or built, and binds the equality or inequality evidence to the obtained divisor.
- New: At b=1 the quote reads the zero mark in the divisor's header, which was recorded when the divisor was admitted or formed, and binds it to the obtained divisor.

**15.** The same.

- Old: The comparison with the fixed identity establishes which is present.
- New: The mark establishes which is present.

**16.** The same.

- Old: The identity premise is scoped to the descriptor.
- New: The mark is part of the header, as the width is, and needs no name of the divisor.

**17.** Decisions 2 and 3.

- Old: The chosen trial readings are M by the canonical identity route, Za, Ds, V, Cw, O2, WK and the frozen observer.
- New: The chosen trial readings are the zero mark, Za, the exact count for a≥b, Ds for a<b, V, Cw, O2, WK and the frozen observer.

## SHIFT.md

**18.** A range needs a direction.

- Old: The row leaves their visit order open.
- New: It reads them from index b−1 down to 0.

**19.** Decision 1.

- Old: Bind the accesses that occur to slot 2 and the size phase with a directed bounded range or a checked reference to equivalent origin evidence.
- New: Bind the accesses that occur to slot 2 and the size phase with a directed bounded range.

**20.** Fault 7 of the review.

- Old: The provenance of c is *size pass*; on the header bypass it is *headers*, and the record says that the size pass never ran and gives it no credit.
- New: The provenance of c is *size pass*, shown by the line SizePass. On the header bypass there is no such line, and the quote has the member `header_size` with the basis `headers`, the construction 1 and `size_pass` `unreached`.

**21.** Fault 6.

- Old: The quote forms neither 2^b nor w, and the exact deficit stays the unevaluated row expression.
- New: The quote forms neither 2^b nor w, and the exact deficit stays the unevaluated row expression, bound in `work_certificate` to the row, the event, both operands and W. The record shows of the price only a, b and a+b.

**22.** Fault 6.

- Old: A left-shift endpoint a+2^(b−1) or a+2^b−1, and its image member, is kept as a tagged expression in (a,b,C): a+2^e+δ with e=b−1 and δ=0, or e=b and δ=−1.
- New: On a certified stop a left-shift endpoint a+2^(b−1) or a+2^b−1, and its image member if it is above 0, is written as 2^power+plus−minus: power b−1 and minus 0, or power b and minus 1, with plus a, and with C added to minus in the image. On every other stop it is a plain number.

**23.** Decision 1, fault 3.

- Old: Encode a pass's reads by ordered slot, phase and a bounded index range with direction, or a checked reference to equivalent origin evidence.
- New: Encode a pass's reads, of the size pass and of the emission, by ordered slot, phase and a bounded index range with direction.

## BITWISE.md

**24.** Decision 1, fault 3.

- Old: Encode a pass's reads by ordered slot, phase and a bounded index range with direction, or a checked reference to equivalent origin evidence.
- New: Encode a pass's reads, of the size pass and of the emission, by ordered slot, phase and a bounded index range with direction.

## MUL.md

**25.** Decision 1; the page gave no form.

- Old: Only the second scan fills the staged result.
- Stays, and is followed by: The first scan reads all digits of both operands and records the ranges 0..a−1 and 0..b−1. The second ends at column c−1 and records the ranges 0..min(a,c)−1 and 0..min(b,c)−1, which are the same unless a factor is 0.

## WRONG-KIND.md

**26.** E3 already prices every case; the row serves all seven.

- Old: This paired descriptor prices only obtained naturals, obtained tuples and the built-in `option.none` for this dispatch.
- New: This paired descriptor prices obtained naturals, tuples and cases for this dispatch. The same row serves division, both shifts, AND, OR and XOR.
