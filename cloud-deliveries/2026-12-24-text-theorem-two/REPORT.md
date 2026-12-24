# The theorem about compiled texts: read, mended, grown by one step

**Does it say what it claims? Yes, as to its content; no, as its suppositions were written.** Four of the 22 sentences are false of the real runtime in corners (seen in runs), so "a computer that satisfies all 22" didn't include the real one. The idea and the proof stand. Mended here, and then step (a) of the road is done in full.

**The sentence for the public, for the version here:**

> For Loom programs made of one definition with one input, literals, `let`, addition, subtraction, comparison, tuples and written cases, nested to any depth: if a small checking program, proved in Lean, accepts the C text that the compiler wrote, then that text, run on any input, any allowance and any planned interruption, reports exactly the payments, the balances and the end that the language prescribes, or the run itself says that it is incomplete. This supposes, by name, 13 things about the C compiler and the runtime library that are tested but not proved.

## Still open

1. **Nobody but me has read the new version.** First `lean/Text/Assumed.lean` (`Machine.line` and 13 suppositions), then `print` in `CText.lean`, then `Source.tree`. The rest Lean checks.
2. **The 13 suppositions aren't proved.** `r_step` is the great one: that one call of `a1_step` computes and pays right. And `limit` is only as good as one's reading of the word.
3. **For the owner, before calls are begun:** a run that meets the limit of nested calls ends with **exit 0** and the last line `"stop":{"cause":"stack guard"}` (seen). With calls, "exit 0 means the program's record" would be false. Either the statement excludes this line or the exit changes.
4. **The record is that of `LoomE3`:** payments, balances, end. The other members of a line, the line of a `let` among them, are compared, not proved. So is the way from the start document to the program.
5. **Not covered:** `case_of`, calls, rules, names in octal, edition 4. Of the shelf only program 01.
6. NOT RUN: Windows, the pinned compiler, a GCC other than 13.3, clang, the runtime's development build.

Written 2026-12-24T17:43:25Z. SOURCE, run or read here, unless marked. PROPOSED only, nothing for main.

## Part one, reading

| Question | Answer |
|---|---|
| 2. A supposition false of the runtime? | **Four.** `r_step`, `r_release` and `r_clean` spoke of texts and states that never occur (a literal listed twice: exit 2; a step before the entry's: exit 2). `c_body` with `r_begin` forgot the machine's stack: a *right* text with 2,000 additions is killed at 96 KiB |
| One too strong? | No. Contradictory? No, but the example machine couldn't show whether they *exclude limits*; they don't, proved now |
| 3. A text that C reads differently? | None found. But nothing in the build protected the test of the names; now ten bad names do |
| 4. The statement in words | The same as the report's. The 550: right; and the order of `written` is free too |
| 5. Ten changes | 8 as due; 2 unnoticed (the names; a supposition false of every computer), both noticed now |

What had to be supposed was written down and pushed first ([01](01-supposed.md)); the comparison is [02](02-reading.md).

## Part two, what is added

- **Mended:** suppositions speak only of what a text's own lines lead to; C's meaning is a definition of 11 cases instead of 11 suppositions; limits may break a run off; machines with limits stand in the build.
- **Step (a), whole:** `let`, `tuple`, `get`, `length`, `case`, one site at both places of a `prim`, declared choices, both profiles. Statement pushed before the proof; one column of the text was added after that ([04](04-next-step.md)).
- **Four real texts** through the kernel: shelf 01, a frozen program, a frozen test, and one with every form.
- **Covered of the programs in our sets that the emitter takes: 156 of 305 (before: 28); of the documents 361 of 539 (before: 92).**
- **Measured:** 320 of 320 random texts accepted; 1,152 of 1,152 records of images equal the evaluator's byte for byte; 13 of 13 planted changes noticed.
- **Road corrected** ([05](05-road.md)): choices need no new invariant but a cell number more; step (a) cost 745 lines and not 400, so calls 1,800 to 2,500.

| | File |
|---|---|
| 1 to 5 | [01-supposed.md](01-supposed.md), [02-reading.md](02-reading.md) |
| 6, 7 | [03-statement.md](03-statement.md) with [statement/](statement), [04-next-step.md](04-next-step.md), [lean/](lean), [E3-text.patch](E3-text.patch) |
| 8 | [05-road.md](05-road.md) |

## What the next session needs

The base 8ba9ad83, [E3-text.patch](E3-text.patch) (it replaces the patch of the delivery before), and for the scripts in [tools](tools) also the three writer patches of 8851ebc4, a built evaluator (`linux-quickstart.py`) and Lean 4.34.0. `python3 -B checks/check.py` takes 70 s; `--faults 0/2` and `1/2` some minutes each. Begin with (b1) of the road: the cell for a form's value as a number of its own.

Lessons: a theorem "for every machine with these properties" is silent about the real one as soon as one property is false in a corner that never occurs, so let suppositions speak only of states that the text's own lines reach, and keep an example machine that also fails, since one that never fails can't show a supposition that forbids failing (02-reading.md, logs/ten.txt).
New ideas: PROPOSED · let the image build run `textcheck` on every program and report the covered share, 156 of 305 today (compiler/m2/development) · a C test that prints the image's tables as the compiler has them, like tools/dump.c, for every new column of `node` (compiler/m2/development) · refuse a `written` list with doubles in `valid` of a1_runtime.c, so that such an image is refused before its first line · a separate exit or word for "stack guard", since exit 0 now covers a stop that the program doesn't have (compiler/m2/runtime, owner)
