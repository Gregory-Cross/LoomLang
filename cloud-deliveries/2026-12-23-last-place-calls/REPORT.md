# Calls in last place without a growing stack

SOURCE means run here on Linux (gcc 13, mingw 13 for the assembly) or read at commit 4f07c55f. All else is marked.

| Question | Verdict |
|---|---|
| **Does the design hold?** | **Yes.** A call in last place of another definition needs no new frame, and the record stays byte for byte the evaluator's |
| **The patch** | [patches/1-last-place.patch](patches/1-last-place.patch), against 4f07c55f, for edition 3. PROPOSED: I am its author, and it needs a review that isn't mine |
| **May it go in?** | **Not before the owner decides.** The frozen page says "Jump only to self" (EDITION.md line 85). See below |
| **On the seven patches** | The same patch does **not** apply. [patches/1-last-place-on-seven.patch](patches/1-last-place-on-seven.patch) does. It goes on patches 1 to 7 of final-tree and its review |
| **Windows, the pinned compiler** | **NOT RUN** |

## Still open

1. **Owner: the sentence "Jump only to self".** It speaks of compiled programs, and no record can show the difference. DESIGN.md §10.5 also leaves calls between definitions out of its promise, and proposes to report them with a depth cost. PROPOSED wording: "Jump only to self, or hand a call of another definition over, in whole-result position …". My lean: decide it as a clarification beside the page, since the page's records don't change.
2. **An independent review of the patch.** A subagent of mine read it against six claims. It found no wrong record and no table that is too small. What it did find is fixed or named here.
3. **The PC.** The whole image reader, `a1_offer.py`, `check_pins.py` (INCOMPLETE here with and without the patch), and all tests with the pinned compiler.
4. **A program can lose its image.** A caller of a group has room for the group's widest call. One that is already near the 4,000 bytes of a frame can be refused: seen with 85 operands and a group with 75 parameters (LIMITS.md, 3).
5. **The run's first frame stays** when the entry ends with a call. That is one frame for each run, as today.

## How it works

A definition that ends with a call of another one pays for it, releases all it holds, puts the arguments into the array of the caller that waits, and returns. A small **driver**, one for each group of definitions joined by such calls, then calls the next one. [DESIGN.md](DESIGN.md) has the page's demands, today's jump, four designs with their prices, and the choice. What would change the choice: GCC's `musttail`, if the pinned compiler takes it at -O0 (NOT RUN).

## Evidence

| Asked | Result |
|---|---|
| The edition 3 set, compiled | 421 of 434 documents ran under both observers, 0 differ; 13 not run, the same count as without the patch |
| C text of programs without such calls | 1,077 starts of the repository: same bytes, same manifest. **Only 5 starts there have such a call** |
| 1,500 drawn programs, groups of 2 to 5 | **1,650 programs, 3,300 runs, all equal.** Without the patch 99 of the first 1,500 stop at 64 frames |
| A stop at every boundary of 20 programs | 9,754 runs, all equal: every event at three boundaries, and every exact grant and one less |
| Loops of 300,000 turns | three, two of them with two definitions and one with three. Peak memory 1.7 to 1.9 MB at 30,000 and at 300,000 turns, for 8 to 15 GB of record. At 3,000 turns equal to the evaluator; 300,000 turns were not compared |
| Leak check | blocks made = blocks freed, and nothing held at the end, in every run above |
| Memory refused | 3,154 runs of 6 programs, each with one request that fails: all exit 3, clean |
| Sanitizers | 60 programs, no finding |
| The printed plan, walked without C | 400 programs less 42 long ones: the values in every frame agree at each of 121,051 payments |
| Editions 1 and 2 | same machine code of the runtime's units, gcc and mingw, -O0 and -O2 |
| The repository's tests | as before, on both trees ([results/suites.txt](results/suites.txt)) |

**On the seven patches:** the set as above, 150 drawn programs and 120 more under a4-pair equal, the kept test and the repository's tests pass.

**Tables that change.** Three stored tables say how deep a run goes: `a1_jumps.json` (13 rows), `a1_rules.json` (11), `a1_compared.json` (2). I counted the depth anew from the evaluator's records. With the old rule this gives every stored number, with the new one the new numbers. Four starts that used to stop now run to the end, with the evaluator's stream that the table already held. `plan_runs.py` learned the new step.

## Planted faults

The kept test `a1_hand.py` (99 starts) plants 22 faults in text and runtime and 19 wrong texts for the check of the image. **All are noticed**, each by its own line in [results/faults.txt](results/faults.txt). Yours are there:

| Fault | Noticed by |
|---|---|
| released too early (2) | `a1_hand`: "empty read source" |
| released too late, or never (2) | "a frame handed over with a value" in the development build. In a production build only the count at the end or the image check sees it |
| an argument overwritten before it is read | "holder pair" |
| a binding kept | another record, at the first read |
| a wrong definition in the record | another record, at the first read |
| a check after the first move | the first argument has left its place |

Two of my own checks were too weak at first. The image check took a driver with two exchanged ways, and one that stops after one call. Both are refused now.

## What compiled programs still can't do

Eight points with their numbers: [LIMITS.md](LIMITS.md). The two that matter: 64 frames for calls that *wait*, and rules that may end without a match (12 documents of the set).

## NOT RUN

Windows; a linked mingw image; a start against the evaluator beyond 3,000 turns of these loops; -O1 and higher, where the image check refuses right texts too (the build uses -O0); five of the eight limits in LIMITS.md, marked there.

**Subagents:** one wrote the drawn programs without knowing my design, one measured the state before the patch, one reviewed. I reran or checked what is cited here. An early commit of this branch had compiler cache files in the patch; the present patches have none.

Lessons: when a patch changes what a stored table counts, write the count a second time from the evaluator's records and let it first reproduce the old numbers; that found 11 wrong rows in `a1_rules.json` that no test run here had shown (`tools/frames.py`).
New ideas: (PROPOSED) (1) add starts with calls between definitions to the next test set, since only 5 of 1,304 starts have one (tests); (2) let the evaluator also forget the caller at such a call, as it does for a self call, so its memory stays flat in nested loops (evaluator); (3) a stop with "stack guard" could name the call that waits, so an author sees which one to rewrite (compiler, a later edition); (4) try `musttail` on the PC with ten lines of C: if it works at -O0, the drivers can go (compiler); (5) keep `tools/rest.py`: with mingw's GCC the ends of `a1_jumps.py` and `a1_rules.py` run on Linux, which earlier sessions listed as impossible (tools).
