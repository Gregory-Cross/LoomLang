# The theorem about compiled texts: read, and grown by choices

**1. What I read holds, with one hole beside the proof.** The proof at 91167a78 is right, and I found no supposition that is false of the real runtime on a text of the emitter. But `accepts` also said yes to a text of a program that the language *refuses* (a choice declared twice): its image writes a whole record and ends with exit 0, where the evaluator writes a report. And it took numbers that C can't hold. Both are closed. The words "or the run itself says that it is incomplete" are too strong: a run killed for want of stack says nothing ([02](02-reading.md)).

**2. Choices are proved, whole:** arms, else, variables, choices in subjects and paths, to any depth. No smaller kind was needed ([04](04-next-step.md)).

**3. In edition 4 the stop "stack guard" ends with exit 0 too,** against the owner's rule; the page excepts it by name. A patch of a few lines is here, PROPOSED ([05](05-guard.md)).

**The sentence for the public, for the version here:**

> For Loom programs made of one definition with one input, literals, `let`, addition, subtraction, comparison, tuples, cases and choices between cases, nested to any depth: if a small checking program, proved in Lean, accepts the C text that the compiler wrote, then that text, run on any input, any allowance and any planned interruption that the language admits, reports exactly the payments, the balances and the end that the language prescribes, or it doesn't end with exit 0. This supposes, by name, 16 things about the C compiler and the runtime library that aren't proved.

## Still open

1. **For the owner:** the patch for the stack guard changes edition 4's page, so it needs a yes, and new digests wherever the page is bound.
2. **Nobody but me has read the new version.** First `Assumed.lean`: `branch`, `later`, `CText.way`, `r_enter`, `r_select`, `r_guard`, `Whole`, `Right`. Then `Source.tree`.
3. **The 16 suppositions aren't proved.** `r_step` is still the great one, and `limit` is still only a word.
4. **The digest isn't compared with the program,** and the way from the start document to the program isn't proved.
5. **The lines of a choice in the record** (which path, which subject) are compared with the evaluator's, not proved: the theorem speaks of payments, balances and end.
6. **Not covered:** calls, rules, names in octal, edition 4.
7. NOT RUN: Windows, the pinned compiler, clang for the images, the runtime's development build.

Written 2026-12-24T19:04:04Z. SOURCE, run or read here, unless marked. PROPOSED only, nothing for main.

## In numbers

| | before | now |
|---|---|---|
| Programs of our sets with a text, covered | 156 of 305 | **173 of 305** |
| the same, of those that have a run at all | | 173 of 248 |
| Documents | 361 of 539 | 378 of 539 |
| Programs of the shelf | 1 of 14 | 3 of 14 |
| Texts through Lean's kernel | 4 | 9; of the five new ones four are real, two of them from the shelf |

- 1,100 of 1,100 random texts accepted. 2,436 of 2,436 records of images are the evaluator's, byte for byte.
- 27 of 27 planted changes noticed, 14 of them new. Two example machines more that fail at a limit.
- What the braces of a choice mean was tried in C and in Lean with the same scripted answers: 5 texts, no difference.

## What the next session needs

The base 8ba9ad83, [E3-text.patch](E3-text.patch) (it replaces the one at 91167a78), Lean 4.34.0; for the [tools](tools) also the three writer patches of 8851ebc4 and a built evaluator (`linux-quickstart.py`). `python3 -B checks/check.py` takes under two minutes; `--faults 0/2` and `1/2` some minutes each.

**Begin with (c0) of [06](06-calls.md)**, which has the statement for calls by the evaluator's steps, the two invariants, and what must be supposed. Two things there aren't on the older road: the build's depth D isn't in the text, so `accepts` must be given it; and a form in last place needs a second lemma, best written at once with an outcome "next call", which edition 4 will need.

| Task | File |
|---|---|
| 1 | [01-supposed.md](01-supposed.md), [02-reading.md](02-reading.md) |
| 2 | [05-guard.md](05-guard.md), [guard/](guard) |
| 3 | [03-statement.md](03-statement.md), [statement/](statement), as pushed before the proof |
| 4 to 6 | [04-next-step.md](04-next-step.md), [lean/](lean), [logs/](logs) |
| 7 | [06-calls.md](06-calls.md) |

Lessons: count what a random panel really reaches before believing its zero: mine ran 614 starts without a difference and had taken an arm only 13 times; and a checker's yes must also be tried on programs that the language refuses, since the emitter never shows such texts (04-next-step.md, logs/hole.txt).
New ideas: PROPOSED · compile the text's own function against a runtime that only answers by a script, and compare the calls with the Lean definition, for every new kind of line (tools/braces.py; compiler/m2/development) · let `accepts` compute the program's digest, or compare the subject's record, so that a text can't carry another program's digest (reference/lean/E3-text) · let the image name its D and the runtime refuse an `A1_DEPTH` that is another, since the tables are sized for one and the test uses the other (compiler/m2/runtime) · have the image build run `textcheck` and report the covered share (compiler/m2/development)
