# The theorem about compiled texts: read by somebody else, then edition 4

**1. The version of text-theorem-four holds.** I read it against the C text of the runtime, built it from nothing, and tried its suppositions about calls with another harness. I found no error in the proof and no supposition that is false of the runtime. A machine that has all 25 properties exists.

**2. Its public sentence promises a little too much.** The most important gap: **exit 0 alone doesn't say that there was a run.** A start can be answered by a mere report, also with exit 0, and the theorem supposes that the run begins. The new sentence is below.

**3. Three suppositions are weaker now, and proved with:** `a1_open`, `a1_return` and `a1_jump` may meet a limit. The theorem then holds for every build, whatever its limit of nested calls; it held only for the number that the check was told.

**4. Edition 4 is carried over whole, not only for old operations:** the seven new operations, last calls that hand over with their drivers, and exit 3. Everything is proved. **The sentence about exit 0 loses its exception in the theorem too.**

**5. Covered in edition 4:** 10 of the shelf's 15 programs, and 398 of the 415 texts of edition 4's own set that have a run. All the others there have rules, or no text at all.

**The sentence for edition 3, as it may stand today:**

> For Loom programs without rules, made of any number of definitions that call each other and themselves, of literals, `let`, addition, subtraction, comparison, tuples, cases and choices: if a small checking program, whose yes is proved in Lean to be enough, accepts a C text for such a program, and that text is run on a start of this program that the language admits, with any allowance and any planned interruption, and the run begins (a start can also be answered by a mere report), then its record has exactly the payments, the balances and the end that the language prescribes; or its last line says that calls were nested too deep for this build; or it doesn't end with exit 0. This supposes, by name, 25 things about the C compiler and the runtime library that were tried and aren't proved. Not proved either: the way from the document to the program that is checked, and that the text carries this program's digest.

**For edition 4**, once somebody else has read it: the same with "and the seven operations on digits, products, quotients and shifts", with 26 things, and **without** "or its last line says that calls were nested too deep for this build".

## Still open

1. **Nobody but me has read the edition 4 version and the three weaker suppositions.** First: `Assumed.lean` (`At.over`, `c_follow`, `r_hand`, `r_receive`, `r_exit`), then `Source.lean` (`finished`, `viaOf`, `driven`).
2. **When the runtime begins a run and when it only reports** is supposed nowhere and proved nowhere (`taken`).
3. **The digest isn't compared with the program:** the only wrong text of five that was accepted. The runtime refused every start of it.
4. **The way from the document to the program** isn't proved.
5. **How a line's bytes say an event** is no definition in Lean. `r_step` supposes it, together with all prices and values.
6. **Rules:** the next step, about 600 to 800 lines and one supposition more. It covers 17 texts of the set and three programs of the shelf.
7. For edition 4, nothing says any more that a text's tables are large enough. If they aren't, the run ends with exit 2, never with a wrong record.
8. NOT RUN: Windows, the pinned compiler, edition 4's images against the frozen records with clang, refused storage inside calls.

Written 2026-12-24T22:29:14Z. SOURCE, run or read here, unless marked. PROPOSED only, nothing for main.

## In numbers

- **Builds from nothing**, no warning, audit and `leanchecker` passed: the old version (700 theorems), edition 3 with weaker suppositions (700), edition 4 (768). On Lean's three axioms at most.
- **Planted faults:** 43 of 43 for the old version, 28 of 28 for edition 4, some at the second attempt ([05](05-build.md)). Of the 43 for the weaker edition 3 only 8 were repeated.
- **Suppositions on the real runtime:** 1.2 million checks for edition 3, 2.5 million for edition 4, no difference; 57 of 57 planted faults seen. New: the edge of the tables of open calls is reached exactly.
- **Images of edition 4 beside its frozen records:** all 1,223 runs with exit 0 have the frozen bytes. Six other runs met a limit and ended with exit 3.
- **Edition 4 took** 855 new lines for 440 old ones; the road had said 900 to 1,200.

| Task | File |
|---|---|
| 1 | [01-blind.md](01-blind.md), pushed before I opened a Lean file. One of its lines was wrong: a planned stop at `hold` comes before the limit of nested calls |
| 2, 3 | [02-sentence.md](02-sentence.md), [trial/](trial), [e3/](e3) |
| 4 | [03-reader.md](03-reader.md), [reader/](reader) |
| 5 | [05-build.md](05-build.md) |
| 6, 7 | [04-edition4.md](04-edition4.md), [e4/](e4), [runs/](runs) |

I had read text-theorem-four's REPORT.md before I wrote the list of task 1, so it isn't wholly blind. The ten texts and the runtime harness were made by two subagents; I repeated a part of the harness with other numbers and a fault of my own.

Lessons: let a supposition say "or the runtime notices, and the exit isn't 0" wherever the C text really notices: three sentences became weaker at the cost of some 30 lines, and a condition that everybody took for necessary (the number of frames) fell away (e3/changes.diff).
New ideas: PROPOSED · give a mere report another exit than a run, or have `textcheck` and the shelf's runner say "no run began", since exit 0 means both today (edition 5, examples/run.py) · check a compiler's tables, like the drivers' ways, by a closure condition in place of recomputing them; it made the proof independent of how the emitter groups (LAYOUT.md L7) · keep trial.c as a test that runs when compiler/m2/runtime changes: it predicts whole states and needs no Lean (compiler/m2/development) · have the fault runs of all Lean folders build only the file that is due (reference/lean/*/checks)
