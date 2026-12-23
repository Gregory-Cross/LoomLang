# For the person who checks the test set of edition 3

You are neither the one who made this folder nor one of the three readers before. `set/` is the test set, `work/` shows how it came about, `REPORT.md` says what was found. Its place is `compiler/m2/editions/E3/tests`. It is sealed **as a trial**, for the page of commit dcb7e11, so no run can end with PASS yet: exit 3 and the line `NOT BOUND: the seal is a trial` are right for now.

Take a fresh clone, check out this branch, and copy `set/` to `compiler/m2/editions/E3/tests`; call that folder TESTS. REPO is the clone, HERE this folder. You need Python 3.11 or later; steps 4 and 5 also need Linux with OCaml 4.14 and gcc.

1. **Is it the folder that was delivered?** `python3 -I -B TESTS/run.py check`
   You must see `the set is whole: 320 documents`, `beside its page and descriptor`, the open points, and the seal and the SHA-256 of `run.py` that stand in `SEAL.txt`.

2. **What is only moved?** `python3 -B HERE/work/moved.py REPO` puts the older parts together again from the three public commits and compares.
   You must see no line WRONG, the seal 00a005ae…, 310 of 310 documents, 352 of 352 records, and ten new documents by name. What it calls unchanged two earlier reviews have read; you needn't.

3. **Read line by line** what nobody but its author has read:
   - `set/run.py` from `strict` to `renamed`, `stop` and `ask`, and `Compiled`. `git diff 35ac6dc HEAD -- HERE/set/run.py` shows the rest of the changes.
   - `set/seal.py`, all of it; the cases in `set/cases.py` from `# ---- sealing` on.
   - The 205 new rows of `sentences.jsonl`, above all the 35 with a `why`: does it really demand nothing that a record could show?
   - The two refusals with `words_on_main` in `expected.jsonl`: are main's words right?

4. **Work out answers yourself, before looking.** Take at least three of the ten new documents, among them `G21-of-B11-in-a3a-pair`, and write ending, amounts, names and result from the page. Then `python3 -I -B TESTS/run.py show NAME linked-exact`.
   They must agree. My own answers are in `work/hand`; open them last. One row there was wrong and is corrected below it.

5. **Run it.** `sh HERE/work/build_evaluator.sh REPO NEW-FOLDER`, then `python3 -I -B TESTS/run.py evaluator NEW-FOLDER/ref DIGEST`, DIGEST being the SHA-256 of `ref`. The same with `renamed`. Then `python3 -I -B TESTS/run.py compiled REPO -` and `python3 -I -B TESTS/cases.py`.
   You must see `320 ran under both observers, 0 failed, 0 not run` twice; `307 ran`, `0 failed`, `13 not run` for compiled programs; and `0 wrong` for the cases. Then plant a mistake of your own: change one number in the evaluator or in a copy of the set, and see it named.

6. **When the last sentences of the page are in:** `set/README.md`, "When the page changes", then `python3 -I -B TESTS/seal.py final COMMIT NEW-FOLDER/ref "why"`.
   It must name every new or changed sentence until each has a row, refuse while `open.json` lists a point, and end with `sealed`. After that step 5 must end with `PASS` and `PASS, renamed`. Write into your review: the commit, the old and the new seal, the SHA-256 of `run.py`, of the page, of the descriptor and of the evaluator, each from a command.

## Who made the answers, and who checked them

`expected.jsonl` says it for each document in `source` and `checked`. In short:

| Documents | Made by | Checked by |
|---|---|---|
| 163 | the author of the first set, from the evaluator, 41 by hand | first review with a program written from the page; second review with another one |
| 125 | first review, from the evaluator | second review with two programs written from the page, ten by hand |
| 22 | second review | the same two programs; third reader by hand |
| 4: M20, M30, G21, Gap21 | this delivery, a subagent from the page, blind: the stored record is the one written by hand | the evaluator of main; the two programs |
| 1: the example of the page | the page prints three of its ten lines | the evaluator of main; the two programs |
| 5 for sentences without a test | proposed by a subagent | this delivery: ending, amounts and result by hand; the two programs |

The two programs written from the page, `desk.py` and the stranger's in Go, were run again here on all 320 documents. They aren't independent of the stored records in one point: they learned some member names from them, before the page named the members.
