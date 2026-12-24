# Two tools of Loom, read by somebody else

**A. `b/limits.patch`: STOP, only because its runs are missing.** The reading found nothing that must change. OCaml isn't on this machine and its installation was refused, so neither tree has run it here.
**B. `a/checker.py`: GO.** The 32 lines are right and no hole is left that I could find; every yes was compared with the compiled program.

**Still open**

1. **For A:** one run of `limits.py` on main and one on edition 4's tree, each ending in `PASS`, and one planted fault that ends in `FAILED`. Steps 1 to 5 of the author's WINDOWS.md are that for main. If they come out so, it is a go, with [COMMIT-MESSAGE.txt](a/COMMIT-MESSAGE.txt).
2. **For the owner:** the checker's place, `contrib/text-checker`, and the sentence for users. I propose another sentence, since the present one doesn't say that a yes speaks of one start only. [D-WHERE.md](D-WHERE.md)
3. Before the line with the runtime's Git name goes into a README: edition 4 changes that name.

## A. The test of the limits

[LIMITS.md](a/LIMITS.md). SOURCE: the patch applies to both trees; each of the seven texts that it replaces stands exactly once in the staged sources of both; so does the text of WINDOWS.md's planted fault. The six faults of my own, and two more, were planted in a stand-in for the evaluators, which tests the judgement of `limits.py` and nothing of the evaluator: six of the eight were seen.

- **Green when it shouldn't be:** if neither evaluator writes a record for `linked-exact`. It hides a lost record, not a missed limit. One line closes it: `a/one-line.diff`, PROPOSED, not needed for the go.
- **Another evaluator than the one beside it:** closed for eight limits, still possible for the five that aren't met at the real number.
- **`core.autocrlf=true`** can stop the first step of WINDOWS.md, if the patch comes out of `git archive COMMIT:FOLDER`, but changes nothing silently. No block uses the name `r`.

## B. The checker

[CHECKER.md](b/CHECKER.md), and the list of columns, [COLUMNS.md](b/COLUMNS.md), which was pushed before I opened the author's. No column that the runtime reads is left free, but cells on a path that this start doesn't take.

- 72 neighbours, 35,426 tables with several changes at once, 1,024 stored and 582 drawn runs, 726 runs on edition 4's tree: no wrong yes for an admitted start. The checker as delivered fails the same neighbours and changes, so they can find a hole.
- **3,000,000 bytes** can be derived: it is 4,000,000 exactly. `b/two-lines.diff`, PROPOSED; the present number is safe.
- **400,000 steps** protects time and above all memory, about 2.4 GB at the limit (INFERENCE from 577 MB at 95,029 steps). No yes depends on it.
- Two statements beside the file are wrong, without harm: the bound of 166 cells doesn't keep a frame under 4,000 bytes, and a right run does call `a1_cell_full`.

## C. The split

[C-SPLIT.md](C-SPLIT.md): yes, as a second file. It writes the text again and compares bytes, so kinds 01 to 23 can't arise, and a yes holds for every start. What is then left to trust is the emitter's plan of cells; a walk over the full cells of each path would cover most of that.

## NOT RUN

Everything that needs OCaml: `limits.py` on both trees, faults in the evaluator itself, the evaluator's record beside the checker's. PowerShell and Windows. Another C compiler than gcc. The proposed one-line and two-line changes have no reader.

No subagents were used: the two parts were small enough for one reader.

Lessons: a control makes a "no hole" worth something: the same neighbours, run on the version before the mends, must find holes.
New ideas: (1) let the evaluator's limits be read by an option, so that `limits.py` needs no second compilation; (2) a walk over the full cells of every path in the emitter's own tests, which no run of single starts replaces; (3) bring a built evaluator for Linux, with its digest, as a release file, so that a reader without OCaml can still run it.
