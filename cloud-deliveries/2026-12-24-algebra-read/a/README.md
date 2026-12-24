# A. Linear equations with evidence (0651)

**Mend, and then take.** The mathematics is right, no wrong evidence got through, and its theorems hold for the program it delivers. But they speak only of inputs that already have the right form, the program carries 14 definitions that it never calls, and a visitor has no way to type in his own equations. The mended form is program 23 of the shelf.

**Not new, and the delivery doesn't say so:** `docs/start/RUN.md` already ends with an edition 3 program that checks both kinds of evidence, for any number of equations, "tested, not proved". What 23 adds is the proof, a script that finds the evidence, equations typed as rows of numbers, and less than half the price (3015 work against 6682 on that page's example).

**In public:** "For a system of linear equations with whole numbers or fractions, this program checks evidence that there is a solution, or that there is none. By the written rules of edition 4 it is proved that both kinds of yes are right, and that every system has evidence for one of them."

**The owner's question:** May the shelf get a program that checks whether linear equations have a solution, with four points and a parabola as its example? My lean: yes.

## What I found in the delivery (SOURCE unless marked)

| | |
|---|---|
| Evidence | enough, both kinds: [PROOF.md](PROOF.md) |
| Lean | all nine files built here, in order, without an error. `yes_run_sound` and `no_run_sound` hold for every allowance and schedule-free run, but assume the shape, the signs, D > 0 and d > 0. So for an input that somebody hands in they say nothing until those are checked by eye, although the program does check them |
| Schedules | both theorems are stated without interruptions (`Runs program none`) |
| Its program on my 30 questions and 16 wrong pieces of evidence | 0 wrong, 0 let through |
| Dead weight | 14 of 29 definitions, all ten on fractions among them, are never called. **So A doesn't rest on 0647 at all** |
| `D`, the common denominator | is checked for being above 0 and used nowhere |
| Its rival | works in reduced fractions, where each step costs a greatest common divisor. Its "22 times dearer" for 6 unknowns is the price of that choice. Elimination in whole numbers with exact division ([checks/rival.py](checks/rival.py)) costs 4 times the check for 6 unknowns, 8 times for 12 |

**Should A move to the mended forms of 0641 and 0647?** There is nothing to move. The ten definitions of `for-visitors` are the same, expression by expression, as those in A; the new form needs none of them and of 0647 none either. It keeps only the way of writing a sign, `signed.0` and `signed.1`, so numbers can go from one to the other.

## The new form

Seven definitions. Products above 0 and below 0 go into two sums, which are compared once at the end; so no sign is worked out on the way, and −0 does no harm. The answers are `linear.0`, `linear.1` and `truth.0`, as in program 17.

| System | Delivery, work / construction | New form | Solving it (my rival) |
|---|---|---|---|
| 3 × 3, digits −9 to 9 | 7011 / 522 | 3889 / 344 | 8066 / 794 |
| 6 × 6 | 29428 / 2366 | 17526 / 1788 | 71520 / 6682 |
| 12 × 12 | 184685 / 17168 | 122434 / 15148 | 925506 / 74904 |
| 12 × 12, only next to the diagonal | 99481 / 7146 | 62986 / 4723 | 371356 / 28101 |

So evidence is cheaper than solving from 2 unknowns on, by a factor that grows with their number. That holds for these families; INFERENCE for others.

**Size.** `run.py` (64 MiB of record): 28 × 28. The evaluator in a minute: 90 × 90 (41 to 46 s, 601 MiB). Compiled on Linux in about a minute: 220 × 220 (68 s, with other work on the machine). Compiled and evaluator gave the same 279,511,056 bytes for 60 × 60. No larger than that: an input may have 100,000 places, and 260 × 260 is refused for it.

**Proved in Lean** (`Shelf4/Linear`, five files, standard axioms only): `solutionRun` and `noSolutionRun`, for every input, allowance and schedule; `acceptsSolution`, `acceptsNoSolution`: right evidence gets its yes; `one_is_accepted`: every system has some; `enters_question`: the edition lets it in. Not proved: how large an allowance must be, the evaluator, `run.py`, `find.py`.

**Tests.** 30 questions with answers worked out before, 16 wrong pieces of evidence, 22 broken shapes: 0 wrong. 600 drawn systems, half of them damaged, against fractions in Python: 0 wrong. Planted faults: 8 of 8 in the program seen ([results/faults.txt](results/faults.txt)). The first version of my shapes missed one, "a row may be too long", and got a line for it. One "fault" that wasn't seen is none: with both signs exchanged down a column, a sum only changes its sign.

**The visitor** (a subagent that knew some algebra and nothing of Loom) wrote two systems and their evidence by hand, right at the first run, and answered all three misreadings correctly from the page. It was stopped by one thing: the page didn't show a whole input. Now it does; its other remarks are in too. The way was not walked again. The page: [PAGE.md](PAGE.md).

