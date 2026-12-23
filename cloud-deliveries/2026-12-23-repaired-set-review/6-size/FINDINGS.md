# Part 6 · Is each of the 288 documents needed?

**Verdict: PASS. Keep the set, and give it an order instead of cutting it.** By the known faults and sentences at most 30 documents could go, the smallest set having 258. The runner would gain nothing measurable. A set fitted to known faults loses new ones: in trials it did worse than a set of the same size drawn by lot. Nine documents may go without loss that I can show. PROPOSED: run a core of 44 first, group the rest by subject, and add the ten new documents of part 5 before anyone thinks of cutting.

## 1. The matrix (SOURCE, run)

Rows in the lists: 1356 (757 of the author, 195 collected by the first review's patch, and its parts 2, 4, 5 and 6). They are 1098 different planted programs; I added one, see E087. All 1099 were met by all 288 documents under both observers.

| | Evaluator | Compiled | Both |
|---|---|---|---|
| planted | 831 | 268 | 1099 |
| noticed in some way | 812 | 263 | 1075 |
| noticed by exit or record | 788 | 256 | 1044 |
| noticed only by the number of grounds or the byte in a refusal | 19 | 0 | 19 |
| noticed only by the other words of a refusal | 5 | 7 | 12 |
| not noticed | 19 | 5 | 24 |

- **Planted how.** Edits that fit the decided sources went in as they are. Those bound to today's text were joined with the decided names by `diff3`. Only one, E087, clashes with the decided names: I planted it in today's sources and wrote it again for the decided ones. No row was left out. The author's nine faults on the decided rule are planted in today's sources, together with the author's own decided edits.
- **Controls.** The unchanged evaluators give all stored answers; the unchanged compiled tree fails nothing (262 ran, 26 not run). No program ran into a time-out. All evaluators compile. One compiled fault, C072, gives C text that gcc refuses for 15 documents, so its notice says little.
- **"By number"**: `run.py --own-words` compares that number, so a stranger's evaluator is held to it too. For compiled programs the words are the compiler's own and do count there.

**The author's 757 on the repaired set (was NOT RUN): 745 seen, 12 missed.** All 12 change nothing under the decided names (INFERENCE from the code):
- E262, E263, E264, F19, F21, M087 (evaluator) and C021, C022, C023, C024, C079 (compiled) change the lookup of an equal earlier value, or what is written about it. Under the decided rule that lookup isn't made: the compiled functions return at once, the evaluator skips the index, and `interned` isn't written. Under today's names the six evaluator faults are seen (run); the five compiled ones under today's names are NOT RUN.
- M093 leaves out the closing of an account after a refusal for work. It is unseen under both rules. Two earlier authors argued that nothing written changes; `Core.stop` only sets a state there.

**The other 12 not noticed** are the 12 that the first review named. They are not equivalent, and still open: `builtin-truth`, `case_of-else-form`, `default-declarations`, `form-prim-one`, `name-parameter-repeat-plain`, `null-as-array`, `null-as-object`, `offered-none`, `reader-above`, `reader-true`, `schedule-definition`, `bound-reserved-labels`. For ten of them (all but `null-as-object` and `bound-reserved-labels`) I ran one small document each that changes exit or record. For `null-as-object` my document showed only that the fault lets `null` pass that check. `bound-reserved-labels` is NOT RUN, since it needs a document of megabytes.

**Documents whose evaluator faults are never seen by exit or record** (13): `there-are-no-result-maps`, `there-is-no-guard-mode`, `a-local-fits-one-binder-only`, `child-names-a-site`, `reserved-grounds-have-a-bound`, two on four grounds, and six on the reader. Part of the reason for the reader's: the runner sends KEY `x/x` when Python can't read the document, so an evaluator that wrongly reads it still refuses, for the key.

## 2. Sentences (SOURCE)

504 rows, 347 with tests. All 288 documents are named somewhere. 90 sentences have one document only; 64 documents are the only test of a sentence. 99 rows are cut at six names; I count the six, so my conditions there are stricter than needed.

## 3. Take one away

- 244 documents are the only test of at least one known fault (393 faults hang on one document). Eleven more are the only test of a sentence but of no fault.
- **33 lose nothing singly:** `a-call-has-no-argument-too-many`, `a-case-over-the-empty-tuple-of-the-document`, `a-dead-rule-body-reads-an-unbound-local`, `a-formed-case-shares-no-name`, `a-literal-names-an-entry`, `a-none-from-a-bare-none-names-its-own-analysis`, `a-refused-call-with-rules-tries-none`, `a-rejected-head-leaves-no-binding`, `an-unmapped-number-runs-else`, `canonical-is-K0`, `cut-of-construction-gives-the-work-back`, `cut-of-construction-in-a-case`, `cut-of-work-at-a-local`, `cut-of-work-in-sub-much-wider`, `cut-of-work-in-sub-smaller`, `equal-tuples-in-the-pool-are-refused`, `hash-is-H0`, `names-of-a-length-the-document-has`, `names-of-formed-values-in-analysis-and-rules`, `names-of-tuples-with-the-same-parts-in-another-order`, `no-other-member-in-the-definition`, `operand-in-the-first-rule-of-variables-is-an-analysis`, `operand-of-compare-is-an-analysis`, `operand-of-sub-is-an-analysis`, `prices-of-length`, `reader-64-open-containers`, `report-head-arity`, `selected-site-name-in-two-definitions`, `stop-commit-at-call`, `stop-commit-at-local`, `stop-hold-at-a-compare`, `stop-target-is-not-a-let`, `the-selection-names-a-definition-too`.
- `documents.tsv` has the counts for each of the 288. By exit or record alone 41 lose nothing.
- `binary-has-w-digits` had never been seen to fail by any listed fault; `no-other-member-in-the-definition` and `-program` by none in the evaluator. I planted one for each: all three fail as they should.

**"Loses nothing" mostly means that nobody had planted the fault.** I aimed 33 faults at such documents or at ones that hung on compiled faults alone, knowing the documents, so this is no fair sample. 25 were noticed, 20 of them by exactly one document, and that was the one I aimed at. Eight weren't noticed: some of my edits stood in code that edition 3 doesn't reach, the others I didn't follow up. Of the 33 documents above, nine are the only ones to see such a fault: `a-dead-rule-body-…`, `canonical-is-K0`, `hash-is-H0`, `cut-of-work-in-sub-much-wider`, `names-of-tuples-…`, `no-other-member-in-the-definition`, `operand-of-compare-…`, `operand-of-sub-…`, `stop-target-is-not-a-let`.

## 4. The smallest sets

| Keeps | Documents | Bytes | Lines written out | Records, MB |
|---|---|---|---|---|
| (a) all faults, any notice | 247 | 173,813 | 24,004 | 5.8 |
| (b) all faults seen by exit or record | 237 | 168,241 | 23,617 | 5.8 |
| (b2) the same, and the number in a refusal | 246 | 172,676 | 23,781 | 5.8 |
| sentences alone | 96 | 62,242 | 8,340 | 2.7 |
| (c) a and sentences | 258 | 180,254 | 24,776 | 6.6 |
| (c) b and sentences | 250 | 176,106 | 24,639 | 6.6 |
| the whole set | 288 | 201,198 | 27,738 | 7.0 |

Each is proved smallest, with fewest bytes among the smallest. My own solver does it (`cover.py`: reductions, then branch and bound), tried on 400 small cases against counting all subsets. A second count without it gives the same lower bound for a, b and both of c: the documents that are the only test of something, plus rows without a common document. Names are in `small-set.json`.

**The size is partly circular:** the first review added its 125 documents for faults that the set had missed, so each is needed for "its" fault.

**Held out (SOURCE):**

| Chosen on | Size | Misses among the faults kept back |
|---|---|---|
| a random half, 200 times | 160 (146 to 176) | 22 % (18 to 28) |
| the same, two documents for each fault where there are two | 198 | 16 % |
| nine tenths, 10 times 10 | 232 | 16 % |
| *by lot, tested on all faults* | *160 / 200 / 247* | *20 % / 13 % / 6 %* |
| the author's faults alone, tested on the review's | 148 | 181 of 362 |
| all lists but part 2 of the first review | 186 | 81 of 94 |

The whole set misses 0 of these, but only because it was built from them. The fitted set does no better than the lot, and worse at nine tenths: it drops just those documents whose fault it hasn't been told.

**The thirty of part 5 don't separate the sets.** The whole set and every small one of 246 or more, a and both of c, miss the same ten: F02, F05, F09, F15, F18, C01, C03, C04, C08, C10. Variant b misses F16 too, which only a number shows. So on this sample the 30 documents brought nothing. My aimed probes point the other way: the 258 miss 8 of 25, the whole set none.

## 5. What to keep, and the proposal (PROPOSED)

Kept though they lose nothing singly: rows of the tables of cuts, stops and prices (seven, for example `stop-commit-at-local`); the accepted side of a bound (`reader-64-open-containers`); the plain document beside one that tests the order of two errors or five things at once (`a-literal-names-an-entry`, `report-head-arity`); one document for each kind of equal value; and the nine of the probes above.

| List | Documents | Bytes | Lines written out | Lines of records |
|---|---|---|---|---|
| core | 44 | 39,812 | 6,369 | 1,469 |
| keep | 235 | 154,475 | 20,364 | 1,857 |
| may go | 9 | 6,911 | 1,005 | 128 |

- **Core:** the greedy order by faults, as long as a document adds four new ones, and one document for each of the 15 kinds of ending. It sees 766 of 1075 faults (71 %) and 215 of 347 sentences. It misses 18 of the thirty, the whole set 10. So it is a first look and never a judgment.
- **May go:** `a-none-from-a-bare-none-names-its-own-analysis`, `a-refused-call-with-rules-tries-none`, `a-rejected-head-leaves-no-binding`, `an-unmapped-number-runs-else`, `cut-of-construction-gives-the-work-back`, `names-of-a-length-the-document-has`, `names-of-formed-values-in-analysis-and-rules`, `operand-in-the-first-rule-of-variables-is-an-analysis`, `selected-site-name-in-two-definitions`. Taken away together they lose no known fault, no sentence and no probe (checked). The choice is mine by reading; the gain is 3 % of the bytes. I would leave them in: a new seal and review cost more.
- **Time** (`timing.txt`, two processors, machine shared): evaluator 1.8 s whole, 1.7 s with 258. Compiled 10.5 s and 10.2 s. Time is no reason to cut.
- **Can a stranger use 288?** Yes. They run in two seconds, and nobody reads the 7 MB of records. The middle document has 614 bytes, 201 have at most 700, and most share one frame. Reading all of them is long, but a stranger reads those that fail.
- **Order and groups help more than cutting.** Part 7 found no list by subject and no order from easy to hard. PROPOSED: a member `group` in `expected.jsonl` and a word `core` or a group's name for the runner; a run of a part ends with exit 3 as today. Groups, in the order in which one would build an evaluator: bytes of the document (11), document errors (88), grounds and reports (40), screen for operands (11), plain runs (39), cuts (28), stops (37), runs with analysis (17), runs with rules (17). After 10 documents of the greedy order 52 % of the faults are seen, after 50 73 %, after 100 85 %, after 200 95 %.

## Open

1. The ten documents of part 5 should come in; that matters more than any cut.
2. The 12 refusal faults above still have no document.
3. NOT RUN: compiled faults under today's names, faults with `renamed`, the 26 documents that compiled programs can't run yet, a timed human reading.

## Files

`matrix.jsonl.gz` one row per planted program: `seen` gives for each document two letters, ordinary and linked-exact (`r` exit or record, `n` number in the refusal, `w` words only, `-` nothing). `documents.tsv` one row per document: place, group, order, sizes, faults, sentences, reason. `small-set.json`, `proposed-lists.json`, `later-faults.jsonl` (the thirty, my probes, seven faults under today's names), `numbers.json` (all counts and names), `timing.txt`, `scripts/`. `gather.py` ran the first review's list in `2-endings/faults.py` only to read its rows; everything else there is mine. The scripts are for looking up: E087 for the decided source was added by hand, and the tree for compiled programs is a copy without `frozen/`.
Written 2026-12-23T11:15:09Z.
