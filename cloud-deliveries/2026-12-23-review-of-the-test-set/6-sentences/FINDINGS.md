# Part 6 · The list of sentences and its tool

SOURCE means run or read here, INFERENCE and PROPOSED as named. Base for all faults: today's evaluator with the author's decided edits; it passes the 163 (the run says NOT BOUND only). "The set" is `set/run.py evaluator … decided`.

## Findings

1. **SOURCE. The set doesn't notice an evaluator that breaks the decided rule for cases.** Fault Z4: a formed case takes the name of an equal one, so a formed none is `["builtin","none"]`. All 163 still agree. The author's fault E-N4 shares tuples and cases at once and is seen only through a tuple. Correction: new document `a-formed-case-shares-no-name`. It notices Z4.
2. **SOURCE. A compiled program that exchanges the two arguments at every jump passes the set.** In `a1_jump` I wrote `f->cells+(s->arity-1-j)`: 143 ran, 0 failed. No document that a compiled program can run has a jump with two arguments. The evaluator fault T16 (first argument moved before the second is read) is unseen too. Correction: `a-jump-that-swaps-its-arguments` notices both. The sentence "Stage all arguments, …" is marked INSIDE, wrongly.
3. **SOURCE. "Bind all three hooks for each priced event" is tested at 9 of 33 places.** (11 kinds of event times 3 hooks.) No stop at all is asked for at local, literal, case, length, get or sub. I planted 29 faults "this hook is missing at this kind": 24 pass all 163, and each is noticed by one of 24 new documents `stop-<hook>-at-<kind>`. Also unseen: a stop before quote that loses `pending_primitives` (F22a) or `pending_arguments` (F22b); `stop-before-quote-at-literal` and `-at-local` notice them.
4. **SOURCE. Six more faults pass all 163**, each noticed by one new document:

| Fault | New document |
|---|---|
| F07b a repeated choice is reported at its first place | `report-a-choice-declared-twice` |
| F10a a ground is reported although a call has a wrong arity | `a-wrong-arity-precedes-a-missing-grant` |
| F10c the same with an unbound local | `an-unbound-local-precedes-a-missing-grant` |
| F10e the same with a literal outside the pool | `a-literal-outside-the-pool-precedes-a-missing-grant` |
| F11c the body of a dead rule isn't resolved | `a-dead-rule-body-reads-an-unbound-local` |
| F13b `entry` is priced for the definition written first | `the-entry-is-written-second` |

   Today's programs are right on all 32 new documents: the evaluator and the compiled programs agree byte for byte on 28 and both refuse 4. The report was read here; no other new record was worked out by hand (NOT RUN).
5. **SOURCE. 20 rows name `canonical-is-K0` and `hash-is-H0` as tests of records.** Under the decided rule both are refused, so they print no record. They test only "K0 and H0 are labels."; that row claims 114 documents, and only these two notice a program that takes any label (T20). Corrected in all 20 rows. The tests were evidently measured under the names of today.
6. **SOURCE. Rows claim tests for sentences that the decision overturned.** See the next section.
7. **SOURCE. 13 of the 167 reasons are wrong**; a document can test the sentence. See "Reasons".
8. **SOURCE. The tool keeps quiet about several changes** (exit 0, nothing or almost nothing said). See "The tool".

## The old sentences on names (all of them)

Every document named in the four rows A has another record under the decision than before, so it asserts the opposite of the sentence. All four must go from the page; their rows are PAST in `corrections.jsonl`.

| | Section | Sentence | What to do |
|---|---|---|---|
| A | E3-c | With no such seed the first computed zero takes ["formed",k] like any miss. | overturned: also with a seed. Row claims 2 tests |
| A | E3-c | One counter from 1 advances only on committed misses. | overturned: at every formation. Row claims 34 tests |
| A | E3-c | Keep exact natural digits, ordered child names and resolved case tag plus payload name as disjoint durable keys. | overturned: no name is looked up by a key. Row claims 6 tests |
| A | E3-c | A hit keeps the name and records interned true. | overturned twice. Row claims 4 tests |
| B | E3-b | Fresh backing on formation hits too. | there are no hits (row INSIDE, now PAST) |
| B | E3-f | ZeroSeed and ZeroNew separate the two zero names and subsequent ordinals. | false now: both form 1, 2, 3, 4, 5 (run). REFERENCE.md, row ZPLAN 01–05, says the same |
| C | E3-b | row `case.form`: "… one slot even on a hit." | strike "even on a hit"; its tests stay |
| C | E3-b | row `tuple.form`: "… even when content is shared." | strike or say "is equal"; its tests stay |
| C | E3-c | Use pool labels except that any catalogue zero has only ["canonical","natural-zero"], including inside compound keys. | holds for values of the document; strike the words on keys |
| C | E3-c, E3-a | Reuse equal rooted constants first. / Reuse rooted constants first, then install … | hold for the installed constants only; say so |
| C | E3-a | K0 and H0 are labels. | say: the only ones |
| C | E3-e | What is not named here keeps the members that REF gives it, with the changes that E3-e names. | keeps `interned` unless E3-e says that it is gone |

PROPOSED words for the page, with tests: `new-sentences.jsonl`. **For the owner or Claude A:** contract 42, 44 and 50 of the descriptor ("one miss counter", "Every hit preserves the name and counter", "on a hit reuse its durable identity") say the old rule too. The page binds the descriptor by digest, so either the descriptor changes, with its digest, or the page says that the decision goes before them.

## The 28

`sample.jsonl` (rule of the card), `expected.md` (written before any document was opened), `results.jsonl` (97 faults). For all 28 at least one named document fails when the sentence is broken. Named documents that don't notice, or claims that the named ones leave open:

| Line | Named, but no test (or claim without a named test) |
|---|---|
| 2 hooks | two of 33 places |
| 4 FullHold … | K0, H0. `construction_affordable` and `builtin_none` are noticed only by documents not among the six named |
| 6, 20 | K0, H0. For 20 the order of commits is noticed by none of the six named (F20b, F20c), only by others |
| 7 repeats | the place of the repeat (F07b) |
| 9 both names | only a3a-pair; four others notice a3b-pair |
| 10 document first | only mapping and walk bound; not scope, arity, references in sites |
| 11 heads, bodies | bodies |
| 13 top entry | an entry that isn't written first |
| 14 counts from zero | branch position by `report-repeated-branch-number-apart` only, not named; `case-numbers-are-compared-as-numbers` and `an-analysis-that-starts-inside-its-own-subject` noticed none of my five faults |
| 18 reference, contribution, origin | `operand-call-of-an-analysis-is-no-analysis` forms no tuple or case; a bare none is noticed only by others |
| 19 cut, cause, failure | the four named test the cut only |
| 21 compare.wrong-kind | the other two documents have no compare |
| 22 pending stacks (before quote) | runs without a stop are no tests; see finding 3 |
| 23 a3b adds | that a3a lacks rules: only by others; "25" stands in the descriptor |
| 24 out of range | `case-numbers-are-compared-as-numbers` and `report-writes-names-literally` noticed neither fault |
| 27 no Stage at hold | compare and add only by others |

For rows with `and_more` "others" may be among the unnamed ones. The list can't show it: it keeps six names and a number. PROPOSED: keep all names.
Lines 1, 3, 5, 8, 12, 15, 16, 17, 25, 26, 28 are right. In line 8 "after paid transfer" has no fault of its own (NOT RUN); in line 12 only `a-loop-that-ends` tests "even through jumps".

## Reasons

Of the 12, ten are right. "Never reconstruct absent reads." and "A compiled program has one (contract 114)." are wrong. After reading all 167, these a document can test:

| Reason given | Sentence | Evidence |
|---|---|---|
| INSIDE | Binary Add, Sub and Compare wait until … | T01: 1 document |
| INSIDE | Close the child frame when both return. | T02: 20 |
| INSIDE | Never reconstruct absent reads. | T03: 21 |
| INSIDE | Stage all arguments, … replace activation and keep depth. | T16, compiled fault: the new swap document |
| INSIDE | Keep inverse names for evidence. | T14: 25 |
| INSIDE | Keep it through projection. | T15: 2 |
| GUARD | Preflight grouped retains and install only the first complete match. | T17: 9 (second half) |
| PAST | Under a descriptor specifying [case contribution one], a tuple field and a case payload are outside this check as well. | T05: 2. The page says "Retain its field and payload sentence", so it isn't past |
| JUDGE | PROPOSED · A jump leaves no mark in the record. | T07: 2 |
| JUDGE | Bind the symbolic max(0,bits(result)−C) to … | T09: 5; it is the member `symbolic_deficit` |
| WORD | Intervals are inclusive. | T10: 3 |
| SOURCE | What is not named here keeps the members that REF gives it, … | T19: 16. No other sentence says it |
| FRAME | A compiled program has one (contract 114). | `calls-that-wait-for-each-other-until-the-work-ends` reaches it; the runner fails if it runs through (read in run.py, NOT RUN) |

INFERENCE, not in `corrections.jsonl`: "The image handles this before entry, never at compilation." (WORD) is a demand, and the report documents would notice a refusal by the reader. "Empty, missing LF within bounds or trailing data is invalid (2)." (FRAME) needs no long input; what stands in the way is that the runner always sends a sound frame. That calls for a case in the runner, not a document.

## The tool

- **The list covers the page of 3240bc1.** SOURCE: my splitter (`splitter.py`) finds 509 sentences. Struck out letter by letter, only the three head rows of tables, their rulers and the headings are left; no row is missing from the page. Six rows hold more than one sentence (E3 "PROPOSED · …"; E3-b "Write a,b …. j counts …"; E3-e "If such an event …. `deficits` …", "A site joins …. committed_prefix …. outstanding_at_stop …", "**B08 comparer.** …", "`phase` …. `definition` …"), since a sentence that starts with a small letter or a code word isn't split off.
- `tool_trials.txt`, one change each:

| Change | Named | Exit |
|---|---|--:|
| number or formula in a table, punctuation, a comma, case of a code word, a digest, a new row or sentence | yes | 1 |
| target of a link; two sentences or table lines exchanged; a sentence doubled | no (the first two are documented) | 0 |
| **head row of a table (W and C exchanged)**, a heading, a section's name | **no** | 0 |
| a new row that begins `\| Row \|` | **no** | 0 |
| a sentence moved to another section | **no**; MOVED is only printed with `all` | 0 |
| a sentence removed; even an empty page | GONE is printed | **0** |
| the only test's document gone, or its name misspelt | NO TEST | 1 |
| one of several documents gone or misspelt | **no** | **0** |
| a reason that isn't one of the ten; the same sentence twice in the list | **no** | **0** |

  `run.py check` ends 2 when a document is gone, but accepts a misspelt name after `seal.py`.
- Smallest corrections (PROPOSED): exit 1 also for MOVED and GONE; print both; pass over a head row only when it equals the known one letter for letter; report each name in `tests` without a document and each unknown `why`; let `seal.py` refuse them; keep the target in the words of the sentences with a link, since `CASE.md#case-contribution-one` names the rule itself.

## Files and counts

- `corrections.jsonl`: 52 replacement rows. In a copy with the 32 new documents all 52 fit, and the tool says 504 sentences, 346 tested, 158 not, exit 0.
- `new-documents/` (32) from `new_documents.py`. They still need rows in `expected.jsonl` and a review.
- Faults: 97 for the 28 sentences (32 unseen by the set), 21 more in `more-faults.jsonl` (2 unseen: T16, Z4), 1 compiled. The unseen ones are all seen by the new documents (`new-results.txt`).
- To repeat: `make_faults.py`, `more_faults.py`, `plant.py`, `check_new.py`, `compiled_new.py`, `make_corrections.py`, `tool_trials.py`, `splitter.py`.

NOT RUN: compiled faults except the one of finding 2; the 309 tested rows outside the sample, except where a fault here touched them; tests of "k counts from 1 …" in `new-sentences.jsonl` are taken from the old row, without a fault of my own.

Lessons: two things tested by one fault hide a gap, since E-N4 broke tuples and cases together.
New ideas: (PROPOSED) generate the stop documents from the table hook × kind of event, also with `after` at a refused event; keep in each row the fault that proves it, so a list can be checked by machine.
