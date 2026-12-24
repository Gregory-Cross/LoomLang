# The engine, line by line against the page of edition 4

Read: `loom.js` after the delivery's 01-engine.patch. "Right" means read against the table and then found equal in the comparison. SOURCE for the rules: `compiler/m2/editions/E4/EDITION.md` of the series.

| Place | Verdict |
|---|---|
| Work of all 17 rows, `p` for shifts | right |
| Construction, and that it is measured only after the work is covered | right |
| Which row a division takes: by the value 0, so a computed zero counts; short by width, not by value | right |
| Quotient, remainder, pair: three names in this order. In ⟨0, x⟩ the standing zero, also if the pool has none, and x by its own name | right |
| Shifts by more than the length: the far row by b > bits(a); near with y ≥ a gives 0 at the near price | right |
| 0 shifted left before the certified stop is thought of; the stop goes by what is left, at b ≥ bits(W) + 2 | right |
| Possible constructions after a refusal for work, sets as sets | right |
| A wrong kind with a divisor 0 gives none | right |
| **Limit on the length of an answer** for `mul`, `divmod`, `and`, `or`, `xor` | **wrong place.** It came before a refusal for construction and before a stop at `hold`. E4-e: such a limit "comes after every refusal and after a stop before the quote or at `hold`". It also went by the operands, so 1,100,000 digits `and` 7 gave up although the answer is 7 |
| **100,000 steps** and never more | allowed (E4-e lets a build choose), but **not derived**. The same loop of `add` runs on under edition 3. 100,000 steps take some 50 MB |
| Messages | said "edition 3" to a document of edition 4; an unknown operation wasn't named |

## The shortcuts

1. **A call in last place takes over the frame that waits.** Right. A `call` frame only hands a value on, so leaving one out can't change an answer, a price or a name. It changes the list "Waiting for it": the list names the first call of such a chain. My first two planted faults of this kind turned out to change that list at most; only a fault that also drops the operation behind the call changes an answer.
2. **The certified stop forms no 2^b.** Right, checked on both sides of the border.
3. **Far shifts and 0 shifted left form nothing long.** Right.
4. **The quotient is computed twice,** to measure it and to give it. Right; it costs time only.
5. **The limits before the arithmetic.** Not right, see above. Mended in `patches/1-engine.patch`: the answer is measured, the refusals come first, then the limit.

## What my forecast got

Of the 14 places in [01-forecast.md](01-forecast.md), written before the patches were opened, 13 were right in the delivery. Row 10 (a length past the browser's own limit) was thought of, but in the wrong order. I had not foreseen that the limit of steps would be the thing a visitor meets first.

## The comparison

`checks/sides.cjs` reads both sides into one shape and shares no code with the delivery or with `playground/test`. The reference was built here (OCaml 4.14.1); its 13 suites gave the recorded bytes. Per step: site, visit, activation, price asked and paid, both allowances before and after, the total, the parts of the work, the possible constructions, names of the operands and of the value, the digits, width or slots of a new value, what waits, the free steps, how it ended; then the outcome.

| Set | Documents | Runs | Different, delivered | Different, mended |
|---|---|---|---|---|
| Edition 4, whole | 843 | 1,686 | 0 | 0 |
| Edition 3, whole, with the files beside the page and the byte cases | 672 | 1,344 | 0 | 0 |
| Second set of edition 3 | 69 | 138 | 0 | 0 |
| Drawn, four seeds of 500 | 2,000 | 4,000 | 0 | 0 |
| Shelf and `docs/start` | 36 | 72 | NOT RUN | 0 |
| At the limits of the page | 11 | 11 | **8, all a limit** | 0 |

Kinds of difference: one, "the page gave up where the reference went on or refused". For the row on limits the limit of 1,000,000 digits was set to 1,000 in a copy, since the reference needs minutes for a million.

Not compared, since no record says it in so many words: the bindings of a rule by themselves (their later reads are), the list of names in scope as a list, the waiting calls whose arguments are done, the wording. A drawn program whose reference run was over 1.5 MB or 2 seconds was left out (179 in all).

## Edition 3, old code against new

- **Engine:** 741 documents, 1,482 runs, 32,826 steps. Delivered: no difference. Mended: 2 runs, one document, `there-is-no-divmod`, whose message now adds that `divmod` came with edition 4.
- **Page, in Chromium:** 672 documents, 1,344 runs, 5,750 views (steps 0 to 40 and the last). **Delivered: 134 runs looked different.** "not measured, because work ran out first; between …" had lost its reason. Mended: the same 2 runs as above. Left out of this comparison on purpose: the new line with the edition, the new fold on operations, the list of examples.

## Faults

Eleven planted in the mended engine, eight of them in shortcuts: all noticed ([results/faults.txt](results/faults.txt)). Two are seen by `playground/test/edition4.mjs` alone and by no set: the page's limit before the refusals, and the shortened list of what waits.
