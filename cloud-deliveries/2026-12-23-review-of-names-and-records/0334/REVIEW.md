# Review of 0334: 117 changed records and 40 new starts

**Verdict: PASS WITH NITS.** The data are right and the report claims no more than it did. The 117 changed records are of no further use. Of the 40 documents, 7 notice wrong evaluators that no other set notices. Keep those 7, and drop the rest.

## Is it right?

SOURCE (my runs):
- The 80 stored records (40 documents, two observers) equal the reference evaluator of main byte for byte. Under the decided names, the evaluator in Lean also agrees on all 40 (115 events).
- I worked out 15 documents by hand from EDITION.md, eight of them before any run (EXPECTED-BEFORE-READING.md) and seven after. All agree.
- My own reading of the 117 changes gives the author's table again: 1,241 places in 9,360 cells, on the same documents. All 248 stored examples change exactly the one named field.
- INFERENCE: every one of the 117 is truly wrong under the old rule for names. EDITION.md fixes each of the changed fields, so none is allowed or without meaning.

## What do the 117 show?

- They are 18 changes of a field, repeated: for 11 operations, 6 forming operations, 3 stop phases or 2 axes. For example, 22 of the 34 "prices" are "one less" in two fields for 11 operations.
- The judge is a comparison of whole bytes. It notices any changed byte, so "all 117 noticed" says one thing: the comparison is switched on. One changed copy says the same.
- They can't show that an evaluator could make the mistake, that a document would reach it, or that the unchanged record is right.
- "At least 34" only counts how the set was made: one document for each row and ending, so each of 34 documents is the only one with some change.
- "At least 20 for the 37 not seen in old evidence" is a correct sum on 24 stored lines and eight runs. On the whole older sets the 37 becomes 0: the 132 starts have a place for 106 changes, the starts of editions/E3 for 98, and the two together for all 117. So the number gives no reason to keep any document.

A list of wrong records is useful for a judge that has no right record beside it. That is the subject of 0336.

## Do the 40 documents add anything?

I planted 65 faults in the answers of a scratch evaluator (a price, a shortfall, a visit, a name, a stop, a report, a result), one at a time, and ran every set on each. FAULTS.tsv has the counts and planted-faults.py the exact edits. The evaluator without a fault gave no difference, and each fault was noticed by at least one set.

| Set | Starts | Faults noticed, of the first 60 |
|---|---:|---:|
| 0334 | 40 | 50 |
| the 132 starts (Lean branch) | 132 | 48 |
| 0307 | 40 | 37 |
| 0336, its own starts | 31 | 37 |
| editions/E3 on main | 200 | 36 |
| 0333 | 145 | 19 |
| a3b-program-starts.json | 8 | 10 |

Of all 65, 8 are noticed by 0334 only, and 10 by other sets but not by 0334 (wrong kinds, unequal widths in compare, second visits, both amounts short). I planted these 8 after I had compared which cases each set has, so they show that the documents work, not how often such faults occur.

What the older starts lack: they refuse arithmetic and length mostly by exactly one unit, never refuse an add whose left number is wider, and never take the length of a tuple with more than three fields.

## Keep these 7 (folder new-docs)

| File | Fault that only this set notices |
|---|---|
| work-cut-add.json | refused add, left number wider: states one possible width instead of two |
| construction-cut-add.json | the same add, refused after measuring: the size is one too large |
| construction-cut-sub.json | shortfall written as 1 instead of 4 |
| construction-cut-compare.json | shortfall written as 1 instead of 2 |
| construction-cut-length.json | shortfall written as 1 instead of 3; length of a tuple over three fields |
| work-cut-length.json | shortfall written as 1 instead of 4; the same length |
| work-cut-get.json | shortfall written as 1 instead of 3 |

If the starts of 0336 are not kept, add work-cut-case.json, construction-cut-case.json and construction-cut-tuple.json: beside this set, only 0336 notices their faults (a shortfall over 1 for case, or for a tuple refused for construction).

All ten records are the same under the old and the decided names, so nothing in them has to change.

## Drop

- The other 33 documents (30 if the three above are kept). The eleven `funded-*`, the three `scheduled-*` and the three `ground-*` repeat cases that the older starts have. `scheduled-hold` and `scheduled-commit` are the only stops at an add with a wider left number, but no fault I planted needs them.
- The 117 changes, the two smallest covers and the packed evidence.

## Under the decided names

- Twelve of the 117 changes go. N03, N07, N11, N15, N19 and N23 turn over `interned`, which no longer exists. N04, N08, N12, N16, N20 and N24 have no place either, and the name they write, `["formed",1]`, is now the right one.
- The six `name-hit-*` documents still run, but they lose their first purpose, since no formed value takes an older name. They now notice an evaluator that still reuses names. The older starts notice that too, in each place where I planted it.
- 27 records stay as they are, 7 lose only `interned`, and the 6 `name-hit-*` records also change names.

## To correct first

Nothing stops the use of the 7 files. erratum.patch adds an ERRATUM.md to the author's folder about the numbers 34, 20 and 37 and the twelve changes.

## Not run

NOT RUN: compiled programs; faults in memory or cleanup; pairs of faults; faults in the reader of documents; the starts of other profiles than E3's (`b*-program-starts.json`); the starts named E3-N6; the author's scripts. PROPOSED: a frozen expected record for the 7, taken from the evaluator that main has after the change of names.
