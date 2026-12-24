# The page, the writer, the test

SOURCE, run here on Linux with Python, unless marked. No C was compiled or run.

## The page: `compiler/m2/machine/LAYOUT.md`

The emitter had no page of its own, only comments. The new one stands beside it: 17 rules, each marked *demanded* (and by which page) or *free*.

Two subagents who had only this page, the pages of editions 3 and 4 and the questions planned five programs by hand:

| Reader | Programs | Result |
|---|---|---|
| first, with the first draft | 1 to 3, 639 comparisons | one real error: L6 said "any call of the entry", and the reader took calls *in* it. Two functions and a driver too many. All other differences are the form of the answers |
| second, with the amended page | 4 and 5, 418 comparisons | **0 differ** |

- Their questions ([first](hand/REMARKS-first.md), [second](hand/REMARKS-second.md)) are answered on the page. After the second reader I changed four more sentences (L5, L10, L15, L17); nobody has planned from those.
- The first draft also had two choice numbers exchanged (L4). The questions didn't ask for these; the writer's first run found it.
- Program 3 of the first round was tried at 1, 2, 3 and 64 open calls, program 4 at 1, 2, 4 and 64.

## The writer: `compiler/m2/development/layout_writer.py`

- 600 lines in one module, at most 120 signs each, in place of 619 dense ones in five files. It is written anew after 0597.
- The number of open calls is an argument. The order of the bodies comes from L17, no longer from the emitter's text.
- It imports nothing from the emitter. **It isn't independent**: its author had read the emitter. Its head says what a yes and a no mean.
- **The walk isn't in.** No slip gives a reason for it.
- **0602's part doesn't belong in it.** An image that only reports has no plan, so no rule of the page touches it. Its writer needs a judge of 297 dense lines, which works out the front end's grounds a second time. What the emitter prints there is reread already with `late-words.patch`. INFERENCE from reading; I planted no slip there. It can stay on its branch. Revisit when a wrong reason gets past the evaluator's comparison.

## The test: `compiler/m2/development/layout_writer_test.py`

| | Base | With `late-words` and `A-FINAL` |
|---|---|---|
| texts compared, each for 64 and 130 open calls | 1,067 | 1,086, among them 07 and 14 |
| differ | [0](logs/base-a.txt) | [0](logs/base-b.txt) |
| slips noticed, the thirteen among them | 20 of 20 | 20 of 20 |
| seconds, two runs beside each other and Lean builds | 16, slips about a minute | 20 |

- One version of page and writer serves both bases.
- **The set of edition 4 has no call that is handed over.** So the test takes the starts of `a1_hand.json`, the shelf and five kept programs too, and fails if one of its kinds becomes rarer than it is.
- Slip 9, nothing handed over, is allowed by the edition but not by the page. The test says so.
- **Called from:** a section in `compiler/README.md`. The repository has no list of kept tests and no automatic run.
- **Changing the emitter on purpose:** the rule on the page, then the writer, then the emitter, then the test. It stands on the page, in the README and at the head of the test.

NOT RUN: Windows; Python 3.14; `check_pins.py`, which needs the pinned compiler.
