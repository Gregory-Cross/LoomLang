# Three last diffs

- **A. Proofs: GO.** No theorem and no definition under one was weakened; built from nothing with one thread; both orders of installing end in the same tree.
- **B. Run sheet: GO.** Both lines of the tool are right, the last sentence was understood blind, and patches and tests pass on edition 4's final series too.
- **C. Memory limit's page: GO with one sentence mended. Its OWNER.md: STOP for the old text, GO for the new one**, since the old one called something decided that the register leaves open.

**Still open**

1. **Owner:** the sentences of A's patches 15 to 19, and the three questions of [c/OWNER.md](c/OWNER.md).
2. **A reader for my own lines**, of which nothing in A or B waits: [a/more-pins.patch](a/more-pins.patch) (optional, 42 lines of the check) and the one sentence in [c/PAGE.diff](c/PAGE.diff). OWNER.md's final text had a fresh lay reader and wasn't changed after.
3. **Windows and PowerShell 5.1: NOT RUN.** I had PowerShell 7.4.6 on Linux.
4. The register needs a row if the limit is to come after edition 4.

Written 2026-12-24T09:10:08Z. SOURCE, run here on Linux, unless marked.

## A. The proofs

[a/READING.md](a/READING.md) · the exact list of commits with their messages: [a/COMMITS.md](a/COMMITS.md)

In order: three-installs 01, 02, 03, 05, 06, 07, 08; then a/package 09 to 14; then those of 15 to 19 that the owner wants.

| | Message |
|---|---|
| 09 | Prove how a run is made of the runs of its parts, for every program |
| 10 | Prove what program 06 of the shelf answers |
| 11 | Prove that a yes of program 08 of the shelf means prime |
| 12 | Prove that program 10's yes means the least solution |
| 13 | Say what is proved of programs 06, 08, 09 and 10, and check it |
| 14 | Add the programs of the shelf to the list of theorems |
| 15 | Say on the shelf's page which programs are proved |
| 16 | Say on the page of program 08 what is proved |
| 17 | Name the authors of the criterion on the page of program 08 |
| 18 | Say on the page of program 06 what is proved |
| 19 | Say on the front page what is proved of three example programs |

- **Statements:** 24 theorems have the same type and the same definitions under them as in the forerunner, compared inside Lean. Of the two on program 10, one is the same and one is stronger.
- **Can a definition be emptied while every pin stays? Yes: seven of my eight weakenings were noticed by nobody.** That is a gap in the guard against later changes, no fault in today's text. The optional patch closes it: eight of eight.
- **The 981 KB:** in no commit, no patch, no page.
- One message of three-installs says too much (08, "are right"); a better one is in COMMITS.md.

## B. The run sheet

[b/READING.md](b/READING.md)

- 259 of 259 tests pass on main and on edition 4; the pages' check gives 103 of 103 there.
- 1,686 runs of edition 4's own set: the sheet's word fits edition 4's page each time. "Refused for work" is `finished` with a `stop`, and the sheet's page says so. Exit 2 with other words, which this evaluator never gave, is `refused` for the sheet and incomplete for edition 4. PROPOSED: one sentence for the page, after edition 4.
- `WINDOWS.md`: all blocks and ten of the eleven checks were typed; each gave what the page says, except that check 1 counts 259 on Linux.

## C. The memory limit

[c/READING.md](c/READING.md)

- The added examples are right by hand, and in the evaluator with the limit, which I built.
- The mended sentence: working room for a short division and for `shl` was given too low.
- Every number of OWNER.md has its place of measurement; those of question 1 had no output on file and now have one.

## Who did what

Four subagents, readers only: one for the run sheet's page, three lay readers for OWNER.md. All else, and every judgment, is mine.

Lessons: a comparison that prints no difference may have compared nothing: my first one in Lean had failed in both trees and looked like agreement, so count what was compared before believing it.
New ideas: PROPOSED · let `Audit.lean` print one hash for each main theorem with all definitions under it and hold it against a kept list, as a/Dump.lean can; then no definition can be emptied unseen and no pin has to be written by hand (reference/lean); keep the output of every measuring script beside the page that quotes it (all owner pages).
