# What was found, in detail

SOURCE: a run here or a page, named each time. INFERENCE and PROPOSED are marked.

## 1. Does the record hold all that is needed?

**With its start, yes. Alone, no.**

- SOURCE: the tool follows every frozen record of the sets of editions 3 and 4, both observers, under six combinations of the choices, without one that doesn't fit ([results/sets.txt](results/sets.txt)). It evaluates nothing: every value, size, branch and rule is taken from the record, and the order of the program from the start.
- SOURCE: two pairs of programs write **the same record, byte for byte**, and have different peaks ([twins/](twins/), [results/twins.txt](results/twins.txt)):

| Pair | Programs | Peaks |
|---|---|---|
| ends in a result | `let b = (let a = ⟨x⟩ in ⟨x⟩) in ⟨x⟩` and `let a = ⟨x⟩ in let b = ⟨x⟩ in ⟨x⟩` | 5 and 7 |
| ends for work | `f(n) = f(n)` and `f(n) = let r = f(n) in r` | 3 and 99 |

- **What is missing:** no line says where a `let` ends, and none says that a `let` is waiting for its first part. E4's MEMBERS says so itself: "An open analysis or let has no item in any of the lists". The end of a branch has no line either; whether that alone can hide a difference I did not test.
- **What it means for the edition** (PROPOSED). If each LiveCheck writes `values` and `calls`, as the draft wants, the record *tells* the number. It still can't be *checked* without the start. Either the page says "keep the start", as E4-e already does for other things, or an open `let` gets an item in a list. The first costs nothing; I would take it.
- The draft's `calls` puts open calls and kept names into one number. The display needs them apart, so PROPOSED: three members, `values`, `calls`, `names`.

## 2. The tool against the older models

[results/compare.txt](results/compare.txt): 1024 runs, each check compared in its three numbers with `alive.py` and `count.py` of dot/0563, the peak also with `model.py` of dot/0624.

| | Runs | alive.py, count.py | model.py of 0624 |
|---|---|---|---|
| the 150 documents | 150 | no difference; all hand answers met, also one below the peak | no difference |
| the 30 documents | 30 | the same | no difference |
| the shelf, 15 programs with two inputs | 30 | no difference | no difference |
| set of edition 4 | 631 | no difference | 3 not modelled (its own bound on widths) |
| set of edition 3 | 173 | no difference | **3 differences**, below |
| my three by hand and seven starts of docs/start | 10 | no difference | no difference |

model.py was only asked where a run ends in a result. Its three differences, settled by hand:

1. `four-heads-fail-and-a-self-call-starts-at-the-first-again`: 8 against my 14. The fourth rule asks for `a.0(a.0(⟨⟩))`; the argument is `a.0(a.0(a.1(1)))`. E3-c: "An empty child list requires empty tuple payload". So the rule doesn't fit, the last one does, and the run goes on to `f.y`: f1 = ⟨1⟩ (2), two cases (2+2), two open calls, two names of `d`, and 4 asked: **14**. The model lets an empty list fit anything. **Its fault.**
2. and 3. `a-rule-variable-outlives-an-arm-of-its-name`, `an-arm-in-rule-zero-with-the-name-of-its-variable`: it breaks off. A rule's variable and a branch can both be called `f.r0.b0`, and it keeps them under one name. By hand 0+2+1+3 = **6** and 1+2+1+2 = **6**, as the tool says. **Its fault.** My first form had the same fault, and this set found it, before I had opened a model.

None of these three is on the shelf or among the 150 and 30, so those agreements stand.

**Planted faults** ([results/plant.txt](results/plant.txt)): each of thirteen faults in the tool is noticed by several sets. Four damaged records are refused; one that breaks off is named "broken off". The tool doesn't recompute a sum or a price, so a wrong digit in a value can pass it: it is no checker of records.

## 3. The choices, on every program

[results/shelf.txt](results/shelf.txt), 30 runs. A second program, written by a subagent from the rules without sight of the tool, gives the same number in all 30 runs under five rules ([oracle/](oracle/), [results/oracle.txt](results/oracle.txt)). The older study's columns agree too, but for 01 input 2: it had raised that run's allowance.

**A call in last place of another definition.** If it lets its caller go, *except for the first call*: 09 77→58 (both inputs), 10 101→78 (both), 12 second input 185→170, 13 second input 64→54, 15 20→9 and 780→19. The other 22 runs don't change. *Without the exception* 20 runs change: also 03 (18→16), 04 (24→22), 05 (3→1), 07 (9→5), 11 (90→77), 13 (82→58), and 09, 10 and 15 more (44, 57, 17).

**Is it 780 and 19? Yes.** 780 = 415 digits + 74 open calls + 289 names + 2 asked, at step 1352 of 1353. 19 holds with the exception, 17 without.

| Digits of the word | 12 | 24 | 48 | 96 | 192 |
|---|---|---|---|---|---|
| draft | 74 | 154 | 326 | 702 | 1514 |
| let go, but not the first | 13 | 15 | 17 | 19 | 21 |

(Words 101101…, so 96 digits give 702 and not 780.)

**To a visitor I would say:** "The machine needs to remember only where it is and the remainder. 19 is that. 780 is what you get if every step is counted as waiting for the next one, though it has nothing left to do. That is a rule of counting and not a need of the program; a compiled program of edition 4 doesn't store it."

**Names nobody reads.** Two different questions had been mixed. *Never read anywhere*: 113→77, 101→66, 780→636, about a third at most, as the older page said. *Not read any more*: 113→45, 101→37, 90→49, 780→90. The older page asked the second and gave the number of the first. (An older table, `three-last-diffs/c/names.txt`, has 113→45 too.)

**Names of waiting calls free:** 113→39, 101→24, 77→18, 780→491.

**Together:** once last calls let go, dropping unread names changes nothing in 15 (17), but still takes 08 from 113 to 45.

## 4. What a compiled program stores

The runtime of the base has **no** count called `largest_alive`; it prints totals (`blocks_allocated`, `blocks_freed`). So I linked [compiled/count.c](compiled/count.c) to it in a scratch copy, which keeps the greatest value of its own counts. gcc, Linux, `-O0`; the compiler script is that of `ramsey-compiled`. Every compiled run wrote the evaluator's record, byte for byte. *Blocks* and *bytes* are above what stood there at the first line; *stack* is in bytes.

| | | 12 | 48 | 192 | growth |
|---|---|---|---|---|---|
| 03 sum | tool | 75 | 375 | 1863 | n, times the length of the numbers |
| | blocks, bytes | 13, 1200 | 49, 4512 | 193, 17760 | n |
| | stack | 7664 | 22128 | 79696 | n |
| 04 tuple | tool | 94 | 434 | 2070 | n, times the length of the numbers |
| | blocks, bytes | 14, 1292 | 50, 4604 | 194, 17852 | n |
| | stack | 9344 | 28352 | 104448 | n |
| 15, edition 4 | tool, draft / let go | 74 / 13 | 326 / 17 | 1514 / 21 | n / length of the numbers |
| | blocks, bytes | 3, 280 | 3, 280 | 3, 280 | **none** |
| | stack | 3648 | 3648 | 3648 | **none** |
| 15 under edition 3 | blocks, bytes | 10, 924 | 34, 3132 | 130, 11964 | n |
| | stack | 6800 | 18320 | 64400 | n |

- **Same order in 03 and 04**, but for the factor of the digits: small numbers all take one machine word, so the compiled program doesn't notice that 192 is longer than 12. INFERENCE: numbers beyond 32 digits would show it.
- **Not the same in 15 under the draft.** Edition 4 lets the build hand over such a call, and it does. "Let go" is the answer that fits what is stored. Under edition 3 the build may not, and then the draft's number has the right order.
- The names of waiting calls are really stored: about 400 bytes of stack for a call that keeps two (03), 530 for three (04).
- The largest thing is neither: the text of one record line, which lists everything pending, takes 266,198 bytes for 03 at 192.
- On the shelf ([results/compiled-shelf.txt](results/compiled-shelf.txt)) the blocks follow the *values* and calls, not the names: 08 has a peak of 113 and 14 blocks.
- **NOT RUN:** 07 and 14, which the compiler refuses here (rules that may not fit), and 12's second input.

## 5. The pictures, before a stranger

[pictures/](pictures/), written by the tool. A subagent that knew nothing of Loom saw only the four pictures, in a first form.

- **Understood:** four kinds of things held; why 03 climbs and falls; that names make up 08 and the table 14; that 15 piles up. It expected 19 from a sensible system "provided it really releases those calls". It found where a limit of 100 would stop 08 and 15.
- **Not understood:** whether it is bytes; that each picture has its own scale; "slots", "asked for by the step", "draft rule"; why the digits grow in 15; how 19 would look.
- **Changed after that:** a line under each title, plainer words, a caption that names the digits in 15, and the course under the other rule as a line. **The changed form wasn't shown to anybody.**

## 6. The owner's page, before a lay reader

A subagent read a first form as the owner. It could decide 1 to 3, not 4 and 5. It asked for a column with the outcome of my leans, for what a compiled program does with an unread name, and for less history. The page was rewritten so ([results/owner.txt](results/owner.txt) has the numbers). **The rewritten page wasn't shown to anybody.** Setting 5 aside is my proposal; the draft still has it.
