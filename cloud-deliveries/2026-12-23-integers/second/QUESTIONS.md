# Questions about PAGE.md, noted while building evi.py

*must*: the page says something false, or two readers could write different records. *should*: the answer was found only by inference or in another file. *may*: wording. None of these stopped the build.

## Refuted by brute force

1. **I-c, table S, `imul.integer` — must (a false sentence; the set itself is right).** The page says that each number of S occurs with the exceptions named, and names for S = {1, m} only "between two negatives with m > 1, 1 can't occur". It can't occur either when the operand of width 1 is −1 and the other is a natural of width > 1. Smallest case: −1 · 2 and −1 · 3, a = 1, b = 2, S = {1, 2}, both results have width 2. The product is 0 only if the operand of width 1 is the natural 0. A right sentence: "1 occurs for m > 1 only if the operand of width 1 is a natural". Checked for widths up to 7 (up to 6 in the self-test). The record isn't touched, as S goes by the widths and the row. I implemented the set as written.

Everything else that I checked holds: every other S for widths up to 7 is exact over the row as a whole, `idivmod.funded` at (3,2) lacks 7 as said, −1 + −1 lacks 1 as said, `idivmod.funded-negative` lacks nothing. For widths up to 5 all schedules give the arithmetic, the widths and exactly γ, c ≤ R always, and every field value that I tracked stayed below 2^p.

## What the exceptions to S mean

2. **"Each number of S occurs" — should.** Over which operands? S goes "by the widths and the row alone", so I would expect: over all operands of these widths in this row. Read so, neither −1 + −1 nor the products are exceptions (0+0, 0·y give the 1). The page names them all the same, so it seems to mean: for each pair of signs. Then item 1 is a missing exception. Say which it is. Bytes are not affected.

## Silent or found by inference

3. **`["negative",…]` under a4-pair — should.** I-b says that the new operation names are document errors under another profile. For the two new spellings of the pool nothing is said. I refuse them, as an unknown form of a pool entry.

4. **Numbers of operations in MEMBERS — should.** "The event is one of the ten operations of `prim`" (condition of `primitive`), the list of values of `event`, and "tuple, length, get and the ten operations" have to become seventeen. I-f implies it but no sentence says it.

5. **"The seven" has two meanings — should.** E4 uses it for `mul` … `xor`, this page for `iadd` … `iabs`. Rules of E4 on "the seven" (E3-a form of `prim`, E3-d screen, `route` in MEMBERS, `e4_price`) are read together with the page. I took every "the seven" of E4 as the old seven and every one of PAGE as the new seven. A name such as "the integer operations" would end this.

6. **`profile` in `symbolic_deficit` of an old operation — should.** MEMBERS writes the fixed text `a4-pair`. By "`profile` in a record is the profile's own name" I write `trial-integers` also for `add`, `mul`, `shl` and in the `work_certificate`. It would help to say that old operations are included.

7. **Members left out compared with the cousins — may.** `integer_price` has no `m` (`b8_price` has it), no `L`, no `divisor_classification`, no `K` for the two short rows (`divmod.short` shows K), and no `p` for `idivmod.undefined` (`divmod.zero` shows an unused p). The table is explicit, so I followed it. It is worth one sentence that this is meant, since "what a row shows is that of its cousin" precedes it.

8. **`undefined` with another count — may.** A pool value `["case","undefined",2,0,e]` used by the start should give the ground `choice-descriptor-outside-program`, as for `option`. And `undefined` takes a place in the private image index (option 0, order 1, truth 2, then user choices from 3 in E3's contract). Neither is said. Neither reaches a record here. (This build doesn't look for that ground.)

9. **Order of tests for `icompare` — may.** For −5 and 1 signs and widths both differ. "For unlike signs … `sign`, and nothing else" settles it: sign first. The table's "unlike signs, or a ≠ b" alone would leave it open.

10. **`idivmod.short-negative`, "When" — may.** "a < b, x < 0" doesn't repeat y ≠ 0, unlike its neighbours. It follows, since a < b makes b ≥ 2.

11. **Interruptions — may.** The page has no word on `context.schedule` for the new rows. I used E4-e unchanged. The only new fact is that `primitive` is all `"unreached"` at `hold`, which I-f says.

12. **Range `complement` when r = 0 — may.** The Stage of `idivmod.funded-negative` always has the range `complement`, also when s = 0 and r = 0 needs no digit of y. "And always" is clear. I mention it because the similar `subtract` is left out when not carried out.

## I-d, the schedules (no effect on records)

13. **Change 1, in which pass — should.** Step 4 "also notes the lowest place t". It must do so in the first pass only: the second pass needs the final t from its first round on, and would destroy it by noting again. DIVISION says "in the first pass" for each such note. I assumed that.

14. **Change 3, where the extra step stands — should.** The page doesn't say where in the second pass the digit at place K is formed. I put it between load and rounds, so that the digits of q are formed from the top as in DIVISION. The count is the same anywhere.

15. **Change 2, digits written — may.** "In the second pass the sweep writes r" leaves out what is written if s = 0 (the digit 0 at place 0, not the digit of |y|−s) and that places at or above the width of r form no cell.

16. **Difference, the four fields — may.** The state with 16 values fills a field of p = 4 digits completely, and p = 4 is reached (a = b = 1). So there is no value left that tells the size pass from the emission or which difference was chosen. Such information does fit, for example in one of the two highest places after the first pass, but the page doesn't say so. DIVISION has a field of its own for the position in the schedule. The same question stands for the four fields of `idivmod.short-negative`, where the state has only 8 values and a spare digit.

17. **Position field in the funded row — may.** DIVISION's field 7 counts 2 passes × 7 kinds of step, largest value 13. The extra step makes 15 positions, largest value 14, which still fits below 16. The page's list of what changes doesn't mention it.

18. **Comparison and product are not written out — may.** For `icompare.digits` γ = 1+2m counts one step per digit and operand, while the sum counts one step per place with both digits. I took "as in E4": 2m single digits and one step for the answer. For the product I took ab digit products and a+b result digits in each of two passes. Both are guesses that give the right γ.

## References

19. **`checks/pins.json` — may.** The page names the E4 files by hashes in that file, which I was not given. MEMBERS.md, DIVISION-PRICE.md, E3's EDITION.md, PROGRAM-INPUT.md and both descriptors have the hashes that E4's table lists. For E4's own EDITION.md I have no hash to compare.

20. **"Words": *number* — may.** It is redefined as "an integer". In MEMBERS *number* in the column "Form" means a natural. The page says that widths, prices and counts stay naturals, so nothing is wrong, but the word now has two meanings in one record description.

## What evi.py doesn't do

- Of the pre-entry grounds it handles only declarations: a built-in choice redeclared (`undefined` only under trial-integers) or a choice declared twice. One such ground gives the report line, more give a refusal. Other grounds and most other document errors are assumed absent, as in the evaluator it started from.
- It checks the pool in full (spellings, references, cycles, equal contents), the operations of `prim` and their operand counts, that no site stands at two places, and the screen of E4-d. Two of these are stricter than the evaluator it started from, which would run a screened or malformed a4-pair start.
- From a document handed to `run` as an object, `-0` can't be told from 0. The command line reads the text and refuses it. It doesn't refuse `true`, a backslash, or nesting beyond 64 as such.
- Profiles other than trial-integers and a4-pair (also a3b-pair, which base/first.json asks for) are reported as incomplete.
- A formed number of `iadd`, `isub`, `imul`, `ineg`, `iabs` wider than 4,000,000 digits is incomplete, a limit of this build.
- The answer for a refused document in a file of many is `{"refused": reason}`. The task fixed only the exit code for a single one.
