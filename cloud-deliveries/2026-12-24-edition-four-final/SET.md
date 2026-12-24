# Edition 4's test set: 843 documents, and two kept tests

Patches 2, 3 and 8. How to make it again: `bash set/make.sh TREE NEW-FOLDER`, two minutes. SOURCE unless marked, all on Linux.

## Verdicts

| Part | Verdict |
|---|---|
| 1 Documents again | DONE. 272 made again and renamed as asked, 6 new. All five allowances are those of 0556. the last series's 565 lines and records stay byte for byte |
| 2 Two sources | DONE. 278 of 278: reference evaluator and `ev4` (page alone) give the same bytes for both observers. `writer` (page alone) agrees on 254 and is silent on 24 |
| 3 Missing places | DONE. 6 documents and 58 broken texts in `compiler/m2/development/a4_texts.py`; two places turned out to be covered |
| 4 Numbers | DONE |
| 5 e3-gaps.patch | ACCEPT, taken as it is |
| 6 Second reading | ACCEPT with six findings on names and facts, mended. No record was wrong. 12 of 12 "nothing changes" claims hold |
| 7 Checks | all pass |

## After the merge

SOURCE, run on the merged tree by the one who merged: `set/make.sh` gave the same set again, but for the words of compiled programs; `a4_set.py` ends with 2,492 match, 126 only reported, 730 refused, 12 no image, 12 incomplete, 0 different; `a4_texts.py` 128 of 128 for the evaluator and for the writer. The evaluator's crash on a text of more than 8,000,000 bytes, which `a4_texts.py` found, is mended ([JUDGES.md](JUDGES.md)).

## 1. The five allowances

| Document | Old | New | Why |
|---|---|---|---|
| rule-that-is-never-tried (was rule-that-never-fits) | W 74 | 73 | a product of widths 3 and 2 is paid: R + ab + 2R in place of 2(ab+R) is 1 less |
| refused-for-work-before-its-hold | 84 | 81 | a product of widths 3 and 3 costs 3 less |
| refused-before-its-commit | 85 | 82 | the same |
| cut-at-a-second-visit | 172 | 166 | two such products |
| certified-at-a-second-visit | 45 | 44 | the first shift is paid: b+R in place of b+1+R |

`L` in the page-only programs: three places, no more. ev4.py: `out["K"], out["L"] = max(1, a-b+1), min(a,b)` became `out["K"] = max(1, a-b+1)`, and "L" left the list of members shown. writer.py: `e.update(K=K, L=min(a, b))` became `e.update(K=K)`. After it both give all 565 documents of the last series, both observers, byte for byte.

Only ev4 speaks beside the evaluator (24, all refusals by the reader): refuses-a-program-as-text, -sites-as-list, -an-empty-site-form, -an-unknown-pattern, -a-guarded-call, -a-byte-order-mark, -a-sign, -a-fraction, -an-exponent, -a-backslash, -a-member-twice, -more-in-descriptors, -no-hash, -more-in-rule, -no-patterns, -a-number-as-text, -a-grant-in-quotes, -null-declarations, -an-empty-definition-name, -a-dot-in-definition, -a-dot-in-site, -a-dot-in-parameter, -a-site-as-parameter, -minus-zero. The sums of `hand.py`, a third source for prices, agree with 146 of 146 that enter the program.

## 3. Each place of 0556

| Place | Now | Fault planted and seen |
|---|---|---|
| -0 | refuses-minus-zero | the reader takes -0; no other document sees it |
| two grounds, both observers | two-grounds-for-one-observer: a report for ordinary, exit 2 for linked-exact, the first document of the set with two exits | the selection counts for ordinary; a missing allowance hides the selection (this one no other sees) |
| B14 with one let | screen-under-one-let | the screen misses exactly one let; no other sees it |
| a chosen branch stopped before its quote | stopped-in-a-branch-before-its-quote, the selection in the branch | an analysis that has selected still counts as open: 0 of the 565 see it |
| the longest amounts of `shl` | zero-shifted-by-300-digits, one-shifted-by-300-digits. 300 and not 1001 digits, since the set's page promises no more | a width, and a power, kept in one byte; no other sees them |
| a shared operand selected at its second visit | **was covered**: 03-div-computed-zero selects `d.u` at visit 2, which stands twice in one `prim`. 0556 looked for `add` alone | the sample of the first visit: 21 of the 565 fail, this one too |
| a head without patterns | covered: rules-without-patterns of the last series | not planted here (NOT RUN) |
| a space, the first character allowed | covered: stops-with-a-cause-outside-ASCII has one | |
| a leading zero and other texts that are no JSON | a4_texts.py: 64 texts, 58 refused, 6 allowed with white space, one of just 8,000,000 bytes. 2 s | eight faults of the reader, each seen: leading zero, form feed, no LF, control byte, overlong, halves of a pair, above U+10FFFF, bytes after the end. Only "no LF" is seen by any document of the 565 |

0556's smaller versions of some documents: not taken; they show no other rule.

The older 272, planted again on the last series: 82 of 82 rows, 119 of 119 refusals, and all 20 faults of own_faults.py seen. The faults for the other documents (sentences, compiled programs, unreached places) NOT RUN again.

## 4. Numbers

565 to 843 documents, 179 to 457 small, 723 to 1,002 keys, 2,260 to 3,372 compiled runs. 451 documents would show all keys: six older small ones aren't needed any more; I left them. Changed: KEYS, SET, expected, records, starts, README and SHA256SUMS of the set; a4_set.py, a4_set.json; reference/lean/E4/README.md and OPERATIONS.md. testset.py holds no counts. Nothing else in the tree names the old numbers.
The README no longer says that the set has few starts for edition 3's operations: every row of the 42 now ends in every way that it can (matrix.py).

## 5. e3-gaps.patch

Read whole. Nothing but two new files; edition 3's folder isn't touched.
- Evaluator: 117 starts, 470 cases. Compiled: 124 images, 468 runs, 22 twins, 960 cases, exit 0, 10 to 17 s. levels-65 is told as incomplete, as it should be.
- Sources, run again by me: `writer`, `ev4` and the Rust evaluator 234 of 234 each, sums 232 of 232 (the other two are reports).
- Its claim that every pair of a row and an ending is there: holds. Empty before 36 of 108, after 11, and all 11 are rows that cost no construction.
- My own faults. Evaluator: the sample of the first visit (1 case fails), rules from the last (2), a formed zero takes the standing name (34). Runtime: level begins at 2 (28 runs fail), the visit of an ordered stop isn't asked (16), a parameter's ordinal one less (428). A fourth, `bound` of a let, collides with the text that one of its twins edits, and the test ends with an error: not a pass either.
- Not seen, and rightly: halves of a pair taken by the reader. No start of it can hold them.
- Remark: some reasons say only "the same with work". Not changed.

## 6. Second reading

Read against the page: the sources and reasons of all 272, and the document and the record's lines of 46 of them.
1. **A name was false**: many-turns-in-one-activation. By E3-c each jump opens a new activation; the frame stays. Now many-turns-in-one-frame. Beside it the rename that 0556 asked for.
2. The section was no heading of the page for 101 documents ("E4-a trees", "E4-i"). Now add.py takes the page's own headings and stops if there is none.
3. The section was wrong for 20 more; most fell to "E4-e, Interruptions" (such as call-inside-a-second-argument, length-short-of-both).
4. Nine facts leaned on their neighbour ("the same call stopped commit"). The runner shows a fact alone, so each now stands alone.
5. stored-case-of-a-choice-declared-twice claimed that the number is held against its own count. Its number is in range, so the run shows only that the value adds no ground. The reason says that now.
6. The reason of rule-that-is-never-tried now says why: the first rule fits, though the second would fit too.

Claims, planted over 843 documents and 64 texts, nothing seen: field 8, field 22, bound 0, bound 19, case 10, case 15, case 35, order 47, order 76, order 102, order 107, and bounds 3 and 26 together (every table begins with one place). A changed price as control: 38 documents. **case 40** ("a text that is no JSON") is right, but such a text exists: `0` alone without a line feed makes the faulty reader break off with exit 2. INFERENCE from reading alone for the others.

## 7. Runs

run.py --check whole; run_test.py 48 pass; the set plain and renamed 1,686 of 1,686 each; groups `short` (13 tests) and `sets` exit 0; edition 3's set PASS twice; Lean testset 843 documents same, exit 0.
NOT RUN: Windows, the pinned compiler, group `gate`, Lean's other eight checks (only two counts in its pages changed), the 13 suites of the evaluator (no source changed).

Lessons: a kept list of words from compiled programs must be made from a run, not typed; two workers changed those words on the same day. None of the new documents would have shown the refused 8,000,001 bytes; a text test did.
New ideas: PROPOSED (1) the set's runner could take texts too, as base64 in a second file, so that a stranger's program gets them without this repository.
