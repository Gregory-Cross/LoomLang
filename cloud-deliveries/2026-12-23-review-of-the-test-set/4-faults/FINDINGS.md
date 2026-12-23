# Part 4: forty faults of our own

**Result (SOURCE, `results.jsonl`): the set sees 29 of 40 and misses 11.** All 11 change a record or an answer, and one small document for each shows it (`new-documents/`). By our reading of titles and edits, 20 of the forty were already in the author's list of 757 and all 20 are seen. Of the 20 that were new to it, 9 are seen and 11 are missed. INFERENCE: the set is tight for the faults it was built from and much looser for others.

## Findings: the missed faults

| Fault | Sentence broken | Document that sees it | What the planted program gives |
|---|---|---|---|
| E02 evaluator: S for Add is `{a+1}` only from a=b=3 on | E3-b "S for Add are {a+1} if a=b>=2" | cut-of-work-in-add-of-width-two | exact_width null, not 3 |
| E03 evaluator: Sub with a=b+2 gets the interval [1,a] | E3-b "{a-1,a} otherwise" | cut-of-work-in-sub-two-wider | an interval, not the set {2,3} |
| E06 evaluator: a before-quote stop lists pending primitives innermost first | E3-e "keep pending frames" | stop-before-a-quote-inside-two-operations | first child `a`, not `y` |
| E14 evaluator: a head with one variable and one constructor counts as all-variable in the screen | E3-d "through the first all-variable head inclusive" | the-screen-passes-a-head-that-is-partly-a-variable | exit 0, not 2 |
| E15 evaluator: an else supplies no payment for a call argument | E3-c "A chosen body supplies its own last producer" | an-argument-paid-in-an-else | exit 5, not a record |
| E21 evaluator: an overlong UTF-8 form is accepted | E3-a "nonempty UTF-8 JSON" | a-form-of-three-bytes-that-is-too-long | the text is accepted; only the key then differs |
| C01 compiled: numbers of two machine words are compared from the low word | E3-b sub.natural | sub-of-numbers-whose-low-parts-stand-the-other-way | digits 0, not 32 ones |
| C06 compiled: a none's origin takes the visit of the subject's producer, not the analysis's | E3-c "Preserve structural origin" | an-origin-counts-the-visits-of-the-analysis | visit 1, not 2 |
| C07 compiled: a let's `bound_at_prefix` is its initializer's ordinal | E3-c "the number of Commits when the binding was made" | a-let-of-a-call-counts-all-commits | 3, not 4 |
| C08 compiled: a commit stop inside a subject writes no cut | E3-e "Accept exactly their n cuts" | stop-after-commit-in-a-subject | the cut line is missing |
| C10 compiled: the sample ignores the selection's definition | E3-e, the exact selection triple | the-selection-names-a-definition-too | available 996, not 998 |

SOURCE, further points:
1. C07 and C08 are not gaps of the compiled side alone. The same two faults planted in the evaluator (X07, X08 in `mirrors.jsonl`) pass the set with exit 0 and fail on the same two documents.
2. For C10 the set has `selected-site-name-in-two-definitions`, but `compiled.json` lists it as NOT RUN because it has rules. So compiled programs are blind there. The new document has no rules.
3. `sentences.jsonl` names tests for the sentences of E02, E06, E14, E15, C06, C07 and C08, yet the set misses a plain breach of each. A named test there means that some fault on the sentence was seen, not that each clause is. E21's sentence is marked FRAME, without a test, though the runner does send raw bytes and can test it.

**Correction, PROPOSED:** add the eleven documents. `new-expected.jsonl` has each digest, ending, exit and record digest, or the words of the refusal, for the decided names. The records themselves come from the evaluator. `compiled.json` then needs two entries: the screen document under `not_run` (rules), and the compiled words of the UTF-8 refusal under `words` (they are in `new-expected.jsonl`).

## What was checked

- Forty faults, 22 evaluator and 18 compiled, chosen from the page and the sources. `faults.jsonl` was frozen in `FROZEN.txt` before any planting and before the author's documents, sentence list, `cases.py` or fault lists were opened. Read earlier, as they were needed: the two decided-names files, the set's README and `run.py`.
- Controls: the unchanged evaluator exit 0; the unchanged compiler tree exit 3, 0 failed, 20 NOT RUN.
- Every planted program was built and run on the whole set with rule `decided`. No fault is weak in the sense of breaking nearly everything: the most is 11 documents (E20), then 9 (C16). **Twenty of the 29 seen faults are seen by exactly one document**, so removing or changing one document can open a gap.
- Each new document runs alike on the unchanged evaluator and the unchanged compiled program under both observers (for the UTF-8 one: both refuse). Exception: the screen document has rules, so compiled NOT RUN.
- Each was seen to fail with its fault (`new-results.jsonl`). `page_check.py` compares the members that matter with values worked out from the page by hand; the other members of the records were not checked by hand.
- The comparison with the author's list is by place of the edit (`compare_lists.py`) and by reading titles; the pairs, and five near ones, are in `author-lists.json`.

| Side | seen | missed |
|---|---|---|
| evaluator (22) | E01 E04 E05 E07 E08 E09 E10 E11 E12 E13 E16 E17 E18 E19 E20 E22 | E02 E03 E06 E14 E15 E21 |
| compiled (18) | C02 C03 C04 C05 C09 C11 C12 C13 C14 C15 C16 C17 C18 | C01 C06 C07 C08 C10 |

Which document sees a fault first, and how, is in `results.jsonl`.

## NOT RUN, and limits

- No second round: it was due only if fewer than 3 were missed.
- The documents are small, but not proved to be the smallest.
- Rules in compiled programs, the names of today, and the pinned Windows build.
- The supplied decided compiler tree has no `editions` and no `frozen` folder, and run as it stands it fails every document (134 failures at the control). We ran a copy with both folders added from the bound commit. Its digest is c4a1aac4f0c4ffe54b08d6502bc0c605290844f22f5c630c2a91c31bf10d4766.
- C02 and C12 are seen as a refusal of the program itself (`digit fill`, `Admission shape`), not as a wrong record.

## To repeat

`plant40.py`, `new_documents.py`, `check_new.py`, `page_check.py` and `compare_lists.py` say their arguments in their first lines. EVALUATOR_SOURCES is the evaluator of today with the decided edits. IDs E01 to C18 here are ours; E001, C001 and so on are the author's.
