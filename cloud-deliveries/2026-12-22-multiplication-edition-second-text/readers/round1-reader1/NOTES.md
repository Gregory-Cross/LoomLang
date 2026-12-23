# Notes of reader r1

All ten starts could be written from EDITION.md, MEMBERS.md and EXAMPLE.md. No contradiction between text and example was found. "Affects" names the starts whose bytes depend on the choice.

## Places where the text left a choice

1. **How a tuple is printed in `projection.result`.** MEMBERS, `projection`: "a number as a number, anything else as its text". Neither page defines that text. E3-e points to "REF 5221–46", which is not a page. Taken from EXAMPLE line 5: U+27E8, comma without space, U+27E9. How a case prints remains unknown. Affects computed-zero-divisor (⟨0,7⟩), quotient-is-remainder (⟨1,1⟩).
2. **K and L for `divmod.zero`.** EDITION E4-b: "The members K and L of a division row are K = max(1, a−b+1) and L = min(a,b)": reads as every division row. MEMBERS, `e4_price`: only `divmod.short`, `divmod.funded`. Taken: MEMBERS, so no K, L. The old DIVMOD-ZERO page was not needed. Affects computed-zero-divisor.
3. **`minimum` when D is a point and an interval on a certified stop.** EDITION: "`minimum` is written like the least end of D: a number, or the expression". Is the point an "end"? If not, the lower expression {5,1,64} would be written. Taken: 0, since "The *minimum* is the least number of D". Affects shl-1-2p64-K.
4. **`minus` and C.** "the same expression with C added to `minus`": read as minus 0→5 and 1→6, `plus` and `power` unchanged. The test 2^power + plus ≤ minus + C uses the old `minus`. Clear on second reading. Affects shl-1-2p64-K.
5. **`primitive.route` on a refusal or a stop.** MEMBERS: "All three are "unreached" if the event does not commit", but the row for `route` says "for the seven the row's name", and `position_check` is "unreached" also on a commit. Taken: the general sentence; the exception names only add and sub. At a stop under the full hold the text thus treats `divmod` and `sub` differently, which is surprising but explicit. Affects all refused starts and divmod-stop-hold.
6. **`Quote.requested` against `requested` of the event.** [w,null] in Quote although the event has [w,c] or [w,s]. The text is explicit in MEMBERS (tables Quote and private-event) and the example shows it; EDITION does not mention it. Affects every sized event. In member-cut the Quote has [37,null] and the event [37,3].
7. **What "sized" and "a row with a size pass" mean for the far row of `shr`.** EDITION calls it sized but without SizePass. MEMBERS uses "row with (a) size pass" for `requested` and for the WorkCheck table; only the Quote table adds "also for `shr.natural` with b > bits(a)". For a far row refused at WorkCheck it is therefore open whether `size_pass` and `width_evidence` are written (I would say yes, since S has a line for it). shr-5-4-C passes the WorkCheck, so it is not affected.
8. **`requested` of the event after ConstructionCheck.** Only the general "[w,c]" applies; so [24,1] and [100,6]. For the far row c is known from the header only. Affects shr-5-4-C, divmod-7-3-C.
9. **The two operands of `xor` written as the same child.** Visits 1 and 2 of n1, two payments, `child` "n1" at positions 1 and 2. That each position is evaluated anew is said only in E3-a ("Repeated primitive positions evaluate anew"); E4 is silent except for `visit`. Affects xor-7-7-F.
10. **`committed_prefix` in `analysis-subject-cut`** is 5 (commits at the stop) and `subject_prefix_before` 1 (at the entry of the analysis). `visit` has no description there; taken as the visit of the analysis. `activation` and `available`: "the running one", "what is left". Affects member-cut.
11. **Order of the pending frames.** "the outermost first … The same holds for the next two and `pending_primitives`": taken for order, for the event itself not being listed, and for callers' frames. An analysis whose subject is evaluated has no frame in an event; nothing says so directly, it follows from the absence of a member. Affects member-cut, computed-zero-divisor.
12. **`source` of a refused or stopped event.** "All members are there on every path unless…": taken as the full `operands`. Affects all refused starts.
13. **`terminal.stop.site` in the cut line** is the event that stopped the run (d.n4), not the analysis. The text says so. Affects member-cut.

## Small remarks

- MEMBERS: "An object has exactly the members listed for it, in the order listed" and "The record has all of them in one order" (`private-structure`): the common and other members must be merged by byte order. Clear from "How to write a line".
- `holds_reached` for a work-only or paired event has only `[w,c]`. The words "then" in its row fit only sized rows; the example shows `[[1,0]]`.
- `replaces` is absent for work-only and paired rows; clear.
- `private-structure` lines carry `start_context`; clear.
- `canonical_zero` in `start_context` depends only on the pool: absent in computed-zero-divisor although its result has that name. The text says so.
- The page refers to `runtime/a4_nat.h`, `cases/…`, `members/table.py` and `compiler/m2/editions/E3/EDITION.md`, which I did not have. None was needed.
- The `natural` pool form lists the lowest digit first (E3-a only); `binary_digits` in the record the highest first. E4 does not restate the first. Needed for w0 = 2^64 in shl-1-2p64-K.
- Old pages consulted: E3-EDITION.md; DIVMOD.md and SHIFT.md (single lines, afterwards, no value taken from them).
- Example compared with the text: price, phases, ranges, names and accesses of 7 ÷ 3 agree.

## Method

Every price, set, range, name and member was typed by hand per start (`work/hand.py`); `work/asm.py` only assembles and sorts. `work/chk.py` checks canonical bytes, that balances chain, and that alpha+R+T+gamma equals the typed w. It does not check that the reading of the text is right.
