# An attack on textcheck.py

**Afterwards** (written by the checker's author; all below is the attacker's report on the version before): A1, A2, B1, B2, B3 are refused now. C1 is accepted. C2 is answered with OUTSIDE and its name. Of the harmless texts, more than one table of formals and other words in the diagnostics stay free and are named in the head; the rest is refused. The attacker's script on the present version: [results/attack.txt](results/attack.txt), no win. The attack took 40 of the 60 minutes.

Made on 2026-12-24 from 01:59 to 02:38 UTC. Stopped because no idea with a chance was left. Repeat: `python3 tools/attack.py` (72 s here, environment as for `lab.py`; a number after it scales the drawn parts). Line numbers are those of the attacked `textcheck.py`, SHA-256 a29424e492f4a3d3….

**Result.** The checker was fooled in seven ways. In two an accepted text compiles and every run of it is refused; in three it doesn't compile; in two a right text is refused. No accepted text wrote a wrong record, held a value at the end, or crashed.

## Wins

| | Smallest example | What happens | Line that lets it through |
|---|---|---|---|
| A1 | `d(p) = p`; add `open_subject loom_a1_subjects[0]={0};` and put `loom_a1_subjects,0` for `NULL,0` in the image | ACCEPT. `valid` in `a1_runtime.c` wants both or neither, so every run ends as a fault without a record | 228 (`part` takes a table of 0 places) |
| A2 | `d(p) = p`, and `y(q) = case_of q a [0 b -> y(b)] else q`, which only itself calls. Leave out the body of `y` and put the branch's variable in cell 0 (`arms_6` and the row of its read) | ACCEPT. `valid_analysis` refuses cell 0 in a definition that some row calls: every run is a fault | 199 to 209 read the cells of a row, but only `body` checks them, and 172 asks for a body only where another body calls |
| B1 | `d(p) = f(p)`, `f(x) = (d(x))`; leave out the prototypes, or give one another number | ACCEPT, doesn't compile (a function is used before it is declared) | 167 |
| B2 | `d(p) = p`; leave out `cell loom_a1_projection={0};`, or write it twice | ACCEPT, doesn't compile | 160 |
| B3 | `d(p) = p`; a diagnostic text `"full destination root\"` or `"full destination \x"`; or with a call, one `case` label twice | ACCEPT, doesn't compile | 139 (a free backslash), 140 and 170 (labels may repeat) |
| C1 | `d(p) = p` with a number of 4,301 digits in the pool or in the grant | REFUSE "not read: ValueError" for the emitter's text; its runs are right. Seen only from the command line: `a1_emit.py` lifts Python's limit for the whole process, so any tool that imports `lab.py` hides it | 381 |
| C2 | 21,000 tuples in one another (the tree walk fails from 19,995), or 11,000 lets (9,000 pass) | REFUSE "not read: RecursionError"; the evaluator runs the start. The image was not run | 379 |

## Accepted, harmless, and not in the head's list of what is free (d)

A table `sets` of 0 places that the image names (runs are right; ISO C has no array of 0 places) · no body for a definition that nothing else calls, and then *any* cells in its rows (77 was taken): such rows do not say what the program means · two bodies of one definition, with calls to either · a prototype of a function that isn't there · two tables of formals for one definition · the row of a jump may name any cell of the frame, also a parameter's · the words and cell numbers of the diagnostics, also with `\0`. Runs of each were equal.

## What was tried

| | Count | Wins |
|---|---|---|
| By hand | 33 attempts: tables, prototypes, bodies left out or doubled, diagnostics, jumps, numbers, depth, ten odd names, a choice of 0 cases, case 2^64-1 | those above |
| Walks: many accepted changes of cells in one text, then every table as small as the checker allows | 156 texts, 2,497 accepted changes of 21,185, cells from 4,318 down to 2,791; 3,276 runs, one text in four also in the development build and under the compiler's checks of memory and undefined behaviour | none |
| Blind edits of one to three lines or numbers | 39,565 texts of 84 programs, 716 accepted, 465 of them run (6,482 runs) | B1, B2 only |
| Walks and edits on programs of the corpus | 17,642 edited texts, 277 accepted; 227 texts run. A longer second round was cut by its time limit and has no counts; it printed only B1 | B1, B2 only |
| Odd starts under the emitter's text | 432: order of members, declarations as an object, numbers in binary, empty and odd labels, visits of 0 and 2^64+1, stops with odd causes, grants to 10^40 | none; all digests right, 864 runs equal |
| The program changed under the same text | 36,411 changed starts, 2,132 accepted; for each the emitter prints the same text | none |

The programs are those of `plain.py` with calls turned to any definition of the same arity (so also mutual recursion and calls of the entry), leaves made calls, and loops of 70. In six runs that ended at 64 frames, all lines before the stop's own were the evaluator's.

## What I believe can't be fooled, and why

- **The order of steps, releases and jumps.** Each line is compared as a whole with the one line that the tree asks for. Nothing is searched for or skipped.
- **Cells and tables.** Walks that merge cells down to what the checker allows, with the smallest tables, never met a full cell or a full table, also at 64 frames. The ticket that `a1_select` takes first is counted, since the way that isn't written puts its value while the subject is held.
- **The program's side.** The digest is of an encoding with lengths, so two programs don't meet in it, and each name, literal, number and choice stands a second time in a row that is compared whole.
- **Names and line ends.** The text is ASCII, all names go through one escape of three octal digits, and no pattern has `$` or a class with a line end.

All holes are at the edges: declarations and diagnostics that are matched by a pattern, rows without a body, and limits of Python.

**Not tried:** another compiler than gcc; the stack that 64 very large frames need (a try with 8,000 sites did not finish compiling); sharing near the emitter's limit of 100,000 copies; an exhaustive search over small programs.
