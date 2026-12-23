# 0287 · Review of two hundred stops at chosen points

**PASS WITH NITS.** All 220 documents behave on the reference evaluator as the author says, under both observers. No difference in any field compared. Nothing in the answers needs a correction before use.
Use the documents and answers as stop tests of edition 3. Take the smaller set in KEEP.jsonl, since many of the 200 repeat each other. Don't use the two paper models for failures or for compound results (finding 4).
The two gaps the author names are now filled by 42 small documents of mine. No fault of the evaluator was found.

A stop has three points: before the quote, after the full hold, after the Commit. A place is definition, occurrence, visit. "Paid" counts Commits.

## Findings

1. **Answers and tapes agree with the evaluator.** SOURCE (`check_author.out`). 26 donors without a stop: 886 rows, 12 fields each, no difference. They end in 21 returns and 5 failures. 220 documents: 200 stops, 5 returns, 15 refusals; 6,529 rows. The comparison covers ending, cause, place, point, prefix, pair, W, C, outstanding pair, its one release, sample, final balance and cuts in order.
   How the rows map to the records: one tape row is one `private-event`. `available_after_settlement` is `settled`; `release_once` is `holds_released`; `subject_cuts` are the `analysis-subject-cut` lines. The author's `context` is checked by walking the written programme beside the records. The operand, argument, field and payload frames are also compared with the record's pending lists.
   For the last row of a stop before the quote the author's `price` and `planned_row` are forecasts. The record rightly has neither. They were compared with the run without a stop.
2. **The 20 controls do as the author states.** SOURCE. Unknown definition, unknown occurrence, a let as target: exit 2, no record, both observers, five each. Visit 99 of a known place: the run goes to its end, five times. This is EDITION.md E3-e, "Reject an unknown or structural target" and "A legal target or phase never reached causes no stop".
3. **NIT · The panel is narrower than 200.** SOURCE (`coverage.out`, `keep.out`). The author's coverage table and special places are right, counted again. But 184 of the 200 stops are in one programme shape (S01 to S10). By shape, place and point there are 105 different stops. 19 are the same stop before the entry's quote, and 10 the same read `loop.oldN`. The donors S11 to S30 and S44 are stopped only before entry, where no part of their programme has run. So the 200 have no stop inside the tuple of S26 to S30, and none at the call of S21 to S25 that no rule matches. The report says the latter openly, the former not.
4. **NIT · Both models write two public forms wrongly.** SOURCE. No answer shows them, since no answer ends so. For a failure `model_a.py` and `model_b.py` give `definition`, `arguments` and `held` side by side. E3-e and the evaluator have `held` and `payload`, with definition and arguments inside `payload`. For a compound result they give a nested list. E3-e and the evaluator give text, for example `⟨2,option.1(1)⟩`. The two models agree there with each other and not with the edition. Correct both before anyone draws answers from them. Smallest documents: `NORULE-unscheduled` in GAP-DOCS.jsonl, and M192 (S26) with its schedule removed.
5. **A difference of writing, not of meaning.** INFERENCE. The author's rows give the entry activation 1. The evaluator's entry event has `activation: null` and names activation 1 in its Commit.
6. **Gap 1, later visits: filled.** SOURCE (`gaps.out`). Ten classes at visit 2, three points each, 30 documents `LATER-*`: one function called twice. All as written by hand in EXPECTED.md. The eleventh class, the entry, can't have a second visit. The author also says so.
7. **Gap 2, a callee stopped while a caller's subject is open: filled.** SOURCE. OPEN1: one open subject. OPEN2: two, in two definitions. OPEN3: the same analysis site open twice, by recursion. OPEN4: a self replacement below an open subject. Three points each. The cuts come innermost first and each names the activation that opened it, as E3-e B08 asks ("exactly their n cuts in reverse nesting order"). OPEN4 was added after EXPECTED.md; its numbers were set by hand before its first run.
8. **A ready call without a matching rule.** SOURCE (`gaps.out`, `NORULE*`; the author's own S21 programme in `coverage.out`). At each point the run is interrupted. It has no rule line and is no failure, also after the Commit. E3-e: "A ruled call interrupted at any of these boundaries gives no matcher line."

| r has one head, option.1(()); x=1 | paid | pair | outstanding | end |
|---|---:|---|---|---|
| before the quote | 2 | [2,0] | [0,0] | stop |
| hold | 2 | [2,0] | [1,0], released once | stop |
| commit | 3 | [3,0] | [0,0] | stop, not failure |
| no stop asked for | 3 | [3,0] | – | failure, r and [1] |
| W=2, stop before the quote | 2 | [2,0] | [0,0] | stop |
| W=2, stop at hold or commit | 2 | [2,0] | – | cut on work, rule line `unreached` |

   As the subject of an open analysis the same rows hold, with one cut at each stop. The failure has no cut (E3-c: "No subject-cut on failure").
9. **PROPOSED.** Take GAP-DOCS.jsonl into the tests of edition 3. The edition's own trials Stop01 to Stop12 have a call without a rule at the three points, but no open subject, no second visit, no self replacement and no W shortage at the asked point.

## For the compiled comparison

COMPILE-SELECTION.json names 79 documents without a definition by rules: 11 of the author's as they are and 68 in COMPILE-DOCS.jsonl. The emitter `a1_emit.emit` takes all 79 (only its text was made).
- Only 11 of the author's documents have no rules, and all 11 stop before entry. The others have the ruled `loop`, which is used, so it can't just be removed.
- The profile need not change. The emitter refuses rules, not a3b-pair. An analysis needs a3b-pair (E3-d: "In a3a-pair count one missing row at each written analysis").
- 26 documents `M…-ROOTED` write the two rules of `loop` as an analysis of its first parameter. Place, point, outstanding pair and cuts stay. Prefix and W grow by one for each activation of `loop`, for the one added read. Checked on the evaluator.
- 42 are my own: `LATER-*` (a3a-pair) and `OPEN*` (a3b-pair).
- All 18 paid classes occur at all three points. The numbers are in `compile_selection.out`.

## KEEP

KEEP.jsonl has 156 lines: 54 of mine, 98 stops of the author, 4 of the author's controls. Two stops are duplicates if they agree in point, paid class, first or later visit, innermost open form, a waiting caller, number of open subjects, ready self replacement, first event after one, and little credit or not. A call to a ruled definition counts apart. My four that repeat Stop04, Stop05 and Stop06 of `byte-cases.json` are left out. A call at top level without a matching rule is thus covered by the edition itself.

## What was run

| Check | Runs | Result | Planted faults seen |
|---|---|---|---|
| `check_author.py` | 220 documents and 26 donors, both observers | 0 differences | 25 of 25 |
| `gaps.py` | 58 own documents, both observers: 18 stops before the quote, 16 at hold, 18 at commit, 2 failures, 4 cuts | 0 differences from the hand numbers | 8 of 8 |
| `coverage.py` | the author's table, special places, the edition's 12 stopped trials | table equal | none, a count |
| `keep.py` | places compared, the author's document hashes | 156 kept | none, a list |
| `compile_selection.py` | 79 documents through the emitter, 26 rewritten ones on the evaluator | all taken, places equal | 2 of 2 |

The author's output bindings hold: 27 of 27 files. Of the author's 21 inputs 18 are the same bytes at the base. PROGRAM-INPUT.md has changed since, by the text on a3b-pair; no answer is affected. The two files of result 0269 are not in this checkout.

## NOT RUN

- The author's scripts. They were read only.
- Any compiled programme. COMPILE-DOCS.jsonl is not yet compiled.
- Every byte of the records against the pages. The walk checks the order of all lines, the fields named above, and the parts of each stop. It doesn't check the digits read while a sum is sized, the names of formed values, or `source` and `prepayment`.
- The order in which holders are cleaned up at a stop. The records of the evaluator do not show it.
- A stop asked for where construction, not work, is short.
