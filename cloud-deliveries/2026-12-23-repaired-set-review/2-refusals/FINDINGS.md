# Part 2 · Refusals and reports among the 125 new documents

Written 2026-12-23T10:18:22Z. Blind answers frozen 2026-12-23T10:07:35Z, before the set was opened (`FREEZE.txt`).

**Verdict.** The set expects the right outcome everywhere: 0 of 250 answers (125 documents, 2 observers) differ from my blind reading of the page. 57 documents are refused, 11 give a report (2 of them only under linked-exact), 57 run. All 20 report lines, written from the page alone, equal the stored ones byte for byte. All 5 reader refusals name the byte and the pointer that the page fixes. No outcome rests on the evaluator alone, and none is wrong. In 7 refusals the stored reason or place is only the evaluator's; in 3 of these the stored words give a reason that isn't the page's. The page should say eight outcomes more plainly.

| Class | refused | reports |
|---|---|---|
| (a) outcome, place and reason follow from the page | 50 | 11 |
| (b) outcome fixed, reason or place only the evaluator's | 7 | 0 |
| (c) page silent on the outcome | 0 | 0 |
| (d) wrong | 0 | 0 |

`TABLE.md` has the silent and evaluator-only places with one PROPOSED sentence each; `refusals.jsonl` has all 68 documents.

## Facts

1. SOURCE · **Stored words with another reason than the page's (3).** `there-is-no-reading` is refused with "a start has the B8 pool or a B13 reading, not both". The page refuses the member itself and says that `builtin_pool` doesn't select the B8 reader. `there-is-no-statement` is refused with "belongs to a start with a reading". `reserved-grounds-have-a-bound` is refused for a walk of "100000 entries"; the document has 18 reserved labels and 131,072 grounds, so it breaks the bound on grounds. With `--own-words` these words matter: a person gets only them to compare with.
2. SOURCE · **Stored places the page doesn't fix (5, one of them also above).** Both walk bounds (which label), the cycle (t or c), the two equal cases (c or k), and the unknown definition (the words name a place that isn't in the document, not the call f.x).
3. INFERENCE · **Eight outcomes in class (a) need a step.** `a-grant-is-required` has two readings: E3-a asks for "a required grant object", PROGRAM-INPUT.md gives "an absent required grant" a report. Six follow only from the fallback sentence of PROGRAM-INPUT.md: a value of the wrong kind (2), an unknown node form, export, scope, two parameters of the entry. That an initializer doesn't see its own let follows only from the order of evaluation.
4. SOURCE · **One error each.** `repairs.py` repairs the named error in all 57 refused and 11 reported documents: 136 runs of the decided evaluator, 0 not as expected. 65 documents then run; 3 give the report missing-required-grant, as their names imply. A planted second error was caught (2 of 136 runs then failed).
5. SOURCE · **Dropped checks.** `mutants.py` built 44 evaluators, each with one named check taken out, and ran the 57 refused documents. For 47 the drop shows in the exit code. For 10 exit 2 stays:
   - The 5 reader documents. The runner calls them with the key `x/x`, so an evaluator that compares the key with batch and start refuses them anyway. With the real key all 5 are accepted (the leading zero only when both of its tests are gone). The stored words catch it, and so does `--own-words`, which asks for the byte.
   - `reserved-grounds-have-a-bound`: without the bound there are 131,072 grounds, which is exit 2 too. The words catch it. `--own-words` catches it by itself only if the message has the form "has 131072 pre-entry faults"; otherwise a person must.
   - `there-are-no-result-maps`, `there-is-no-guard-mode`: another member check answers, in other words.
   - `there-is-no-reading`, `there-is-no-statement`: an older check answers first, with the stored words. Dropping edition 3's own check goes unseen altogether. With the older checks gone as well, both are accepted.
6. SOURCE · **Two bounds are tested loosely or not at all.** An evaluator without the bound on reserved labels passes all 288 documents (`limits.txt`). The most reserved labels in any document is 18. For visits, the set allows a document of exactly 100,000 and refuses ones of 131,070 and 131,074, with nothing between. An evaluator with the bound 120,000 fails only because its message names another label. My own trials (`bounds.txt`) show the evaluator right at 100,000 and 100,001 for visits, reserved labels and reserved grounds, and at 8,000,000 and 8,000,001 bytes. A document for the labels needs about 2,366,723 bytes.
7. SOURCE · **Sentences.** `sentences.jsonl` puts `a-number-is-no-string` (context.build) and `a-numeral-in-quotes-is-no-natural` (grant.W) under the sentence on `selection`, which neither touches, and an arm's scope under "Subjects and else". `--own-words` shows these sentences to the judge.
8. SOURCE · **A stop at the hold of a refused event** ends as a cut for work. The page fixes it: "A legal target or phase never reached causes no stop."
9. SOURCE · **Image and reference.** The page lets them differ in framing: the image takes one LF and then EOF, ends with 3 when no LF comes in 8,000,000 bytes, and calls other trailing data invalid (2); the reference takes a counted text, allows white space around the document, and refuses more than 8,000,000 bytes with 2. For the byte the page makes no exception, yet the words pinned in `compiled.json` name byte 10 for `a-form-of-three-bytes-that-is-too-long`, where the page and the reference have 11, and 126 for the older `reader-no-surrogate`, where the reference has 127. The words for 65 containers and for an escape name no byte.
10. SOURCE · **The pointer.** PROGRAM-INPUT.md also fixes the JSON Pointer of a reader refusal. `--own-words` compares only the byte, and README.md says that only the byte and the number of grounds are fixed.
11. SOURCE · **Labels.** No new document refuses other labels than K0 and H0. The two older ones that do (`canonical-is-K0`, `hash-is-H0`) rest on the owner's decision; the page only says "K0 and H0 are labels", so there it is silent on the outcome.

## Open

- PROPOSED for the page, beside `TABLE.md`: "`canonical` is K0 and `hash` is H0. Any other label is a document error." And: "A message that names a byte names the one PROGRAM-INPUT.md fixes, also from a compiled image."
- PROPOSED for the set: own words for `reading`, `statement` and the bound on grounds; the right sentence for the three documents of fact 7; the real key for documents that can't be read; a document with 100,001 visits and one with 100,001 reserved labels, or a note that the latter bound is untested.
- PROPOSED: compare the pointer under `--own-words`, or say on the page that it isn't fixed.
- NOT RUN: compiled programs. Their words are read from `compiled.json`. Exit codes 3 to 5 were not tested.
- The dropped checks are in the reference evaluator only. Another evaluator may have other checks that hide a fault.

## Files

`TABLE.md`, `refusals.jsonl` (the table for all 68), `blind-answers.jsonl` with `blind-sentences.json` and `blind-check.jsonl` (stage 1), `FREEZE.txt`, `repairs.py` and `repairs.jsonl`, `mutants.py` and `mutants.jsonl`, `limits.py`, `bounds.py` with their results, `compare.py`, `classify.py`. The scripts expect to stand together in one folder; each says in its first lines how it is called. The evaluator's sources need `-open Compat` with OCaml 4.14.

Lessons: a set that refuses unreadable documents under a made-up key lets the key check stand in for the reader; call them with the real key (fact 5).
New ideas: PROPOSED · keep `mutants.py` as a test of the set, so that a new refusal document is accepted only after its own check was dropped and the drop was seen.
