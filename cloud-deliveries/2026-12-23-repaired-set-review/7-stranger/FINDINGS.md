# Part 7 · The stranger: verdict and facts

**Verdict: yes, a stranger can judge an own evaluator with this set.** I wrote one in Go from the page, the contract and PROGRAM-INPUT.md, with the form of the records taken from the stored records. Four rounds of the runner took it from 140 failed documents to 0. The README tells the command, the exit and the best result in the right place. Six of its statements are wrong or lack something needed; `README.patch` corrects them. The larger lack isn't the set's: the page doesn't name the members of a record.

Source: `evaluator/` (Go, standard library only, 2,161 lines with formatting, more than the 1,200 asked for, because analysis and rules are in it too: it does all of edition 3). Order of work, times and rounds: `diary.md`.

## Answers to the questions

**1. Which command, which exit, what is the best.** SOURCE (run). `run.py evaluator PROGRAM DIGEST decided --own-words`, exit 3 and `NOT A PASS: nothing that a program can compare differs, but a person must judge what stands under READ above`. 288 ran, 0 failed, also with `renamed`. PASS is impossible with own words; the README says so under "Words of a refusal", and the runner's usage says it too. Without `--own-words` the same program gets exit 1 with 123 documents failed.

**2. A partly finished evaluator.** Usable. Names at the end run only those. There is no list by subject, no order from easy to hard and no way to stop at the first failure. The first words of the names serve as subjects (`cut-` 22 documents, `stop-`, `report-`, `reader-`). A first run with a program that can do nothing gives 1,710 lines, 117 kB. A choice by contents works: 196 documents have neither analysis nor rules (command in the patch). Each document shows only its first difference, and one mistake failed 105 documents at once.

**3. What can be learned only from the stored records.** SOURCE (`tools/words.py`, a search for whole words). The records have 214 member names. 50 of them stand neither in EDITION.md, descriptor.json, BYTE-CASES.md, byte-cases.json nor PROGRAM-INPUT.md, nor in `docs/spec/evaluator/`; nor do 20 fixed words. The first review's three (`width_evidence`, `order_witness`, `child_sites`) are three of the 50. A word that is found may still not be explained there, so 50 is a lower bound.

- Member names: alpha, analysis_site, analysis_visit, argument_reference, b8_price, balances_before, binary_digits, branch_position, child_sites, commit_ordinal, committed_prefix_after, committed_prefix_before, contribution_reads, deficit_image, digit_reads, exact_deficit, exact_width, first_difference, formals, gamma, held_account, holds_consumed, holds_reached, holds_released, in_range, latest_debit, left_width, limiting_scope, method, natural_add_price, natural_sub_price, obtained_reference, operand_headers, order_witness, payload_source, pending_arguments, pending_construction, pending_loops, pending_primitives, position_check, possible_widths, price_row, result_source, right_width, size_pass, symbolic_deficit, trail_prefix, unreserved, width_evidence, work_affordable.
- Fixed words: the `access` words argument-contribution, empty-payload-header, field-slot, index-value, operand-header, pattern-header, pattern-payload-reference, payload-reference, subject-header; the `kind` words admitted-empty-tuple, admitted-none, constructed-difference, constructed-sum, field-slot, order-case; the `route` words natural-add, natural-compare, natural-sub; the two texts of `expression`.
- Forms that I learned only there: `primitive` lacks `position_check` in a paid compare of two naturals and has it everywhere else. Its `route` is `natural-add` or `natural-sub` at a hold, but `unreached` at the hold of a compare or of a wrong kind. `pending_loops` (always empty; edition 3 has no loop) and an empty `pending_primitives` stand only in a stop before the quote; otherwise `pending_construction` and `pending_primitives` are left out when empty, `pending_arguments` never. `arity` stands in the header of an operand of length, not of get. `deficits` is null before the quote. Digits are read lowest first in the size pass, both operands at each index.
- One place where the page misleads: for sub with a < b it writes the width as {1}, as it writes the sets of add, but the record has an interval. The descriptor's `S` doesn't tell sets from intervals either.

**4. `--own-words`.** It works. 123 documents, 244 refusals. All could be judged; the document's name and the sentence help as much as the stored words. The two numbers that it demands, the count of grounds (15 documents) and the byte (9), are fixed by the page and by PROGRAM-INPUT.md; mine were right at the first run. It demands nothing that the page leaves open.

- Stored words that mislead a stranger: `there-is-no-reading` ("has the B8 pool or a B13 reading, not both") and `there-is-no-statement` ("belongs to a start with a reading") give a reason of older editions; the page just doesn't admit the member. `reserved-grounds-have-a-bound` says "the walk ... reached its bound of 100000 entries", but the document has 18 entries and breaks the bound of the grounds. Terse but fine: "expected reserved roots" (the member is missing), "empty natural backing", "no priced event".
- Wrong reasons on purpose: a script put 12 other messages in place, and I didn't know where. The runner ended with exit 3 and named none, which is what the README promises. Reading the list I found all 12. The swaps were coarse. One same word for everything: the runner prints `the same words answer for 90 different refusals`, and fails the 24 documents with a number. A message that holds every number from 0 to 2,999 gets past the comparison of numbers (exit 3), but a person can't miss it.

**5. Planted faults.** Each was found, and the message named the line, the event, the site and the member.

| Plant | Failed documents | First message | Clear? |
|---|---|---|---|
| get costs one more | 12 | `(get at d.g): /attempted_debit/0: expected 3, found 4` | yes |
| compare costs one more | 17 | `(compare at d.a): /attempted_debit/0: expected 24, found 25` | yes |
| a formed zero gets the name of the document's zero | 8 | `/fragments/5/reference/0: expected "formed", found "canonical"` | yes |
| open subjects cut from outside in | 2 | `(analysis-subject-cut at d.y): /occurrence: expected "y", found "x"` | yes |
| deficit of construction lost in a cut for work | 2 | `(tuple at d.x): /deficits/1: expected 2, found 0` | yes |
| one site at two places accepted | 2 | `accepted, though it must be refused` | yes, with the sentence |
| no screen for analyses as operands | 11 | `accepted, though it must be refused` | yes |
| byte of the reader one too small | 1 | `the refusal must name the number 277` | yes |
| a choice name redeclared twice counted once too few | 1 | `the refusal must name the number 5 ... found '4 ...` | yes |
| exit 1 for a refusal, no word, noise on standard output, no LF at the end | 123, 123, 123, 167 | said in words each time | yes |

The sentences under a failure are the first three of the page that the document tests, not those of the event that differs. For a wrong price in `compare-33-digits-...` they were about reserved constants. When a count of grounds is wrong, the table of endings files the refusal under `document error`, which doesn't help.

**6. The rest.** SOURCE (run).

- `renamed`: my evaluator is unchanged by it. A table of the stored answers matched in the plain run (4 documents tried) and failed all 4 in the renamed run, as the README says.
- DIGEST: right one, bound; wrong one, exit 1 and "Nothing was run"; `-`, exit 3 with NOT BOUND.
- A `#!` wrapper: everything runs, exit 3, `NOT BOUND: the program is a script, and its digest doesn't bind what it calls`. README and runner both say why. A compiled wrapper isn't noticed: no NOT BOUND, though the evaluator behind it isn't bound. INFERENCE: no harm for own words, which never pass, but the README should say it.
- Python 3.11, 3.12 and 3.13: same result. Older ones NOT RUN (none here).
- An evaluator that hangs costs 40 s for each document (20 s for each observer, one after the other).

## The statements of README.md

Checked by running, and right: the commands for digest, evaluator, compiled (exit 3, 262 ran, 26 not run) and check; the call, BYTES and the end of the input; exit 0 and 2; empty environment; 288 documents, one LF each; exit 2 for a changed page, and that nothing passes with page and descriptor away; the usage for a wrong command; seal.py after a changed page; `cases.py` (83 cases, 0 wrong). NOT RUN: a real PASS (no reference evaluator was judged in this part), and sealing after a changed descriptor.

Wrong or unclear, each corrected in the patch:

1. `python3 -B sentences.py EDITION.md` fails where the set stands (FileNotFoundError). It must be `../EDITION.md`.
2. The example of a failure can't come out so. With compare one too dear the runner prints `/attempted_debit/0`, not `/fragments/0/requested/0`, since members are compared in the order of their names.
3. "A sentence names at most six documents": 18 sentences name more, one of them 36.
4. "KEY is `x/x` when the document can't be read": `reader-no-surrogate` can't be read and gets `R304/F28`. Five others get `x/x`.
5. The first command to see a document (`json.tool`) refuses six documents that aren't JSON. The README doesn't say so.
6. Nothing says that the form of a record must be learned from the stored records, how to begin, or how long the first output is.

## Beyond the set

SOURCE (`tools/fuzz.py`). My evaluator and the built reference with decided names were compared on changed documents of the set and on newly grown programs: exit, every byte of the records, count of grounds, byte of the reader, and whether the refusal came from the screen. Seeds 1, 2 and 7 (the last with the delivered source): 2,719, 23,078 and 2,884 documents, 0 differences. With the fault of the zero name planted, the same script reported differences 19 times in 950. INFERENCE: for the starts that such changes reach, the page plus the stored records fix the behaviour, and an evaluator that satisfies the set is right beyond it. It is evidence, not proof: one evaluator, one author, small programs.

## PROPOSED for run.py (no patch)

1. A last block that counts equal first differences without their line and site: `105 documents: /start_context is too much`. This would help most. It turns 1,400 lines into five.
2. A subject and a step from 1 to 5 for each document in expected.jsonl, and `--subject NAME`.
3. `--first` to stop after the first failed document.
4. Under a failure, print first the sentences that name the event (`compare.same-width` for a compare).
5. Compare `fragments` before the members that follow from it, so that the cause comes first.
6. No traceback when the output is closed early (`| head`).
7. For the owner of the page: a table of all members of a paid event, as E3-e already has one for the lines between the events.

## Open

- A person's time for the 123 refusals is a guess (15 to 25 minutes).
- The page's place for the members of a paid event is the source of the reference evaluator. Whoever freezes the edition should know that the stored records are, in fact, the definition for 50 names.
