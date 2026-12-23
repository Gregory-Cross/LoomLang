# Review of five results on numbers, starts and names: 0303, 0310, 0306, 0307, 0308

| Card | Commit read | Subject | Verdict | Use it for | Correct first |
|---|---|---|---|---|---|
| 0303 | `9b032cf3` | integers as two rows | **PASS WITH NITS** | exact integers in edition 3, with exact prices, where the inputs are known to be integers | say what each function does with a wrong shape: some answer it with a sound-looking integer or order |
| 0310 | `4152aa33` | fractions | **PASS WITH NITS** | exact fractions, with exact prices; its functions refuse wrong shapes themselves | the sentence on checking and computing: true only for that certificate with that multiplication |
| 0306 | `ee947f7e` | R(4,4) = 18, second text | **PASS WITH NITS** | the mathematics; the program as a second checker | the text (for insiders, one false sentence); its controls never reach one of the tests |
| 0307 | `6a3655e9` | names by order, 40 expected records | **PASS WITH NITS** | frozen answers for the changed evaluator, together with the 16 records added here | one reading to be confirmed by the owner, then the pages |
| 0308 | `54afde69` | the starts that were not bound | **PASS WITH NITS** | 2,630 bound runs of the evaluator | don't take its 1,122 or 138 "tests worth keeping" as such: 13 of its starts are enough |

**No result is returned. We found no wrong number in any of them, and no fault of the reference evaluator.** What has to be mended is mostly what the texts say about the results.

**Still open**
1. *Owner (0307):* does a value formed equal to a value **of the document** (a number in the pool, zero, the empty tuple, none) also get the next number? The author, the Lean translation and we read the decision so: "the k-th value formed is value k". The pages still say otherwise (E3-c; `names.zero` in the descriptor). 10 of the 40 starts and 3 of our 16 hang on it. Lean (PROPOSED): yes; the other answer keeps a comparison of contents at each formation.
2. *Owner (0306):* the yes to publish. Our advice (PROPOSED): the start of review 0268 with the mathematics of 0306 (part 2).
3. *Claude A (0303):* a guard at the entry of the integer library, as 0310 has one, or only a stated condition on the inputs? Lean: a guard, since 0310 shows that it works; the one tried here costs from (31,2) for each input and nobody else has reviewed it.
4. *Claude A (0303, 0310):* let multiplication climb along the smaller factor. mul(3, 2^127) costs (139,537; 17,552), mul(2^127, 3) costs (3,521; 549). This also decides part of the question on checkers.
5. *Everyone:* no start that we know of, the edition's own included, has a rule head that fails at the third position or later. `0308/probe.py` holds one.
6. NOT RUN: the pinned Windows build; programs with rules as compiled programs (not supported yet); compiled runs of 0303, 0306, 0308 and 0310; any proof by a proof assistant except the Lean branch, built here for 0307.

**How it was done.** One reader for each card, apart from the others: expectations first (`EXPECTED.md`), then the author's evidence, then own checks with planted faults. The authors' scripts were read, never run.
I read each review, sent the one of 0310 back once (only three of its ten prices had been worked out by hand, and one statement went against its own table), and repeated the decisive points with my own programs: `shared/second_look_*.py` and `.out`.
SOURCE = read or run here, INFERENCE = concluded, PROPOSED = advice. Details: `REVIEW.md` in the folder of each card. The evaluator was built with `shared/build_reference.sh` of the branch `claude/cloud-2026-12-22-review-of-stops-and-refusals`; its sources equal their locks and the bound capture of suite b14 came out equal.

## 1. Integers and fractions (0303, 0310)

**Shapes.** INFERENCE, each step of the proofs checked: there is exactly one shape for each integer and one for each fraction. Zero is only `zrow.0(0)`; `zrow.1(0)` is −1; a fraction is a pair in lowest terms with denominator at least 1, zero only with denominator 1.

**Runs** (SOURCE, reference evaluator, against own programs)

| | 0303 | 0310 |
|---|---|---|
| random calls | 4,000 (3,440 distinct) | 2,400 |
| of them with wrong shapes | 1,803 | 1,139 |
| systematic calls | 4,528 | |
| different answers | 0 | 0 |
| prices by hand | 12, all right; one, (51,7), was known from the report | 10, all right; one not blind; 9 more by an own meter |
| author's predictions | 1,270 agree | 631 agree, work, construction, events and result |
| planted faults | seen | seen |

**What is promised for a wrong shape, and is it kept?**
- 0303 promises nothing, so it breaks nothing, but it does not say what happens. For a payload that is no natural: `mul(0, x)` = 0; `cmp(x, negative)` = "greater"; `fromnat(-4)` makes a wrong value and `size` of it is −4; `div(x, 0)` hands x back. Most others give none, or none inside a value whose outer tag is that of an integer. Complete table: `0303/REVIEW.md` c.
- `check` of 0303 is said to give 1 or 0. On wrong shapes it can also give none (509 of 3,840). It never gave 1 there, and by reading it can't.
- 0310 promises a refusal for each kind of wrong shape and keeps to it: an unreduced fraction is refused by every operation, and brought to lowest terms by `q_read` alone, as said. Only the entry is lax: extra fields of a command are ignored.

**Does checking cost more than computing?** Not in general.
- The author's sentence is about one certificate and 98 small claims, and is true there (SOURCE). It must not be read as a law; the report itself says that it is no lower bound.
- It hangs on the multiplication too. With products that climb along the smaller factor, the same certificate beats the calculator in work and construction when the common factor is much wider than the result (from about 32 bits).
- Another certificate, the quotients of Euclid's algorithm, costs less work on random sums from 32 bits: 0.85 to 0.93 of the calculator from 64 to 1,024 bits, with 1 to 7 % more construction. If something can be cancelled, it costs about half, in both. My repetition with 12 sums of 64 bits: work 0.88 to 0.92, construction 1.00 to 1.04; of 1,375 claims, 5 of them right, none was judged wrongly.
- INFERENCE: edition 3 has no price for a multiplication as such, so checking and computing both grow with the square of the width; only the factor between them can be won. Not proved: any bound for all operands. Above 128 bits the prices come from the reader's meter, which equals the evaluator wherever both ran. A better calculator could win some of it back (NOT RUN).
- In 0303 the check of a division saves work for wide quotients (0.73 to 0.87), mostly not construction; the three claims of the report on it are right as stated.

The seven harmonic sums that the author could not finish (a limit on the size of the output) ran here, with the predicted values and prices.

## 2. Eighteen points (0306)

- **The text.** INFERENCE: both halves of the proof are right and complete. False is line 42 ("reject means return 0, not stop"): a cell of 2^1000000 stops the run. Lines 24 and 54 don't say that the table in the file is the one of section 1 (it is). "NOT RUN" over a hand proof reads as "not checked". The commands can't be followed by an outsider. Replacements stand in `0306/REVIEW.md`.
- **The answer 1** proves, if the evaluator keeps to its rules, that the table in the document is a colouring of the pairs of 17 points without a one-coloured four. R(4,4) ≥ 18 then follows by one step by hand. It proves neither the upper bound nor that the evaluator is right.
- **No wrong table was accepted.** 58 chosen tables and 400 random changes on the evaluator, all as an own checker says. The hardest: symmetric, all sums 8, no four of 0s or 1s, but 18 cells hold a 2. It is refused, by exactly one test. A table with exactly one four in each colour and all sums 8 was not found (search capped).
- **The gap is in the evidence.** Of the author's 5,487 controls only 4 get past the sum test, and none is refused by the test for 0/1, diagonal and symmetry. With that test switched off, all controls answer as before.
- **Which one for the public?** PROPOSED: the start of review 0268 (187 sites, work 105,562, record 110 MB; 0306: 378 sites, 667,607, 426 MB), with sections 1 and 4 of the text of 0306 and a new section 2, drafted in the review. The answer 1 says the same in both; the shorter one is its own readable form. For a wrong kind it answers none instead of 0, so say: only the answer 1 counts.
- **Missing for that:** the corrected text, how a reader gets the evaluator, two more shown controls (the hidden table, a table wrong only below the diagonal), the owner's yes.

## 3. Names by order (0307)

SOURCE. The 40 expected records were compared byte for byte with four witnesses made here.

| Witness | Agrees |
|---|---|
| the Lean branch, built here: names in its own new run | 40 of 40 |
| its `translate`, which goes from the new record to the old one, extended to whole lines: gives today's record | 40 of 40 |
| an evaluator whose formations never look an equal value up (a test tool) | 40 of 40 |
| compiled programs with the same change (a test tool) | 35 of 35 without rules |

**Differences by kind: author's error 0, translation's error 0, silence that divides the witnesses 0, format 0.** The one silence on which all agree is open point 1. My own check (`shared/second_look_0307.py`): 99 formations are named 1, 2, 3, ... in order, and nothing but names and `interned` differs from today's records.

- The 40 are today's records with other names, not records written independently. A fault of today's evaluator in a price or a visit would stand in them too.
- 19 of the 40 change no name: 12 only lose `interned`, 7 don't change at all. Missing were a stop between two equal values, rules with a changed name, a failure with two equal arguments, a value equal to the input, and the ordinary observer. 16 starts for these are in `0307/EXTRA-*`; their names were written down by hand before the run.
- `ready-visit/` mends an older desk model. It is right but belongs to the question of visits, not here.
- PROPOSED, before freezing: confirm point 1 and that the spelling `["formed",k]` stays, then change E3-c, the descriptor's `names` and PROGRAM-INPUT.md.

## 4. The starts that were not bound (0308)

- SOURCE. The 200 runs drawn at random agree in every field, the digest of the record included; so do all 2,630, and 200 others that I drew. An own evaluator written from the pages agrees with the records of all 1,315 starts, 8,546 lines.
- The comparison that the author left open can be made: of the 7,399 predicted lines all agree except in 34 starts, for two silences of the pages that have since been filled.
- **How the tests were picked:** by labels (form, place, row that stops), one start for each label. For 463 of the 1,122 the label is the name of the start, so the rule keeps them by definition. It never asks whether a test finds a fault.
- **Do they find faults?** 63 effective faults were planted in the evaluator:

| Tests | Starts | Faults found |
|---|---:|---:|
| the edition's own files | 1,005 | 60 |
| all of 0281 and 0282 | 1,315 | 44 |
| kept by the author | 1,122 | 44 |
| quick suite | 138 | 41 |
| 138 drawn at random | 138 | 31 to 41, mostly 37 |

- **What tests something that our own files don't?** Mainly the rules: 356 lines of rule selection against 25. Two faults are found only there. 13 starts keep all that: F006, F021, F031, S007, S013, S049, P127-F, P227-F, P230-C, P236-C, P435-F, P454-F, P159-C. The rest adds 166 pairs of forms and some places to stop, which may matter for compiled programs. By class: `0308/REVIEW.md` d.
- What this can't see: faults that nobody thought of, the reader of documents, and the compiler. A test must compare the digest of the whole record: the fields that the author compares show only 28 of the 44.
- "Closes the historical gap" is right as worded, since its limits stand beside it.

## 5. My second look

| Script | What | Result |
|---|---|---|
| `second_look_0303.py` | 300 random calls, the wrong shapes named above, the two products | 0 different |
| `second_look_0310.py` | 300 random sums; 1,375 claims to the checker with quotients; 12 sums of 64 bits | 0 different; none judged wrongly; planted (quotients not looked at): 20 wrong claims accepted |
| `second_look_0306.py` | own tables, own check by all 2,380 four-sets, both programs | 2 right tables get 1, 15 wrong ones 0, in both programs; planted (no pair ever fits): 12 wrong ones accepted |
| `second_look_0307.py` | the 40 records | 0 faults; planted seen in 25 of 25 |
| `second_look_0308.py` | 200 other runs | 0 different; planted seen in 198 of 200 |

Lessons: a wrong input tests only the first test that refuses it; count which test refuses each control, and compare a chosen set of tests with a random one of the same size.
New ideas: PROPOSED, for every checker deliver one hardest wrong input for each of its tests, which only that test refuses; keep the evaluator with the 64 planted faults of `0308/faults.py` as a gauge for new tests; try the quotients of Euclid's algorithm as the certificate for fractions.
