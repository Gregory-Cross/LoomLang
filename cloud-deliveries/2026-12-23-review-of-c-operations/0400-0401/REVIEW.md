# 0400 and 0401 · Do the corrections do what the reviews asked for?

Two subagents compared each folder with its review and with the original, by their own finite checks. I verified the faults marked ✓ in the files. NOT RUN for all: the reference evaluator, and the author's scripts. None is a RETURN.

## 0400 (reviews: claude/cloud-2026-12-23-review-of-faster-lookup)

**0373 multiplication: PASS**
- Asked: five errata on where the new operation pays. All are in, in REPORT.md too, though the counts 186 and 116 aren't.
- Checked: the price recurrence gives all 1,237 archived rows; 186 dearer rows, 116 of them `div`.
- The new exact border for the Pell body holds on a 200×200 grid. Only read: 33 runs of the draft.

**0374 program as text: PASS WITH NITS**
- Asked: names like `end` and hidden line breaks must come back; no silent loss. Done.
- Checked: 1,500 drawn programs return exactly; 13 malformed documents and 7 hidden-character texts are refused.
- ✓ Nit: `name_rule.py:4` has `order` as a keyword, so every analysis of a comparison is written `choose(c,%6f72646572,…)`; NOTATION.md:22 shows `choose(c,order,…)`.

**0379 three notations: PASS WITH NITS**
- Asked: refuse losses, canonical numerals, no repeated member, completed crib. Done.
- Checked: the same programs in two notations; 5 bad numerals refused; 1,100 nested lets pass.
- ✓ Nit: DESIGNERS.md:26 still says "69 full and one partial"; READERS.md:24 now says 70 of 70.

**0380 calls that take turns: PASS**
- Asked: definitions of cost and L, bounds, limits of the claims. The pages equal the review's patch.
- Checked by hand: the endless pair at L = 12 and the mixed cycle. Only read: 18,000 predictions.

**0382 rules instead of branches: PASS**
- Asked: price rule, six cases, the filter in `native.py`. Done.
- Checked: the old filter finds 0 selection lines in 68 captures, the new one 79; the prices of 12 starts.
- Small gap: REPORT.md still cites 7,016 library rows without saying that none reached a catch-all.

**0383 every small program: PASS WITH NITS**
- Asked: name the counted forms, narrow the claim. Done. Checked: the counts 5, 35, 410, 5,525, 81,640, 1,284,305.
- ✓ Fault: CORRECTED-0400.md claims a nested head that doesn't match. `nested-head` in `reach.py` only matches. Witness needed: value c.0(c.1(2)), head c.0(c.0(x)).
- Also missing: sub(4,4) with C = 8 and W one short.

## 0401 (review: claude/cloud-2026-12-23-review-of-prices)

**0365 detours: PASS WITH NITS**
- Asked: compare `mul` with a better multiplication, show the weight of Pell, two missing detours. Done.
- Checked: 52 products and their totals 12,261, 3,830, 2,851, 2,436; without Pell 7.31 %.
- ✓ Nit: REWRITES.md, named in the review, still doesn't say that the old baseline was poor.

**0377 where names end: PASS**
- Asked: marks no longer overwritten, no mark at a missing `else`, corrected counts. Done.
- Checked: 1,780 programs with 44,705 bindings, 0 wrong ends; the original has 611. 3,006 runs: each name ends once.

**0381 uses of the five: PASS**
- Asked: a better rival, a new order of priorities, caveats. Done.
- Checked: 340 inputs in both arms. Useful to know: with `or` and `and` already formed, `xor` gains nothing at the draft's prices, but under the price s+1 it does: 2,099 against 2,612 at width 512.

**0387 price and time: PASS WITH NITS**
- Asked: say that admission takes the time; one program that grows; no "independent". Done in the main pages.
- Checked: the loop pays [281,28], [554,60], [842,96], [986,114].
- ✓ Nit: HANDOFF.md still says "independent reader"; a heading still says "Three worst measured".

**0389 prices: PASS WITH NITS**
- Asked: drop the second rule for the operands; steps s+1 for `and`, `or`, `xor`. Done in PRICE-LIST-R1.md.
- Checked: 2,880 rows of the grid and 12,240 runs.
- ✓ Fault: TEXT.patch is the old one. After it the text still says "All rows but `divmod.funded` have the price of their page". Title and headline of REPORT.md also state the withdrawn list. Take the text from the patches of the review, not from here.
