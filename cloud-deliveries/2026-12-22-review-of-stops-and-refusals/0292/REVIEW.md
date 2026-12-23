# 0292 · Review: stops at chosen points in programs with rules

**PASS WITH NITS.** All 100 answers and all 100 controls agree with the reference evaluator, field by field. No fault of the evaluator was found.
Use: 5 of the 100 documents as tests of edition 3, together with 7 new ones of this review (KEEP.jsonl, 12 lines).
Correct first: do not use the two models as a source of expected answers. They number visits by another rule than the specification (finding 1). The author's documents don't show it.

## Findings

1. **SOURCE. Author's error, in both models, not in any delivered answer.** They count the visit of a priced site when the expression is entered, before its operands (model_a.py:85, model_b.py:82). The page counts it at the event: "A *visit* counts reaches of the event at that site" (docs/spec/evaluator/CALL.md:3, also :13). CALL.md is among the author's inputs. The two rules differ when a site is entered again before its first event.
   Smallest document: NestH in OWN-DOCS.jsonl. A rule's body is `tuple(call f(x))`, on c.0(c.0(1)). A hold stop at f.t, visit 1. The evaluator stops at the inner tuple: 8 paid, (8,0). By reading the models: they would stop at the outer tuple with 9 paid, (11,2). The models were not run.
   The models share the author's reading, so their agreement could not show this.
2. **SOURCE. Author's error, same place.** A self jump in a selected arm isn't handled: model_a.py:85 onwards passes the arm's frame on, and `invoke` then demands that the last frame is an activation (an assertion). model_b.py:120 drops the last frame, which would be the arm and not the activation. JumpK is such a document. None of the 100 is.
3. **SOURCE. The report leaves open what the page settles.** REPORT.md part 1 says line 51 "does not settle" natural arithmetic, and has no such start. EDITION.md:53 and :55 settle it: work check, work hold, sizing, construction check, full hold, then the hold stop. The evaluator does this. With construction short by 1 at a sum, a hold or commit schedule gives the construction refusal, and only (33,0) is held and released. With work short, or both, it is the work refusal and nothing is sized. With before-quote the stop always comes first.
4. **SOURCE. No head is rejected in any of the 100 stopped runs.** All 54 heads that are tried match at once. The overlap group S007 to S012 stops at the call, before its first head is tried. The mismatch occurs only in the controls, and of those only the ending and the number of rows are delivered. RejectQ closes this.
5. **SOURCE. Duplicates.** The 100 documents are 14 programs and 40 designs. Each design is written two or four times with another natural (1 to 4). C009 to C012 (commit) repeat the rows of C005 to C008 (hold). Equal but for the size of that natural: 45 classes; the extra ones differ by one unit of work in a price.
6. **SOURCE. The direct case is already in the edition.** byte-cases.json, Stop04 to Stop06, stops a ruled call at all three points, and its only head would fail on the input 0. So S001 to S006, S007 to S012 and U001 to U004 add nothing as stopped runs. Neither does my own group Fail. The author did not have that file.
7. **INFERENCE. Silence of the pages, small.** EDITION.md:3 says "reaches of one site". For a priced site it should say "reaches of the event at one site". For an analysis it is the entry (descriptor contract, B11). This is the wording that finding 1 fell over. PROPOSED: say both in that line.
8. **SOURCE. Two things in the author's rows have no counterpart in the records.** The live depth, and the closing order of frames (`abstract_close`). I worked out the depth again from the jumps; it agrees, but that is no evidence from the evaluator. Of the closing order I could check the frames still pending with their number of obtained values, and the cuts. The order in which owners are released was not checked.
9. **PROPOSED. Better than single documents: a sweep.** Take the programs of KEEP.jsonl, run each without a stop, then stop it at every priced visit at all three points. compiler/m2/development/e3_stops.py already does this for programs without rules, and leaves out the three stops of byte-cases.json that need a rule. When compiled programs have rules, add these programs there.

No difference was left to sort as a possible fault of the evaluator. The first runs differed from my own expectation in three places, all mine: a sum in Reject0 (13, not 11); the exact construction deficit 0 when only work is short (EDITION.md:53); and the printed form of a tuple, which has no space.

## How the rows were compared

norm.py turns each `private-event` into the author's event row: place, visit, activation, price row, request, debit, settled pair, paid prefix before, producers of the arguments (from `prepayment`), values, terminal, deficits, releases. Each `private-structure` becomes a matcher line (heads tried in order, place of the mismatch, bindings, chosen head, prefix), an enter, a select or a cut. Every column of every row is compared, not only the last row. The author's one word `tag-or-kind` stands for the evaluator's different reasons.
`norm.page` checks each stream against the pages without the author's answers: the key set at each point, one release, order of the checks, one matcher line per ready call and none after a stop, cuts against open enters, projection, sample, and equal private records under both observers.

## What was run

| Check | Runs | Result |
|---|---|---|
| Author's starts, both observers (replay.out) | 100 | 100 agree: 84 stops (24 before-quote, 20 hold, 40 commit), 8 work, 8 construction |
| Their controls, both observers | 100 | 100 agree: 60 returns, 20 failures, 12 work, 8 construction |
| Rows of the starts | 524 | 442 events, 62 matcher lines (54 matched, 8 unreached), 10 enters, 10 cuts |
| Own documents against hand values (own.out) | 120 | 71 stops, 22 work, 8 construction, 9 returns, 2 failures, 8 document errors, no difference left |
| of these: the missing places (arm, body after bindings, failing head, argument in an open subject, jump) | 40 | each at all three points and without a stop |
| of these: short grants at a call, formation, sum, difference, comparison, get, entry | 66 | before-quote first, then work, then construction |
| Sweep: every priced visit at every point (sweep.out) | 1290 | 84 programs with their inputs and grants, no law broken |
| Planted faults | 22 + 8 + 4 | all seen |

The control plants compare only an ending and a count, since no more was delivered.
The hand values for Arm, ArmIn, Two, Body, Fail, FailJump, ArgSub, Jump and the short grants at a call, formation, sum, comparison and entry stand in EXPECTED.md (its hash in EXPECTED.sha256), written before the first run. Reject, Nest, Op2 and the groups Sub and Get were added later.

## NOT RUN

- The author's scripts. Findings 1 and 2 are by reading.
- The compiler: compiled programs don't have rules yet (compiler/m2/development/e3_offer.py:194 expects "later", "rules").
- Releases of owners, failed output, storage faults.
- A stop beside a none that an analysis returned (structural origin). The author names it too; the page's sentence on it is EDITION.md:65.
- Mutual recursion, let in a rule's body, several offered values.
