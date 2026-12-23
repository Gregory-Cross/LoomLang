# Every sentence against the sources

Read against MAY-BE-TOLD.md, the edition's page and the running evaluator. A line covers all sentences of its place. "Ran" means tried on a built evaluator or in the browser (`checks/`). Everything marked "changed" is in `corrections.patch`.

## README.md

| Place | Verdict | Ground |
|---|---|---|
| Lead: "Each step of a run has a price." | **too strong**, changed | EDITION.md E3-b: let, analysis and rule matching are "structural", without a price. |
| Lead: "The run stops when its allowance is used up" | **untrue as written**, changed | Ran: with exactly 36 work and 3 construction, first.json uses up both and returns 7. A run stops when the allowance doesn't cover the next price. |
| Lead: checking "part of it" today; second paragraph | true | RECORD.md says which part; DESIGN.md §14; no full acceptance anywhere. |
| Run something now | true | Ran in Chromium from disk: 4 presses, result 7, 36 and 3. Example 3 stops before the addition. |
| Read on; Who made it | true | The second is the old text, word for word. |
| Table, evaluator: "whole numbers … functions and loops" | true, but nothing on the front page says what is missing | Added: no multiplication, fractions or text in edition 3. |
| Table, evaluator: "An early version had an independent review." | true, **sounds larger than it is**, changed | The reviewer was another AI agent of the team (HOW-IT-WAS-BUILT.md). The cold reader had to guess this. |
| Table, evaluator: "has only its authors' tests and a comparison" | true of what is in the main text, but "only" can't be known from there; changed | See the three sentences in PAGES-REVIEW.md. |
| Table, compiler | true | OPEN-ITEM.md keeps 36 mismatches under "Inherited, and not passes". |
| Table, playground, syntax, specification, proofs; PARTIAL | true | PARTIAL is told more modestly than its definition, which is the safe side. |
| Where it wants to go | true | One promise of the old page was lost and is put back: a compiled program must agree with the evaluator. |
| Paths, licence | true | Old text. |

## RUN.md

| Place | Verdict | Ground |
|---|---|---|
| "the program that decides what Loom means" | **too strong**, changed | README and AGENTS.md: evaluator and edition decide together, and a difference is a fault to report. |
| Browser | true | Ran, all five statements. The page asked for its own five files only. |
| Linux: packages, build, run, 13 lines, 904 runs, a few seconds | true | Ran in a new Ubuntu 24.04: OCaml 4.14.1, Python 3.12.3, 13 PASS. |
| "The next run replaces it (a refused one doesn't)" | **untrue**, changed | Ran: a start that is "Refused before the run" does replace the record, with one line. Only a file that breaks a rule leaves it alone. |
| "`run` takes any start document" | true, with a gap in the helper, repaired | Ran: a number of 5,000 digits was refused with a message about a key, because Python limits the digits it reads. |
| The equations, certificate, numbers, "+2" | true | Ran: 6682 and 455, then `truth.0(⟨⟩)`. |
| "Your own equations" | true | Ran: 60 systems of my own, judged by my own arithmetic: 17 solutions, 11 contradictions, 32 rejected, all as expected. |
| "the tests are in other branches" | true today, changed | Can become untrue without anybody touching the page. |

## WRITE.md

All true. Ran: the first change stops at `main.sum`, 41 for the addition, 44 in all, result 14; times.json gives 42 for 639 and 55; each of the four rules, by breaking it.

## RECORD.md

All true. Ran: the table, the members and values of line 4, W = 35 with deficits [1,0], the changed copy (three complaints). "About to change" rests on an owner decision that I know only from the Lean text's README on its branch: SOURCE there, not checked against the owner's record.

## MESSAGES.md

Ran: 52 slips of my own; all messages of the page came as printed. **Missing**, added: the entry can't have rules; a run ended from outside. The second was a fault of the helper: a loop that never ends, granted 20,000 work, passed the helper's limit of 64 MB, and the page's "Refused: The file breaks a rule" was then untrue. It printed `Refused:` and nothing else. It now prints `No answer:` with the reason.

## SHEET.md

| Place | Verdict | Ground |
|---|---|---|
| Values, prices, both examples | true | Ran: 395 programs with my own formulas, answer and both prices equal. With one unit less, 556 of 556 stop on the right allowance. |
| "None instead of an answer costs less" | **untrue**, changed | `get` with a position outside costs 1 + bits(i) + 1, exactly what an answer at that position costs. |
| "A definition can have `rules` in place of `root`" | true with an exception that isn't said, changed | Ran: "the entry must be a definition with a root, not one by rules". |
| Names, choosing, endings, other members | true | Ran: names of let, branch and rule; subject of another choice; no rule fits (call paid); both short names work. |
