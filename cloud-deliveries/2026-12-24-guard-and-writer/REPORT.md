# One guard, one writer, one page on the layout

- **Part 1, the proofs' guard: GO.** Edition 3 now, in place of `e3/06`; edition 4 after its freeze. One patch each.
- **The two sentences for THEOREMS.md: GO.** Both say what the theorem says.
- **Part 2, page, writer and test: GO**, after the steps of last-lines-four. One version serves both bases.

Order and commands: [INSTALL.md](INSTALL.md). Written 2026-12-24T14:22:42Z. SOURCE, run here on Linux, unless marked.

## Still open

1. **Another reader** for the few lines at the end.
2. **For the team:** on the day when a *new* theorem comes in, its number is new too, and the pins are read with the signs of the proof files. `pins.patch` would notice most tricks on that day. I left it out for its 110 lines and wrote into the README what to look for instead.
3. **For the team:** nothing runs the writer's test by itself; a section in `compiler/README.md` names it. The repository has no list of kept tests.
4. A rule that the page itself has wrong passes the writer. Only runs beside the evaluator show it.
5. **NOT RUN:** Windows; the pinned compiler, and so `check_pins.py`; any compiled C; Python 3.14.

## Part 1. [guard/READING.md](guard/READING.md)

- **What stays:** the fingerprints, which now look for axioms too; from `names.patch` that the kernel reads `Shelf.lean` and that the sources are compared before and after the build. New is one false example, which shows that the pins are read at all.
- **What goes:** all rules on names, the constants brought into the audit, the search for words, the refusals of instances and elaborators. They refused honest files, and what they noticed is noticed otherwise.

| | Edition 3 | Edition 4 |
|---|---|---|
| from nothing, one thread | passed, 9 min 39 s | passed, 8 min 22 s |
| the folder's planted files | 68 of 68 | 36 of 36 |
| faults of the folder `E3`, 40 of them NOT RUN before | 45 of 45 | |
| all files of the earlier sessions and 8 of mine | 33 wrong ones noticed, 27 honest ones pass | |

- One file passes and is meant to show the limit: a changed file of the shelf together with a proof file that meddles with its reader. The README names it, with what a proof file can do to compiled files.
- **Whoever adds a program** finds the lines to add in both READMEs, in one paragraph.

## Part 2. [writer/READING.md](writer/READING.md)

- **The page** is `compiler/m2/machine/LAYOUT.md`, 17 rules, each with whether an edition demands it. Two fresh readers planned five programs by hand from it. The first found one sentence that reads two ways; for the second, after the mend, **none of 418 answers differed** from the emitter's.
- **The writer** is one module of 600 lines, with the number of open calls as an argument and the page's rule beside each step. The walk and 0602's part don't belong in it.
- **The test** compares 1,067 texts, 1,086 on the second base, for 64 and for 130 open calls, in under 20 s: 0 differ. It notices 20 of 20 slips, the thirteen among them, in about a minute.
- **Edition 4's set has no call that is handed over**, so a test on the two sets alone would never have tried that rule. The test takes the hand-over starts, the shelf and five kept programs too.

## Lines that nobody but me has read

- `E3/checks/Fingerprint.lean`: the loop from `rootOf` to `below`, 18 lines, which looks for axioms.
- `checks/check.py` of both folders: the function `check`, and in `faults` the seven lines from `pins` on.
- The false example in both `Audit.lean`, and the last three paragraphs of `E3-shelf/README.md`.
- In LAYOUT.md the sentences of L5, L10, L15 and L17 that I changed after the second reader.
- `layout_writer.py` was written by a subagent and read by me. The test checks it whole; if you read only some of it, read `find_tables`, `find_groups` and `Tree.choice`.

Lessons: have a page tried by somebody who plans from it by hand before a program is written from it; the reader found in minutes the sentence that its author, who knew the answer, couldn't see. And look at why a planted fault was noticed: two of mine were first refused for another reason than the one that I meant.
New ideas: PROPOSED (1) `guard/everyfile.py` as the kept list of wrong and honest proof files for every later guard (reference/lean) · (2) a hand-over start in edition 4's own set, which has none (editions/E4/tests) · (3) a test that counts its cases by kind and fails when a kind gets rare, as the writer's does, for the other comparisons too (compiler/m2/development).
