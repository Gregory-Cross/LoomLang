# What must hold, and what I predict (0304)

Written 2026-12-23T05:22Z. By then I had read the edition's pages, the evaluator's source and the author's REPORT.md (after the faults were frozen), but not
MUTATIONS.json, TABLES.md, OBSERVABILITY.md, the runner, the checks or any of the 52 documents (their names only).
My 30 faults were frozen before REPORT.md was opened: my_faults.py, sha256 57335fdd10041e43ea9fa3a7860f89d9cd2c6989ac351691b10dcfec940c4321.

## What must hold
1. The base evaluator accepts what the edition accepts; a document in the 52 that is refused must be refused by a rule of the edition, and its message is the thing it tests.
2. A fault counts as noticed only if stdout, stderr or exit differ from the unchanged evaluator on the same bytes, observer and command.
3. "184 of 185" is a statement about the author's own faults. It says nothing yet of others. A set fitted to 185 known faults should do worse on faults it has not seen.
4. "At least 52" is right if 52 faults of the matrix have pairwise disjoint sets of documents that notice them; it holds for the measured 263 documents only.
5. M093 leaves out a Core.stop before the hold is taken (REPORT section 3). It is without effect only if every way on from there reaches Core.abort or the like, and nothing in between reads the account.

## What could be wrong
- The 52 lean on refusals before entry (N14 to N40 are document errors or grounds by their names); depth in runs (nested open subjects, frames two deep, hits that must not use up a number, two choices of one count) may be thin.
- The 52 may be noticed mostly by the whole record; with results and prices alone they may be weak.
- Each document may serve one fault (52 disjoint faults need 52 documents), so the set is close to one test per fault, not a general bank.
- M093 may matter where the stop itself fails (record cannot be stored, output closed), or where the account is read between the refusal and the final cleanup: available and outstanding in cut lines, the linked sample.

## Predictions for my 30 faults
- The 52 notice 16 to 22. Most likely missed: F08, F10, F11, F15, F16, F18, F19, F21, F22, F24, F27, F28, F29, F30.
- Edition 3's own 200 notice 16 to 20. Most likely missed: F08, F10, F11, F16, F21, F22, F24, F25, F26, F27, F28, F29, F30.
- None of the 30 is equivalent: each has a small document that shows it (the last column of my_faults.py says which kind).
- M093: conditionally without effect. I expect a difference only when Core.available or Core.outstanding is read after the refusal and before the abort.

## Planted controls for my own harness
- The unchanged evaluator against itself must give 0 differences; a fault everybody notices (entry price 2) must be noticed by every run that enters.
- The cover checker must reject the 52 with one document taken out, and a list of "disjoint" faults with one repeated.
