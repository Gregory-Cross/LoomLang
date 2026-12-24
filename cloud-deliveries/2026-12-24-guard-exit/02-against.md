# 2 · The reasons against, as strong as I can make them

SOURCE unless marked. Written before the patch was opened.

**Did somebody write down why the exit is 0? No.** I searched DESIGN.md, DECISIONS.md, the pages of editions 1 to 4, CONFORMANCE.md and the reports of the older branches.

- It comes from the depth controls of milestone A-1 (`frozen/A1/batch-C/CONTROLS.json`: `DC3`, `DC7`). There the stop at 64 calls was *predicted*, and the frozen row is a "controlled stop" with the evaluator's exit 0. The runtime still says so: "the stop was predicted at the depth limit, or scheduled" (`a1.h`). For an ordinary program nobody predicted it.
- E3-e: a run with "a stop of the schedule" ends with 0. E3-g says of the limit only that it "never counts as agreement".
- Edition 4's exception describes what the runtime did when the page was written. `edition-four-review` even kept the owner's third rule because "the paragraph around it asks for another exit".
- DESIGN 3.17 asks that the stop be recorded "as stopped for a resource, never as agreement". It names no exit.
- Older branches already asked for a change: `final-tree` ("end every capacity of a build with exit 3"), `long-runs` ("Exit 0 looks like success"), `runtime-sentences`, `text-theorem-two`. `runtime-sentences` leaned to leaving the image alone.

| | Against | Weight |
|---|---|---|
| 1 | **The record is whole and well formed**, so 0 says "I wrote all that I meant to". Someone who reads only records of runs with exit 0 loses this one | real, small: the last line names the cause, and the same is true of the memory guard, which has 3 |
| 2 | **Editions 3 and 4 differ.** The same program ends with 0 under one and 3 under the other | real. Edition 3 is frozen, so this stays for ever. A reader must learn one more difference |
| 3 | **It comes on the last day**, after the last reading of the page. New bytes reopen the evidence: page, runtime, one judge | the strongest. It is the cost, not a fault of the idea |
| 4 | **It isn't needed for a right verdict.** All judges say "incomplete" today, by the line | true. It helps those who have no judge: a script, a visitor |
| 5 | **An exit can be lost** (a pipe, `cmd /c`), the line can't | true, and the line stays |
| 6 | A program of somebody else that follows the page as it stands with exit 0 would be against the new page | none is known: the evaluator in Rust has no such limit and no edition 4. The judges go on calling it incomplete |

**Does a runner or comparer rely on 0? No verdict does** (INFERENCE from reading, tried in part 4): `stream_compare.py` and `tests/run.py` go by the line. `a1_compare.py` has a branch for exit 0, and for exit 3 it knows a list of reasons in which `stack guard` is missing.

**Is there a better cure?**

| | Instead | Why not |
|---|---|---|
| a | exit 0 and a line on standard error | a script still sees success |
| b | an exit of its own, such as 5 | launcher and judges know 0, 2, 3, 4. A fifth number tells nothing that the words don't |
| c | write no stop at all and end like every other limit | the cleanest rule: the page's whole exception would go. But it takes the place and the pair out of the record, touches the runtime and all three judges, and needs the owner's rule on "no room for a line" anew. Not an hour |
| d | no limit (frames in the heap, or a limit computed from the grant) | a larger work, and memory still ends. The exit is needed anyway |
| e | leave it, and say it in the Lean theorem | costs nothing now, and the exception stays in every later sentence on exit 0 |

**My view before opening the patch:** exit 3 with `m1 child: stack guard`, just as the memory guard does it. Number 3 is a reason to check it well, or to wait for an edition 5, and not a reason for exit 0.
