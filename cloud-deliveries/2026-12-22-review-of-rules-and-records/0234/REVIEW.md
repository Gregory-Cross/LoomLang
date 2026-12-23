# Review of 0234 · short definition of edition 3's evaluation, second text

**Verdict: PASS WITH NITS.** I wrote an evaluator from rules 1 to 24. It gives the same normal record as the reference evaluator on every a3a-pair and a3b-pair start in the repository, and on all extensions below: 0 differences. No rule gave a wrong answer. Findings 1 to 5 are gaps, where the text does not decide a part of the record or of admission. Findings 6 and 7 are references and wording.

Open: findings 1 to 7. None blocks use for results, prices, names and event order. Admission is not defined by the text at all (rule 3 says so).

Words: SOURCE = page or run, INFERENCE = my reasoning, PROPOSED = my suggestion. E3 = compiler/m2/editions/E3/EDITION.md, PI = reference/ocaml/PROGRAM-INPUT.md. EXPECTED.md was written before the arguments were read.

## Findings

A finding and its repair are separate claims. Each repair is PROPOSED.

1. **Minor, gap in the record.** Rule 13 decides the position of `get` under hold, but neither the rule nor RECORD-CONTRACT.md names a phase for it. The reference writes a fragment `PositionCheck` between `FullHold` and `Stage` (run: `let-get`, `G21`, 56 runs of the repository set differed until I added it). Wrong kind has none. Repair: one sentence in rule 13.
2. **Minor, gap.** A refused quote of a ruled *test* leaves a `rule-selection` row `unreached`, before the state `unpaid`. Rule 17 says this only for a ruled call, rule 20 says nothing. Evidence: b15 start G01 at W=5, G06 at W=2. Repair: "also for a test" in rule 17 or 20.
3. **Minor, gap.** Rule 16 uses the locus of an analysis but no rule gives an analysis a visit counter. Rule 6 counts priced reaches only. E3:67 has it ("a run-wide checked visit"). Repair: half a sentence in rule 16.
4. **Minor, gap.** Rule 18 says "record inspected tag/payload positions". It does not say that depth counts from zero, nor that the header of the payload is read for an empty child pattern. The reference has a third access there, `empty-payload-header`. Repair: name the three accesses.
5. **Scope, stated by the author.** Rule 3 defers admission. The table of grounds, the count, "live" in the B14 screen and all document checks are not in the text. I took them from E3:11-15 and E3:75-112. One who has only DEFINITION.md cannot decide a pre-entry report or a tool error. No repair needed if the text is used after admission.
6. **Minor, a page was overlooked.** REPORT section 2 and PROOFS treat a completed test with no truth value as open ("supplies no action for a third returned kind"). That is true of GUARDS.md. But PI:68, an input of the delivery, already says it: a malformed truth value during execution is a tool error, "Exit 2 voids the entire prefix". The reference does so (run of `nontruth-completed`: exit 2; at W=3 the same program is a work cut). The restriction of the theorem is right. Repair: cite PI:68, so that no owner decision is asked for.
7. **Nit, references and wording.**
   - Rules 5 and 16 cite ANALYSIS 51-60 for the bare origin and the closing of subjects. Those lines are the fragment table. The text is at ANALYSIS:102-107, the cuts at E3:67 and E3:128.
   - Rule 20 says "distinct run-wide ready occurrence counter". The author's code counts per written site. The reference also counts per site and already prints `ready_visit`. Say "per written site". It is then no new proposal: the reference agrees with it, also when a test reaches the same guarded call again (guards.log, `nested`).
   - Rule 19 says a self call "may" be a replacement. E3:71 fixes where it jumps. The `replacement` row of RECORD-CONTRACT.md has no counterpart in the reference record.
   - Several new cases name a site and a parameter alike (`p`). A real start refuses that (PI:14). I renamed the sites.

I could not break rule 4 (corrected zero), the prices, the intervals, the order of rules, the producers, or the proofs.

## Special question: same answers as the reference evaluator?

**Yes, on everything I found and made.** SOURCE (runs with the evaluator built at 9485e68).

My evaluator: `deval.py` (rules 4 to 24), `admit.py` (reader and admission, from E3), `normal.py` (reference record to normal form), `compare.py` and `extend.py` (driver). It shares no text with direct.py, machine.py or program.ml. How independent it is: before I wrote deval.py I had seen one reference record (MixB) and the pages. I looked into program.ml only for names of record fields. After the first comparison I changed three things: the comma in the printed tuple, the phase `PositionCheck` (finding 1), the `unreached` row of a test (finding 2). No price, name, order or result changed.

What is compared, row by row: site, visit, activation; operands with name and producing Commit or bare origin; balances; request; deficits; phases; holds; releases; debit; running total; Commit ordinal; result name; interned flag; width interval and deficit image; measured width; position decision; comparison witness; binder; let rows; analysis enter, select and cut rows; matcher rows with rejected heads, failing position, accesses, tentative bindings and selected rule; host stop with prefix, paid and outstanding pair; the end; result or failure payload; selected debit and available pair. Pre-entry reports are compared whole.

What is **not** compared: pending stacks and contribution reads, digit reads other than their number in a comparison, `bound_at_prefix` and other source details, the symbolic deficit, `start_context`, accesses of the projection. The reference drops the supplying payment of a bare none in a formation operand (PI at 9485e68: "`origin` alone"); rule 5 keeps it, so there I compare the origin only.

| Set | Starts or programs | Runs | Differences |
|---|---:|---:|---:|
| Repository, a3a-pair 496 and a3b-pair 399 | 895 found, 895 distinct, 893 without labels | 1790 (both observers) | 0 |
| Smaller grants at event edges and at random | 523 returning starts | 4490 | 0 |
| Full rectangles of grants | 12 small programs | 1059 | 0 |
| Host stops, three hooks at random events | 805 starts | 2415 | 0 |
| Random programs, seeds 1 and 2 | 2000 | 10000 | 0 |
| add, sub, compare on 10 x 10 numbers, 7 grants | 300 | 2100 | 0 |
| Extra, not E3: a2-pair (events, debits, ends only) | 234 found, 169 comparable | 169 | 0 |

Repository runs by kind (both observers): return 1040, work cut 416, construction cut 120, failure 28, host stop 28, tool error 56 (50 by the B14 screen, 6 with several grounds), pre-entry 102 over 21 causes. The exact list is in repo.log. Priced reaches 141159.

Smaller-grant runs by kind: work cut 4700, construction cut 531, return 318. Host runs: stop 2259 (805 before quote, 726 hold, 728 commit), else a cut came first. Random runs of seed 1: return 915, work cut 2767, construction cut 131, failure 190, host stop 997.

**Planted faults** (FAULTS.log). All were noticed.

| Fault | Where | Repository runs that differ | Random runs that differ |
|---|---|---:|---:|
| zero always seeded | my evaluator | 8 | 6 (150 programs) |
| analysis ignores the choice | my evaluator | 52 | 102 (150 programs) |
| pattern ignores the choice | my evaluator | 2 | 22 (150 programs) |
| second primitive position reuses the first | my evaluator | 26 | 27 (150 programs) |
| every catalogue compound seeded | my evaluator | NOT RUN | 60 (300 programs) |
| 2m for 2(m+1) in the price | reference | 384 | NOT RUN |
| con pattern without child takes a full payload | reference | NOT RUN | 1 (300 programs) |

Useful for others: only one repository start (`Bare-unmatched`) notices a pattern match that ignores the choice.

## The other checks asked for

- **Rule 4.** True. E3:59 says "With no such seed the first computed zero takes `[\"formed\",k]` like any miss." Reference: zero-miss gives formed/1, zero-hit canonical/natural-zero, both pay (26,1); the next tuple is formed/2 or formed/1, both pay (30,3).
- **Guards, rule 20.** Compared with b15 on 33 of 42 starts, at every work grant from 0 to the written one, both observers: 1072 runs, 0 differences after finding 2. Order, price (1,0), no assignment, the five closing states, test sites `call.membership(i)`, failure payload. Left out: 6 starts with a result check (rule 20 excludes it) and 3 pre-entry reports. Fault: checks in reverse order gives 314 differences. The b4 route keeps a catalogue zero's label; that is the profile, not the rule.
- **Table of new cases.** All 20 cases of NEW-CASES.json rebuilt as real starts and run: 11 guard-free on a3b-pair, 9 with guards on the b15 route. End, paid, left, sample, result, formed name and selected rule are as stated.
- **Old hand controls.** 10 of 10 as stated: 8 on the reference, 2 guard controls on my evaluator, since the b4 route has no primitives.
- **PROOFS.md.** I followed each step. Termination: every new activation needs a paid Commit with work at least 1; between Commits only finite trees and lists are walked. Determinism and the table invariant hold. The distinct-producer step holds: deval.py checks rule 6 at every call quote and never failed in any run. Conservation is checked in every run. The sufficient-grant claim: 500 returning or failing starts, exact grant against grant plus (11,9003) on the reference: 0 differences after the shift.

## Recount

| Stated | My count | |
|---|---|---|
| 2400 rows, 846 return, 1384 cut, 65 failure, 105 guard failure | same, own counter over SYNTHETIC-*.jsonl | agrees |
| 16622 reaches, 15238 commits | same, from my runs of the 2400 programs | agrees |
| each row's end, paid, remaining | 2100 on the reference, 300 guard rows on deval.py, all equal | agrees |
| 28 written skeletons | 28 | agrees |
| 20 new, 10 old controls | 20, 10 | agrees |
| LINES.md, new files, physical and wrapped at 96 | 63/224, 50/51, 176/202, 231/253, 118/128, 65/77, 21/22; sums 226 and 281 | agrees |
| LINES.md, prior files and 0207 | files not in this repository | NOT CHECKED |
| 144 grant pairs, 288 prefix checks, 7 extra conditions | not regenerated; replaced by my own 500 pairs | NOT CHECKED |
| input hashes | 25 of 35 checked and equal; 10 prior files are not in this commit | 10 NOT CHECKED |
| output hashes, freeze hashes | 36 of 36, 8 of 8 | agree |

The generator inputs came from the author's panel.py (imported for its documents only). The ends and prices came from the reference.

## Quotes and page references

| Quoted or cited | Page at 1ed6404 | At 9485e68 |
|---|---|---|
| E3:59 first computed zero | exact | EDITION.md unchanged |
| E3:11 excludes guards | true (`guard_mode`, `guards` rejected) | unchanged |
| E3:53 intervals, E3:23, 44, 30-31 prices | true | unchanged |
| E3:65 origin of a bare none | true | unchanged |
| GUARDS:9-13, 17, 23-25 | true | unchanged |
| ANALYSIS 51-60 (rules 5, 16) | wrong lines, see finding 7 | unchanged |
| PI:68 malformed truth value | not cited, see finding 6 | unchanged |
| PI, a3b-pair | the page had no a3b paragraph yet | added; it agrees with rules 16 to 18 |

## Usable now

- DEFINITION.md rules 4 to 19 and 21 to 23: as a short text of the evaluation after admission, by readers, compiler authors and reviewers. It is no substitute for E3 or the reference evaluator, and it grants no conformance.
- Rule 20: as a short text of the b15 guard route without result checks. It is no part of edition 3.
- `deval.py` with `compare.py`: a second reference for tests. Also against new starts: `python3 -B compare.py REPO EVALUATOR repo|small|host|random|widths|grants [--seed N] [--count N] [--fault NAME]`.

## NOT RUN

Compiled programs, the probe image, transport faults, result checks (RESULT.md), the catalogue walk above 100000 entries, projections above 200000 nodes (my bound; no counted trial reached it), the author's own scripts as evidence.

Files: deval.py, admit.py, normal.py, compare.py, extend.py, guards.py, delivered.py, a2extra.py and their logs, FAULTS.log.
