# 0237 · Choosing by tag: review of the panel of tests

**Verdict: PASS WITH NITS.** The expected answers are right. All 22 starts run unchanged on the reference evaluator and give the predicted end, result, sample and prices, and the same events and structural steps. The broad panel's table is reproduced exactly from my own templates. As a test of a runtime the panel is weaker than its text suggests: one contrast (T12) does not test what it names, and seven plausible faults pass the 22 starts and the grid of the 33 templates.

**Open.** Findings 1 to 5 before the panel is used as a gate. The eight extra starts of EXTRA-STARTS.json are PROPOSED and need a reader who is not me. No compiled program was run.

Words. *Public*: visible in the projection. *Private*: visible only in the private lines. *Healthy*: the unchanged evaluator. E = compiler/m2/editions/E3/EDITION.md, PI = reference/ocaml/PROGRAM-INPUT.md (lines at 9485e68).

## Findings

1. **Medium · T12 does not test the restart of the heads.** SOURCE: E:69 "Try ordered complete heads from zero each activation". T12 expects the chosen rules [0,0,1] in `T-rule-2`. A matcher that goes on from the last chosen rule gives the same [0,0,1], because the author's chains `a.0(a.0(a.1(7)))` only go up. Evidence (run): the plant "heads not restarted after a self call" changes no byte in the 22 starts and none in 9,801 grid runs (PLANTS.log). The repository has the same gap: none of the 112 a3b-pair starts I ran notices the plant (EXISTING.log), and none of the 74 starts with rules in reference/ocaml/*.json has a self call that needs an earlier rule than the one before (SCAN-RULES.log). *Smallest repair (PROPOSED):* start X8, `f` with the heads `a.0(x) => x` and `a.1(z) => f(z)` on `a.1(a.0(7))`. Healthy 7, with the plant a failure.
2. **Medium · R08 tests a record field, not the fault.** The plant "binding of a rejected head kept" also passes all 22 and the grid. In `R-partial` both heads call the first argument x, so a kept binding holds the right value. *Repair (PROPOSED):* start X6, heads `(x, a.0(z)) => x` and `(y, x) => x` on (9, a.1(7)). Healthy a.1(7), with the plant 9. The repository's own `BN-rejected-deep` notices this plant.
3. **Low · The failure has another shape than the page.** SOURCE: E:116 "failure with held [] and payload containing definition and arguments in order", so `{"held":[],"payload":{"arguments":…,"definition":…}}`. The predictions of starts 15 and 20 write the three members side by side. The contents agree. Values are given as trees, the record prints compound ones as text. *Repair:* wrap the two members and state the translation of values.
4. **Low · "Pay the full formation even on a hit" is claimed for A19 and T17 (report section 1, row 3), but no start has a hit.** All 4 formations of the hand starts and all 13 of the 65 documents at full grant say `interned: false`. The plant that never says `interned` passes everything. *Repair (PROPOSED):* start X5, `⟨⟨p⟩,⟨p⟩⟩`.
5. **Low · The bought event is almost always the entry.** 21 of the 22 starts and the whole grid buy `main.entry` at visit 1. So the linked observer adds only "W−1 after the entry". A sampler that takes the last visit, or reports the initial pair when the bought event never commits, passes everything (E:116, LINKED-EXACT.md:5-6). A wrong tuple price shows only in private lines (starts 7, 19, 22). *Repair (PROPOSED):* X1 (second of three visits) and X2 (the bought event is refused).
6. **Nit · Five contrasts have no line to be checked against:** T01, T02, T04, T15, T16 (jump or call, depth, creator, scope exits). SOURCE: a1_jumps.py says "The records do not say what jumped". The report calls T14 and T15 paper labels, and does not say this of T01, T02, T04 and T16.
7. **Nit · Activation numbers are one lower than in the records.** The model starts with 0 at `main`, the evaluator with 1 (T03, T07). The pages fix fresh activations, not the first number.

## Special question: do the answers follow from the pages alone?

Yes for the 22 starts. I derived result, end, both prices, sample and the ledger of priced events by hand before I opened the predictions (EXPECTED.md), and all agree with the evaluator and the author.

For the 60 contrasts, one line each with page and line in CONTRASTS.log:

| Class | Count | Which |
|---|---:|---|
| Forced by the pages | 50 | all others |
| Fact forced, its word or number is the author's own | 5 | A16 (`outside` for Q-CaseNone), R04 (`variable` probe; the page: a variable reads nothing, PI:147), R13 (the last path is such a probe), T03, T07 |
| Only in the author's desk model | 5 | T01, T02, T04, T15, T16. The rules behind them are on the page (E:71, E:38), but the base number 1 and the scope exits are not, and no record shows them |
| Cannot be told | 0 | |

55 of the 60 values are in the evaluator's records and equal, after the changes of word and number named above. Control: with A03 spoiled the check reports it and exits 1.

## Runs on the reference evaluator

- **22 starts, both observers, 44 runs.** 2,337 comparisons, no difference (CHECK-STARTS.log): 120 events with site, visit, kind, request, balances, deficits, debit, ordinal, value and name; 54 structural lines; 24 transfers. Private lines are equal under both observers. Four spoiled expectations (hand ledger, prediction, event, structure) each make the check exit 1 (CHECK-STARTS-SPOILED.log).
- **Field map.** `def, site, act+1, visit, op, quote, before, after, deficit, debit, ordinal` are `definition, occurrence, activation, visit, event, requested, balances_before, settled, deficits, event_debit, commit_ordinal`. `witnesses` and `origins` are `prepayment[].paid_event` and `.origin`. `enter, select, subject-cut, let, matcher, unreached-matcher` are the lines `analysis-enter, analysis-select, analysis-subject-cut, let-extension, rule-selection` (the last twice). `incoming` is `bound_by_commit`.
- **In the author's records without a counterpart:** depth, mode and creator of 24 transfers, 124 lexical scope rows, 16 `variable` probes, and `result`/`name` of 46 paid entries and calls (there the binding carries the reference).
- **Grid.** 65 documents written again from my reading (panel_own.py), 297 grants, both observers: 38,610 runs in 70 seconds with 4 workers. In all 19,305 starts the ledger adds up, the sample is what the page says and the observers agree.

## Recount

| Number in the report | Stated | Mine |
|---|---:|---:|
| Documents, written sites, heads | 65, 377, 54 | same |
| Runs, projections | 19,305, 38,610 | same |
| Paid events, reached events, most in one run | 94,379, 98,931, 14 | same |
| Returns, work cuts, construction cuts, unmatched | 12,647, 3,971, 581, 2,106 | same |
| Enters, selects, subject cuts | 14,796, 13,533, 723 | same |
| Transfers, matchers, unreached matchers, let extensions | 20,232, 11,952, 423, 3,960 | same |
| Largest number of written sites, distinct programs | 11, 24 | same |
| Hand event rows, contrasts per view (15, 2, 41, 2), first ten 48 | as stated | same |
| Overlap with 0225 | "not established" | NOT CHECKED, that commit is not in this clone |
| "Frozen before the run" | hashes of the frozen files | the hashes hold; the order in time NOT CHECKED, files cannot show it |

With only one document the grid check reports all 19 numbers as different (seen).

## Quotes and line references at 1ed6404

| Reference | What it says there | Agrees |
|---|---|---|
| E 3, 7–15, 19–71, 101–128 | draft for review, binding, forms, prices, jumps, observation | yes |
| PI 14–56, 87, 114–138 | words, forms, linked observer, E3, analysis and rules | yes |
| ANALYSIS 9–27, MATCH 9–19 and 36, UNMATCHED 9–21, CALL 9–33 | transitions, matcher record, failure, prepayment | yes |
| CASE 75–90, TUPLE 9–21 and 45–49, OWNERSHIP 19–41 and 53–68 | contribution one, formation, use-once account | yes; the report rightly keeps the last apart |
| arms.py 3–15, 50–64, 69–98, 103–142; choices.py 1–11, 43–74 | written position, source check, jumps and leaving, pattern tables | yes |
| QUESTIONS.md 3–11 | evidence still due | yes |
| 0225 REPORT.md | | NOT CHECKED |

15 of the 16 bound inputs match their hash at 1ed6404. The sixteenth is the 0225 report. The 24 bound outputs match. Between 1ed6404 and 9485e68 the edition and docs/spec did not change. PI gained lines 126–132 on a3b-pair; they agree with every prediction here.

## Test value

22 evaluators with one fault each (plants.py, PLANTS.log). I chose eight of the faults (the last eight in the log) because I expected them to pass, so the ratio is no score.

| Faults | 22 starts | First ten |
|---|---|---|
| The 8 named in my task | 6 caught, all publicly; not: kept binding, no restart | 3 caught: ordinal as position, held set, unmatched relabelled |
| All 22 | 12 caught, 10 of them publicly | 9 caught, 7 publicly |

- The first ten miss the three faults most typical of choosing by tag: choice ignored in an analysis (only starts 5 and 9), else for an outside subject (4, 5, 6), and an empty child pattern that ignores the payload (14). PROPOSED: run 5 and 14 with the first ten; start 5 notices both of the first two faults.
- Of the 10 faults the 22 miss, the grid catches 3: a constructor head that takes a natural (`R-kind`), a failure written as a cut (`R-subject-failure`), a construction stop shown as work.
- **Seven pass both the 22 and the grid** (33 templates × 297 grants, linked-exact): no restart (X8), kept binding (X6), last visit sampled (X1), initial pair for an unreached purchase (X2), only the innermost pending subject cut (X3), `interned` never said (X5), arguments of a self call written straight into the parameters (X4). The 32 samples have the same shapes and were NOT RUN with plants.
- Each named extra start notices its fault. For X4 the evaluator with the plant stops at its own check of holders; a runtime without that check would return a.1(9) in place of a.0(7) (INFERENCE).
- **If only one start is added: X8.** It has six events, and the repository has nothing in its place among the starts I searched.

EXTRA-STARTS.json has the eight starts with my answers. I added up X5 wrongly at first (17 instead of 18 work).

## What can be used now

- **Reference evaluator:** all 22 now, as they are. The labels K0, H0, B0 are only labels (E:11).
- **Compiled runtime:** the 12 without rules (1–9, 17, 19, 21) pass the front end today: reader, lowering and emitted C (CHECK-LOWERING.log). Missing are their expected streams with digests for both observers in a table like a1_jumps.json, and a native run on Windows. NOT RUN here. X1 to X5 have no rules either and pass the same front end (run by hand, no log).
- **Blocked:** the 10 with rules (10–16, 18, 20, 22). calls.py:107 refuses them: "rules not supported yet". They, with X6 to X8, are ready answers for whoever installs rules.
- **Overlap.** Existing starts already notice "choice ignored" (10 starts, among them a3b/Bare-unmatched) and "outside takes the else" (6, among them mixed/BareArg). a1_jumps.json has jumps and later visits. New from the panel are above all the small starts on rules.

## NOT RUN

Native build, native images, Windows, the probe image, host interruptions, storage or sending faults, the author's scripts, plants against the 32 samples, "ordinal used as written position" against the existing starts (the loop with that fault did not end within my limit).

Lessons: a test that names a fault counts only after the planted fault has changed its answer; T12 and R08 look right and catch nothing.
New ideas (PROPOSED): for the rule tests to come, ask of every loop that its chosen rules go down at least once, and that the bought event is at a middle visit. A script can check both on any start file (scan_rules.py does the first).
