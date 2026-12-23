# The seven operations under the limit on live memory

Written at 2026-12-23T11:32:10Z (`date -u`), from the texts only, before any code or patch of an evaluator was opened.

Read: `text/EDITION.md` and `PROOFS.md` of draft A with `text-last-read.patch`; of draft B the third text of E4 (E4-a to E4-g), DIVISION-PRICE, CHANGED-SENTENCES; the two review reports. Words are those of L-a to L-f. Everything here is PROPOSED unless marked.

**Assumption.** a4-live is read as a3b-pair with the changes of E4-a (seven operations, their rows, names, digit ranges) and those of L-a. E4-c and L-a agree on the names of all formed values. Whether the *old* rows of a4-live also show digits as ranges is not said by either text; no number of the limit depends on it.

## 1. What follows from the limit's own principles

INFERENCE, for both rules (scope and last read):

1. **Growth is construction, for every natural row of the seven.** g = c. A division by zero has c = 3 and forms one tuple of two fields, cost 1+2. The other divisions have c = 3 + bits(q) + bits(r), which is the cost of the tuple plus the costs of its two parts. So the sentence "g is the sum of the costs of all values that the event forms" needs no exception.
2. **A division by y > 0 forms three values in one event:** q is value k, r is k+1, the tuple k+2 (parts before the value that has them, in slot order). Each counts by itself, q also when it is 0 (cost 1), r also when it equals x (a new value of cost bits(r)). Both formed also if q and r are equal: two values.
3. **Parts have no holder.** They are alive because the tuple is held. There is one new holder, the result. So "at most one more holder within one step" stands.
4. **When each dies.** The tuple dies when its last holder and the last value with it as a field are gone. A part dies when no holder and no living value has it. `get(divmod(x,y),1)`: at the Commit of get the result r has a holder, then the operands go: the tuple (3) and q (bits(q)) die together, r stays with bits(r). With index 0 the same with q and r exchanged. If the tuple is bound and read twice, nothing dies before the binding ends. V falls between events only, so the drop is first seen in the V of the next checked event.
5. **The zero of x ÷ 0 is standing.** Name `["canonical","natural-zero"]`, also if the pool has no zero. It takes no number, costs 0 and is always there, like a value of the document. Taken out by get it still costs 0. The *remainder* of x ÷ 0 is x itself, no new value: if x was formed, it stays alive through the tuple, counted once, under its old name. If x is a computed zero, the tuple has the standing zero and the formed zero.
6. **Every other zero is formed** and costs 1: 0·y, a shift of zero, a shift to nothing, x and y without common digits, x xor x.
7. **Operands are alive during the whole step**, the result beside them: at the check V has the operands (each value once, also if both are the same value), g has the result. Working space (T) is in no sum. See the question in part 5.
8. **Wrong kind:** result is the admitted none, c = 0, g = 0: no LiveCheck, no number.
9. **A certified stop of shl** is a refusal by W. No LiveCheck; L is not mentioned.

## 2. The seven, one by one

Let V be the sum at the quote. m = max(a,b).

| Operation | Alive before | Formed at the Commit, in order of names | g | After the operands have gone |
|---|---|---|---|---|
| mul | x, y | xy | bits(xy); 1 if a factor is 0 | xy |
| divmod, y = 0 | x, y | ⟨standing 0, x⟩ | 3 | the tuple and through it x; y goes |
| divmod, y > 0, a < b | x, y | q = 0, r = x as a new number, ⟨q,r⟩ | a+4 | the three; x and y go |
| divmod, y > 0, a ≥ b | x, y | q, r, ⟨q,r⟩ | 3+bits(q)+bits(r) | the three; x and y go |
| shl | x, y | x·2^y | a+y; 1 if x = 0 | the result |
| shr | x, y | ⌊x/2^y⌋ | max(1, a−y) | the result |
| and, or, xor | x, y | the digit-wise result | its bits | the result |
| any, wrong kind | both | nothing | 0, unchecked | the none, cost 0 |

"Go" means: lose this holder. A value stays alive if something else has it.

**Phases.** LiveCheck comes last before FullHold.

| Row | If it commits | Refused by L after | holds_reached = holds_released |
|---|---|---|---|
| mul, divmod with y>0 and a≥b, shl, shr near, and, or, xor | Quote, WorkCheck, WorkHold, SizePass, LiveCheck, FullHold, Stage, Commit | LiveCheck, Release of [w,0] | [[w,0]] |
| shr far, b > bits(a) | the same without SizePass | the same | [[w,0]] |
| divmod with y = 0, or y>0 and a<b | Quote, PairCheck, LiveCheck, FullHold, Stage, Commit | LiveCheck | [] |
| wrong kind | Quote, WorkCheck, FullHold, Stage, Commit | never | – |

A refusal by C at a sized row writes ConstructionCheck and Release and no LiveCheck. After a refusal by L `requested` is [w,c] in numbers and `deficits` [0,0].

**A limit of the build** (longest result that a build forms) is met after LiveCheck, FullHold and the stop at "hold", before Stage. So a refusal by W, C or L and a stop at "hold" win over it. The run is incomplete and gives no value of `largest_alive`.

**Smallest numbers, by hand.** Entry room of `main(x) = get(divmod(12, 5), 1)` : the tree get(divmod(literal, literal), literal) has r = max(1, 0+max(1, 0+1, 1+1), 1+1) = 2, room 1+1+2 = 4. Division 12 ÷ 5: q = 2, r = 2, g = 3+2+2 = 7, V = 0, R = 4: needs L = 11. With one more `+ 0` around it, V at that add is 2, not 7.

## 3. Lines to add to the text of the limit

**L-a**, instead of "Read it as a3b-pair … with exactly these changes": "Read it as a4-pair in E4-a to E4-e with exactly these changes". Instead of "All 25 rows keep their price": "All 41 rows keep their price". Add to 2: "The quotient, the remainder and the tuple of a division by a positive number take the next three numbers in this order. The zero in ⟨0, x⟩ of a division by zero is the standing zero with the name `["canonical","natural-zero"]`, also if the pool has no zero, and takes no number."

**L-b**, add to the paragraph on an event: "A division by a positive number has one result, the tuple; the quotient and the remainder stand in it. A `get` that takes one of them out holds that one before the tuple goes; then the tuple and the other part end, if nothing else has them. The remainder of a division by zero is the dividend itself."
In the variant's table, the row of children: "a child of a call, tuple, case, length, get or any of the ten prims".

**L-c**, instead of "No row of a3b-pair does that": "The divisions by a positive number do that: 3 for the tuple, bits(q) and bits(r) for the parts." Add to the values that count nothing: "the standing zero of a division by zero". In the table of r(e), last row: "(call, tuple, case, prim with any of the ten operations, length, get)". In the table of growth, first row: "add, sub, mul, shl, shr, and, or, xor of two naturals; divmod of two naturals, also by zero; compare of two naturals; length of a tuple; tuple; case".

**L-d**, table: add to the row of tuple and case "division by zero, division with a < b"; to the row of add and sub "mul, division with y > 0 and a ≥ b, shl, shr, and, or, xor"; and "A right shift with b > bits(a) has no SizePass; LiveCheck follows WorkHold." Add below: "A certified stop of `shl` is a refusal by W and has no LiveCheck. Where a refusal by C writes ConstructionCheck, no LiveCheck follows. A limit of the build on the length of a result is looked at after FullHold and after a stop at 'hold'."

**L-e** 2, last sentence: "[[w,0]] for add, sub, mul, division with y > 0 and a ≥ b, shl, shr, and, or, xor, else []".

**L-f, Forms:** "`["prim",op,[left,right]]` with op add, sub, compare, mul, divmod, shl, shr, and, or, xor. For a shift, left is the number and right the amount; for divmod, left is the dividend." **Refused before entry:** "… except the child that both positions of one prim name …; an analysis that is an operand of a prim, length or get …".
**L-f, Prices**, with a, b, m as there, and U = 2^b−1, B = b+1, K = a−b+1, λ = 2^(b−1), but λ = 0 if b = 1:

| Event, two naturals x and y | p | W | C | Result |
|---|---|---|---|---|
| mul | bits(2(a+b+2)) | a+b + (a+b) + 8p + 2(ab+a+b) | bits(xy) | xy |
| divmod, y = 0 | – | a+b+4 | 3 | ⟨0, x⟩ |
| divmod, y > 0, a < b | bits(2(a+b+2)) | a+b + 3(a+4) + 8p | a+4 | ⟨0, x⟩, both numbers new |
| divmod, y > 0, a ≥ b | bits(2(a+b+2)) | a+b + (a+4) + (b+1+8p) + 2B+2K(3B+1)+2b+3 | 3+bits(q)+bits(r) | ⟨q, r⟩, x = yq+r, 0 ≤ r < y |
| shl | bits(2(a+U+2)) | a+b + 2(a+U) + 4p + b+1 | a+y, or 1 if x = 0 | x·2^y |
| shr, b ≤ bits(a), R = max(1, a−λ) | bits(2(a+2)) | a+b + 2R + 4p + b | max(1, a−y) | ⌊x/2^y⌋ |
| shr, b > bits(a) | bits(2(a+2)) | a+b + 2 + 4p | 1 | 0 |
| and; or, xor. R = min(a,b); R = m | bits(2(a+b+2)) | a+b + R + 4p + 2(m+1) | bits of the result | digit by digit |

and in the row of the other kinds: "add, sub, compare, get, length and the seven on other kinds". Here bits(a) is the width of the number a, itself a width.

## 4. The proofs

INFERENCE. No claim falls. Steps to change:

- **0:** nothing. It already speaks of "the new values, all of them the result or in it". Add to the values that count 0: the standing zero.
- **1(b):** nothing; it is gathered by event for this reason.
- **1(c), "every formation pays at least as much work as construction":** needs its new rows. Each sized row has w ≥ R ≥ c: mul bits(xy) ≤ a+b; division 3+bits(q)+bits(r) ≤ 3+K+b = a+4; shl a+y ≤ a+U, and 1 ≤ a+U; shr max(1,a−y) ≤ max(1,a−λ), as y ≥ λ; and ≤ min; or, xor ≤ m. Division with a < b: c = a+4 = R. By zero: 3 < a+b+4. The bound counts events and not values, so three values in one event cost nothing extra.
- **1(c), "each open activation pays 1":** unchanged, no new row opens one.
- **4, one more holder within one step:** unchanged by point 3 above; q and r are put straight into slots that g counts. The room formula has two operands waiting at most, as for add.
- **6 (last read):** the seven are "operations with children e₁, e₂"; the induction case holds word for word.
- **7:** unchanged.
- **3, corollary:** say "a run that meets no limit of the build".

## 5. Open

1. Owner: the working space of a division is b+1+8p digits, that of the others at most 8p. A does not count it, as for add now. For add that is a logarithm; for a division it is as long as the divisor, and a divisor from the document counts 0 in V. So the store that a build needs is A plus one T, the T of the running event. PROPOSED: say so in L-d under "What a build may do", keep A.
2. Whether old rows of a4-live show ranges (see Assumption).
3. The longest result of a build belongs to no text of the limit.
