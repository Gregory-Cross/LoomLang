# Doubts, readings taken, page findings and keys

Lines are those of the c12 page unless another is named. **No finding makes a record byte of c1, c2 or c12 undecided.** Both programs came to the same bytes from separate readings.

## A. Findings on the changed pages

1. **should · c2, c12, EDITION 101 · wrong.** "So none of the seven computes a digit twice." The next sentence contradicts it: for `and`, `or`, `xor` the size pass goes down to place c−1 and the emission up to c−1, "together R+1 steps". Digit c−1 is worked out twice. Proposed: "So no product and no division computes a digit twice."
2. **should · c2, c12, EDITION 123 · wrong for `mul`.** "The digits that a size pass has kept go with it: its line shows the widths, and no digit of the result." By MEMBERS only the SizePass of `divmod.funded` has `widths`; that of `mul` has `construction` alone. The sentence before also covers events that never reached a size pass, and those show neither. Proposed: "Its line shows from the size pass only c, and for a division the two widths, and no digit of the result."
3. **should · c2, c12, EDITION 176 · two readings.** A build "may compute them anew in the emission", but the result "must not depend on digits outside the ranges", and the emission's ranges are now `[]`. Reading taken: the ranges of the whole event count, so a build may read the operands again. No record byte depends on it. Proposed: "outside the ranges of its row, size pass and emission together". Line 158 has the same gap: it foresees a build that reads fewer digits than written, not one that reads more.
4. **should · c2, c12, EDITION 226 · which limit is it?** A build that keeps the product needs R digits before c is known. If the product is too long for it, is that "no room" (may come before a refusal for construction) or the "limit on the length of a result" (E4-e: after every refusal)? By the words, both. Exit and lines of an incomplete run depend on it, no complete record does. Also "It asks for this room" can mean the division or the build. Proposed: "Room for kept digits is workspace, also if the result would have been too long."
5. **should · c2 (line 120), c12 (line 114), DIVISION · stale.** "T stays 8p, as in the owner's decision only the steps change." In these variants T of the funded division changes too. Proposed: end the sentence after "T stays 8p".
6. **should · c2, c12, EDITION 101 · an example that can't tell the prices apart.** 2·2 [56,3] and 3·3 [56,4] are right, but a = b = 2 is the only pair of widths at which the old and the new price of `mul` are equal. Better: 12·5 costs [87,6] (draft 92). A product with a factor of one digit gets dearer by 1, since the change is a+b−ab; every other one gets cheaper. The page doesn't say so.
7. **should · c1 and c12, DIVISION 36 · "at place b the digit turned over".** It can be worked out, but the reader meets the turning first and "its digit there is 0" after it. A reader who adds 0 at place b gets a wrong quotient or remainder in all 10,796 pairs up to width 7. Reading taken: d[b] = 0, turned over 1. Proposed: "At place b nothing is read from d. Its digit there is 0, so 1 is added if d is subtracted and 0 if it is added."
8. **may · c1, c12, DIVISION · the letter s.** Words: the *value* s is the number with these digits. The proof: "s the signed value of the buffer". Two numbers when the sign is 1. Proposed: in Words drop "s" from *value* or call the signed value s there.
9. **may · c2, c12, EDITION 14.** "The *size pass* finds the width of the result, the *emission* writes the result." For `mul` and the funded division it now also computes and keeps the digits. And E3-b still says "measure exact c read-only". Reading taken: read-only for operands and values, not for the workspace. Proposed: add "For a product and a division by a positive number it also keeps the digits (E4-b)."
10. **may · c2, c12, EDITION 158.** "In the rows of `mul`, `and`, `or`, `xor`, c is the construction": the row of `mul` has no c any more.
11. **may · c1, c12, EDITION, sweep `divisor`.** A sweep is "a word for what the pass does there" (158); `divisor` names the operand. `dividend` did so already.
12. **may · c1, c2, c12, EDITION, E4-h.** `MUL` got a row, but the division pages have none for the new things: subtract or add in place of compare and subtract (c1, c12), digits kept (c2, c12). I was not to open those pages, so I can't say what they claim.
13. **may · c1, c2, c12, EDITION, E4-i.** "These lines come from a run of the reference evaluator". The lines are right (both programs and my hand give them), but whether such a run has taken place I can't know. It has to be true at the freeze.
14. **may · c2, c12.** γ of `mul` is ab+2R, but no page writes its schedule. Line 14 says so on purpose. From the texts one infers ab+R steps in the size pass and R in the emission; nobody can check that by taking the steps, as one can for the division.
15. **may · DIVISION, field 7.** The largest value counts positions from 1 in c1 (9) and from 0 in c2 (8) and c12 (6). All below 16.

**The points asked about**
- `digit_ranges` in the Stage and in `publication` of `mul.natural` and `divmod.funded` in c2 and c12 is **`[]`, not absent**: line 174 and the descriptor (`"stage":[]`) agree, MEMBERS lists the member without a condition, and the example shows it. Clear.
- Order of the ranges in the SizePass: `dividend`, then `divisor` (c1, c12); `dividend`, `compare`, `subtract` (c2). Clear.
- A refusal for construction shows the whole SizePass: `construction`, the size pass's `digit_ranges`, and for a division `widths`. Then ConstructionCheck and Release. No Stage. Clear but for finding 2.
- c1, c12: `divisor` is written whatever q is, also at q = 0. Clear.
- Digests: EDITION.md of all four variants names the true SHA-256 of E3-EDITION, MEMBERS, DIVISION-PRICE and descriptor beside it; each descriptor names the true one of E3-descriptor. INPUT isn't in the folder: NOT CHECKED. MEMBERS is the same file in all four, and nothing in it has to change.

## B. Readings and changes in the programs

- Program A as delivered fails two stored starts by itself: `refuses-65-open` (it runs) and `refuses-an-entry-with-rules` (KeyError). Both rules stand in E4-a. I added them to `writer/writer.py`; nothing else outside the variants was touched.
- Program B assumed a valid document. `check4.py` (new, written from E3-a, E3-d, E4-a, E4-d) decides document errors, grounds and the screen, so B now judges all 552 starts. Not covered there: the three walk bounds of A04.
- B gives null only if a result has more than 4,000,000 digits.
- `mul` with a zero factor in c2: the size pass still shows the whole width of both operands. The table has no exception.

## C. Keys

26 of the 710 keys aren't computed by `show.py`, in the draft neither (the T keys, `F.*`, `G.spent.*`, `D.funded.*`, `S.sharp.funded.by-N-wider`, `B.screen.rule-else`). I read their names only; nothing in the changed pages makes one of them impossible.

| Variant | Can't occur, or loses its meaning | In its place (built into show.py) |
|---|---|---|
| c1, c12 | `R.funded.q0` (a division without the range `subtract`) | `R.funded.q0.divisor`: at q = 0 the range `divisor` stands all the same |
| c2, c12 | `R.mul.emit` (ranges in the Stage of a product) | `R.mul.kept`: they are `[]` |
| c2, c12 | `R.mul.zero.left`, `R.mul.zero.right` (the Stage's range is cut at c) | `R.mul.size.zero.left`, `.right`: the size pass still has both whole widths |

Those are all: 1 key in c1, 3 in c2, 4 in c12. Not impossible, but with a new meaning: `R.funded` (c1, c12: `divisor` for `compare` and `subtract`; c2, c12: only in the size pass).
New keys worth having: `R.funded.kept` (c2, c12: the Stage of a division has `[]`), `O.div-last-sign.0` and `.1` (c1, c12: the sign after the last round, 1 exactly if q is even; then d has to be added back). The record shows neither the sign nor the steps, so these two only make sure that both ways are taken.

**The stored starts must get new grants.** Run unchanged, they no longer show these keys, which can all still occur:
- c1: `P.funded.w.at`, `P.funded.w.under`, `S.sharp.funded.b1`
- c2, c12: these three and `P.mul.w.at`, `D.expression.C-spent.mul`, `D.expression.visit.mul`
- `F.mul-by-one-refused` (start `mul-6-1-w-C1`, W is 54−1): in c2 and c12 the product 6·1 costs 55, so its grant has to go up by 1.
`python3 keys.py VARIANT` prints the lists.
