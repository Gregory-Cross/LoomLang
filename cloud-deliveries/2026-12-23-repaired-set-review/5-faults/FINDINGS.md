# Part 5 · Thirty planted faults

**Verdict (SOURCE for the counts).** The set of 288 documents notices 20 of my 30 faults and misses 10: 5 of 20 in the evaluator, 5 of 10 in compiled programs. All 10 missed faults are absent from the three lists (992 entries). Of the 30, 13 stand in a list already, and the set sees all 13. Two more stand there for the other side only, and are seen. 15 are new: 5 seen, 10 missed. Ten small documents close the ten gaps. The unchanged evaluator answers all ten as the page says, and unchanged compiled programs answer nine. The tenth has rules, which the compiler can't run yet.

INFERENCE: the set sees the faults that somebody has written down (13 of the 13 I happened on), but it missed two of every three new ones of this kind, combinations and unusual numbers. It isn't yet a measure of a second evaluator in those areas.

## The ten missed faults and the document that sees each

Each document was run in a copy of the set, sealed there with 298 documents. With the fault planted, that document fails and no other does.

| Fault | Side | What is broken | New document | Existing document instead? |
|---|---|---|---|---|
| F02 | evaluator | an inner analysis that has chosen also closes the outer one, so a later cut leaves out the outer's cut line | a-cut-after-an-inner-analysis-has-chosen-closes-the-outer-one | not tried |
| F05 | evaluator | the screen for an analysis under a primitive skips the `else` of an analysis in a rule body, and the program runs | operand-in-the-else-of-an-analysis-in-a-rule-is-an-analysis | works in operand-in-the-first-rule-of-variables-is-an-analysis, but mixes two tests |
| F09 | evaluator | a stored case with its number out of range gives no ground when its choice is declared twice: a report in place of 2 grounds | two-grounds-a-choice-declared-twice-and-a-stored-number-out-of-range | works in five-grounds-in-declarations, but then it has six and needs another name |
| F15 | evaluator | two case numbers from 2^62-1 on count as one tag | case-numbers-above-2-to-the-63-stay-apart | not tried |
| F18 | evaluator | a borrow is lost in the balance of a grant from 2^60 on | a-grant-of-2-to-the-128-pays-one | yes: wide-numbers with W = 2^128 |
| C01 | compiled | the selected visit is cut to 32 bits: visit 2^32+1 selects visit 1 | a-visit-is-not-cut-to-32-or-64-bits | yes: a-stop-that-is-never-reached-changes-nothing with large visits |
| C03 | compiled | under a subject that is a bare none, the branch variable names the payment as `subject_origin` | the-origin-of-a-subject-that-is-a-bare-none | not tried |
| C04 | compiled | an analysis inside an operand that stands at both positions gets visit 1 twice | an-analysis-in-one-site-at-both-places-of-a-prim | yes: one-site-at-both-places-of-a-prim with a let over an analysis |
| C08 | compiled | a cut in a called body writes the callee's activation in the caller's cut line | a-cut-in-a-called-body-names-the-callers-analysis | not tried |
| C10 | compiled | a branch variable read after a deeper activation entered the same analysis shows the later `analysis_visit` | a-branch-variable-keeps-the-visit-of-its-own-analysis | not tried |

"works" and "yes" were tried: the extended document gives the right answer without the fault and another one with it (`scripts/extensions.py`).

SOURCE: I planted C01, C03, C08 and C10 in the evaluator too. The 288 documents miss C01, C08 and C10 there as well, so these are gaps of the documents and not only of the 26 NOT RUN. They see C03 there (2 documents), because the evaluator writes both origins from one value. The compiled side writes them in two places. C04 has no counterpart in the evaluator.

PROPOSED: add all ten. If fewer files are wanted, F18, C01 and C04 can go into the existing documents named above.

## All thirty

SOURCE (`results.jsonl` has the full lists of documents that noticed).

| | already listed | listed for the other side | new | all |
|---|---|---|---|---|
| seen | 13 | 2 | 5 | 20 |
| missed | 0 | 0 | 10 | 10 |

- Already listed: F01, F03, F04, F07, F08, F10, F12, F13, F16, F17, C02, C06, C07. F08, F13 and C06 differ from the listed ones in a detail; `results.jsonl` says which.
- Listed for the other side: F11 (C030), C05 (M044).
- New and seen: F06, F14, F19, F20, C09.
- Some seen faults hang on few documents. F06, F20, C05 and C09 are noticed by two each. Of the listed ones, F03, F04, F08, F10, F12, F16, C02, C06 and C07 are noticed by one each.
- My guesses: 21 of 30 right. I guessed that 17 would be missed; 9 of those were. I had guessed C08 as seen, and it was missed.

## What rate this suggests

INFERENCE. 10 of 15 new faults were missed, 67 percent. With so few faults the 95 percent range is 42 to 85 percent. Counting F11 and C05 as new gives 10 of 17, 59 percent. This isn't the rate for an arbitrary mistake: I looked for combinations on purpose, and with the sources open. Plain slips are mostly in the lists and are seen.

INFERENCE. Thinly tested areas:

1. **Numbers above a machine word anywhere but in operands** (F15, F18, C01). The largest grant in the 288 documents is 1000000 and the largest visit in a selection or schedule is 3 (5 files that are no JSON left out).
2. **What a structural line keeps while other activations or analyses run in between** (F02, C08, C10): cut lines after an inner analysis has ended or inside a called body, and variables read after a deeper visit.
3. **Structure under a site that stands twice** (C04). Existing tests repeat plain reads and reads of a let.
4. **The screen of E3-d inside arms and `else` of rule bodies** (F05).
5. **Grounds that meet from two parts of the document** (F09): a declaration fault together with a fault in a root.
6. **A bare none as a subject whose arm is then taken** on the compiled side (C03).

SOURCE. Missed of all by the section of the sentence: E3-a 2 of 4 (C01, C04), E3-b 1 of 4 (F18), E3-c with contract 68 and 76 3 of 9 (F15, C03, C10), E3-d 2 of 6 (F05, F09), E3-e with contract 92 2 of 7 (F02, C08).

## How it was done

- The thirty faults, my guesses and one witness document each were frozen before I opened a list or a document of the set (`FREEZE.txt`, `frozen-faults.jsonl`). `faults.jsonl` has the same bytes.
- **What I had seen before the freeze:** a listing of a folder showed me 22 file names of new documents, and a search showed me the names of the files beside `run.py` and some of its lines. I opened none of the documents. I left out faults that those names describe. This may have lowered the share of seen faults a little.
- Every fault changes an answer: for the 20 evaluator faults seen before the freeze, for the 10 compiled ones after it. None was replaced.
- Without a fault the 288 documents give 0 failures on both sides (compiled: 26 NOT RUN, as known). So do the 298 (compiled: 27 NOT RUN), also with the names of today and with `renamed`. Exit 3 each time, since no digest was given.
- I worked out the expected answers of the ten documents from the page and read the records against that. The decided evaluator agrees with all ten, and compiled programs with nine. The tenth has rules, which the compiler can't run.

## To add the documents

`new-documents/` has one JSON with one LF each. `expected.jsonl` has their ten lines in the form of the set, for `decided` and `today`. `scripts/extend.py` puts them into a copy with their records and corrects `compiled.json`: one entry in `not_run` and the compiler's own words for the refusal with two grounds. Then run `seal.py`. The lines for `sentences.jsonl` are NOT WRITTEN.

The scripts expect a work folder beside the evaluator sources and the tree, with a copy of the set as `E3`.

## Open

- NOT RUN: the ten faults of compiled programs in programs with rules, which the compiler doesn't have yet.
- NOT RUN: the same slips in other places, for example a wide visit under `before-quote`, or a wide C.
- The match with the lists is by place in the source and by words of the titles, judged by me. 43 of 1079 listed edits couldn't be placed, so a match among those can only show by its title.
