# Small numbers in variables: what it would bring

**For the owner: [OWNER.md](OWNER.md), one page.** Everything is PROPOSED; nothing went into the compiler. SOURCE: run or measured here on Linux, unless marked in the pages. The machine is shared: trust no single time by less than a factor of 1.5.

## Verdicts

1. **The supposition is wrong: the distance isn't about small numbers.** A trial compiler that treats every number as exactly as ours, in its own text, is 30 to 63 times faster with the same C options, middle 34. The C optimiser adds 1.5, a run-time test for small numbers 3.3, **a proof that they stay small 1.0 to 1.1**, paying at once 1.5.
2. **All together 31 to 770 times, middle 340,** without the list of steps. For program 20 that is about as fast as the program by hand in which each step pays by itself. 6,723 comparisons of answer, price and stop: none different.
3. **With the list on, the same idea brings 35.** Compiled text that holds the fixed pieces of each line writes the 6.3 GB of the graph on 42 points, byte for byte the same, in 0.94 s in place of 33. Nobody had asked for it; I think it is the best find here. The trial has no stops yet.
4. **How one can know it:** the program alone says it for 6 to 8 % of the number-making steps; with the start and the allowance for 57 to 77 %; the rest only a test at run time. The test is enough for all of them.
5. **In today's programs** making numbers is 0 to 16 % of the time where all are small; reading variables is 54 to 67 % outside the programs with long numbers.
6. **Several payments may be asked for at once** exactly if both sums are covered; otherwise begin again step by step. Proved in Lean, and tried.
7. **The proof** for such text: 5,000 to 9,000 lines (INFERENCE), nearly all for the form of the text, not for numbers. 15 of 26 suppositions fall away, some 5 are new, and one must believe `-O2`.
8. **My lean: nothing before the language is complete; then own text with the whole list.** A quick helper without the list only when a search is really too long.

## The three roads

| | Sessions (INFERENCE) | Gain with the list | Gain without | Closes |
|---|---:|---:|---:|---|
| 0. nothing before the compiler does all of the language | 0 | 1 to 1.5 | 1 to 5.8 | nothing |
| 1. a quick helper: "answer and price" or "I don't know" | 3 to 5 | 1 | 31 to 770 | nothing |
| 2. own text with the whole list | 10 to 20, and a new proof | 23 to 35 | as 1 | the old proof for the normal way; a memory limit must be settled before |

## Still open

1. **The owner's three questions.**
2. **A part of the 34 is care that the trial leaves out**: today's runtime tests its own work at each step. How much of it own text would still want isn't measured.
3. **The list by fixed pieces** has no stops, rules, division, long numbers, second observer or planned stops. The 35 is for two runs of one program, timed on one. A finished form may be slower.
4. **NOT RUN:** Windows, the pinned compiler, `check_pins.py`, refused storage, planned stops (223 starts of edition 4's set), one site as both operands (20), programs 07 and 14, edition 3's own set, other allowances from 2^50 on.
5. The judge of the trial was today's compiled program, not the evaluator, except for the list.
6. The gain for programs 08, 10 and 16 comes largely from GMP, a foreign library.
7. `bounds.py` is tried against 49 runs, not proved. It counts what was paid; paying at once needs one pass more ([04](04-payments.md), point 6).
8. Nobody but me has read the trial compiler. One reader read the owner's page; I rewrote it after that, and nobody has read the new wording.

## Where things are

| Task | File |
|---|---|
| 1 how one can know it, pushed before I read anything | [01-first.md](01-first.md) |
| 2 the shelf's numbers and their share of the time | [02-shares.md](02-shares.md) |
| 3 the trial and what the 300 are made of | [03-trial.md](03-trial.md), [tools](tools), [times](results/times.txt), [comparisons](results/same.txt) |
| 4 payments | [04-payments.md](04-payments.md), [Pass.lean](lean/Pass.lean) |
| 5 the proved reader | [05-reader.md](05-reader.md) |
| 6 with the list on | [06-record.md](06-record.md), [tools/record](tools/record), [results](results/record.txt) |
| 7 the roads and the design lines | [07-roads.md](07-roads.md) |
| 8 the owner's page | [OWNER.md](OWNER.md) |

Where my first page was wrong: I expected the allowance to give most bounds; on the shelf's own inputs the start gives them. And I took it for granted that the bounds matter.

The tools need a scratch folder in the variable `S`, made as `bare-time` says, with the trees `note` (base, eleven patches, `short-run`'s patch 1), `quick` (and `bare-time`'s five), `shelf` (and the five newer programs), `tick` (a copy of `note` changed by `clock.py`), the evaluator in `ev`, and these tools in `w` and `rec`. Subagents: one wrote the trial for the list, one the Lean file and most of 05, one read the owner's page; I repeated the first one's comparison on two starts, its time and a planted fault.

Lessons: before planning for the cause that a report infers, take that cause away alone and measure; here every number stayed exact, and a factor of 34 was there at once (tools/small.py, `num=big`).
New ideas: PROPOSED · let the present runtime keep the fixed pieces of each place's lines after making them once: no change of the compiled text or its proof, perhaps a good part of the 35, NOT RUN (compiler/m2/runtime/a1_records.c) · a run that makes the whole list and keeps only its SHA-256, so that a claim can be settled step by step later (short-run's note) · the trial as a second judge of prices and stops, since it shares no line with the runtime: 6,723 runs in minutes (compiler/m2/development) · random allowances on long runs as a kept test: only they found a wrong visit (tools/longsame.py)
