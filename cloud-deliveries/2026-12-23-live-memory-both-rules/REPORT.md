# The limit on live memory, with both rules ready

**Both variants are complete and wait for the owner's choice.** They differ in one paragraph of the text and one patch of the evaluator. The page for the owner is [OWNER.md](OWNER.md); my lean is last read.

| Outside package | Verdict | |
|---|---|---|
| 0356 | **PASS WITH NITS** | the rule is right; all 28 programs reproduce |
| 0357 | **PASS WITH NITS** | all 20 runs reproduce, their modelled peaks too |
| 0358 | **PASS WITH NITS** | right to return the proofs |

**Who is right about the proofs?** 0358: one number was undefined without any check, and "finished" was too vague. The review is right that no claim about a run that returns is false. Both missed that the sharper bound at room 3 is reached under scope only, and that claim 6 assumed that a read never finds an ended name. Details: [VERDICTS.md](VERDICTS.md).

**Still open**
- The owner's choice, and the other four questions. A yes to showing both parts in the last line needs a small addition.
- All of this is author's evidence. It needs an independent review before anyone relies on it.
- Edition 3's own quadratic time, before the run and in its records, is untouched. What the limit adds is no longer measurable beside it.
- The comparison with L still has no `guard` mark, and the new code has no probe sites, so the project's own fault runs can't reach it. A descriptor file for `a4-live` is missing.
- The merge with the multiplication draft. The review found that a plain merge gives wrong amounts silently.
- NOT RUN: the pinned Windows compiler (its image digests stay old), the source gate, the written-order scan, `compiler/check_pins.py`, any compiled program, Lean.

## If the owner says …

| | Text | Evaluator, on commit 3208040f |
|---|---|---|
| **scope** | `text/EDITION.md` | `patches/1-evaluator-scope.patch`, then `2-pins-scope.patch` |
| **last read** | the same with `patches/text-last-read.patch` | patches 1 and 2, then `3-evaluator-last-read.patch` and `4-pins-last-read.patch` |

`text/PROOFS.md` covers both. Patches 1 and 3 hold the program, 2 and 4 only what follows from it. I applied all four in order to a copy of the commit.

## Evidence (INFERENCE; run here on Linux with OCaml 4.14)

| Check | Scope | Last read |
|---|---|---|
| Evaluator against a second one written from the text alone, 3,000 drawn programs each | 30,150 runs, 1,592,385 events, **0 differences** | 30,150 runs, 1,586,414 events, **0 differences** |
| The same against a third one, written from the corrected text, 1,000 other programs | – | 10,050 runs, **0 differences** |
| Outcomes: returned · no rule matches · refused by W, C, L · stopped before the quote, at hold, at commit · missing grant | 3,394 · 203 · 6,613, 3,130, 12,496 · 1,420, 1,366, 1,378 · 150 | 3,394 · 203 · 6,584, 3,113, 12,556 · 1,430, 1,344, 1,376 · 150 |
| Planted faults noticed | 20 of 20 | 26 of 26 |
| Form of the new record members, both observers | 1,728 records, 0 breaches | 1,728 records, 0 breaches |

- **What was compared:** each committed event with site, visit, price, formed name and all numbers of its check, then the ending and `largest_alive`. The second evaluators don't write edition 3's other record members. Those that the limit adds were checked by `checks/form.py`, and 13 kinds of planted breach were noticed there.
- **Faults:** releases too early (7 for scope, 9 for last read) and too late (7 and 11) are among them. In the first rounds three went unnoticed, all at jumps and waiting calls, because the drawn programs rarely reached their loops. I changed the draw and ran everything again. The numbers above are from the last draw.
- **Editions 1 to 3 keep their bytes:** all 13 suites, regular and probe, equal their bound digests with both variants. 3,000 drawn runs of edition 3's profiles are equal before and after, 1,134 of them document errors.
- **The claims of the proofs:** 600 programs, 0 breaches. At every check V under last read was at most V under scope, and 292 of 1,200 pairs of runs needed less.
- **Time:** 4,000 lets in a row, stopped after the entry: edition 3 4.4 s, the reviewed patch 8.6 s, scope 5.6 s, last read 4.9 s. These are the better of two runs each, with some noise. The largest nested family of that kind was stopped by my time limit: NOT RUN.
- **The text:** three readers wrote evaluators from it. The first two found openings, which are closed. One of these changed a number: a name bound inside a child that is run twice.

## Files

`OWNER.md` the page for the owner · `RUNTIME.md` what a compiled program must do, with estimates · `VERDICTS.md` · `EXPECTED.md` written first · `text/`, `patches/` · `second/` the evaluators from the text and their notes · `checks/`, `results/`, `examples/`. The second evaluators, the third one, and the tools for pins and suites were written by subagents. I ran and compared the evaluators, applied the patches and ran the suites again myself.

Lessons: a planted fault that stays silent shows what the draw never reaches, so count how often a loop, a jump or a waiting call really runs before trusting "0 differences".
New ideas: PROPOSED · edition 3 could find its sites by name before the run as well, which would remove its quadratic time without changing a byte; a tool that marks in a program where each name ends, so that last read can be seen by eye too; give every new text to two fresh readers who each write a program from it, before the review.
