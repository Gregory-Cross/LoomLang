# The page, then the tool line by line

Line numbers are those of the final form, [tool/run_sheet.py](tool/run_sheet.py), 116 lines. All statements are INFERENCE from reading, unless a run is named.

## What the page promises

**A check without `No:`** means: the four files belong together, the sheet names the program's file as it was before and after the run, and by the page's rules the run ended as the word says. **After `It gives the same bytes.`** it also means: my own program gives these lines, this exit, this error output for this start.

**It doesn't mean** that a result is right, that the run ever took place, that the lines are complete, or anything about libraries, children or somebody who cheats.

Four sentences of the delivered page weren't true or were too narrow, and are changed:

| Sentence | Why |
|---|---|
| "a line can also be missing just before the end" | Much more can be missing. SOURCE, [results/lost-lines.txt](results/lost-lines.txt): of 4,014 lines taken out of genuine records one at a time, 1,081 aren't missed. 790 of them pay nothing and can stand anywhere; 291 are the last paid step. Any number of the last paid steps can go: of the 1,760 lines of `no-solution.json` the last alone is `finished` |
| "nothing was changed since" | A file added to the folder isn't noticed. Now: none of its four files |
| "an existing or exchanged destination" | The exchange was only looked for on Linux. Now: a folder that is there already |
| "It works for the starts of every edition" | 280 of the 936 runs of the 13 suites are called in another way and can't have a sheet: 132 of `b16`, 94 of `baseline`, 36 of `add-grid`, 18 certificates of `b13`. Now said |

The visitor found four more unclear places, see REPORT.md. Two sentences that I had written myself were wrong, one found by the visitor and the second reader, one by the second reader alone; both are mended.

## The lines

| Lines | Serve | Remark |
|---|---|---|
| 1 to 6 | the usage | right |
| 9, 10 | numbers of any size; 60 s, 64,000,000 bytes | tried at exactly 64,000,000 and one more. The 60 s hold for the program, not for Python's reading of its lines: a number of 1,000,000 digits took Python 3.13 one second and 3.11 21 s |
| 11 | the tests only | serves no promise; needed, since the players are scripts |
| 12 to 14 | names, kinds of an end, words of a crash | **changed:** Go's `fatal error: ` |
| 16 to 20 | strict JSON, fingerprints | **changed:** line 19 reads UTF-8 only |
| 21 to 23 | the key | the same as the runners make for all 656 program runs of the suites |
| 25 to 31 | nothing goes on running | the limits stand in its own comment |
| 33 to 51 | the run | the file that is measured is the one that is started; output goes to files that nobody can name |
| 53 to 75 | the word | each condition has a test now |
| 77 to 81 | the folder | **changed:** 5 lines in place of 16, see below |
| 83 to 90 | `run` | the sheet is written last, so a folder that broke off is no run record. A mistyped parent folder is noticed only after the run: a nit, left |
| 92 to 103 | `check` | **changed:** an empty PROGRAM is an error |
| 105 to 116 | words, exits, signals | if printing fails (a full disk behind `>`), the exit isn't 0 although the sheet is there. A nit, left |

**Simple enough?** Yes. One can read it in a quarter of an hour. Lines 39, 45, 68 (now 68 too) and 73 hold too much for one line. I left them, since each change needs a reader again.

## Why `publish` was changed

The delivered form had two ways of saving: on Linux through a handle of the folder, with a look before each file whether the folder was exchanged; on Windows into a temporary folder that is renamed at the end. The page says that nobody else may write there, so the first guards against what is excluded. The second has a price on Windows:

1. **A rename can fail for no fault of the user.** Windows doesn't rename a folder while a file in it is open, and virus scanners and the search index open new files. The finished run would be lost with `No: ... Access is denied`. INFERENCE from how Windows works; **not seen**: Wine renames such a folder without a word.
2. **Others couldn't read the folder.** SOURCE: both Windows builds of Python here (3.12.16, 3.14.11) hold the access list that `mkdtemp` gives a temporary folder: system, administrators and owner only. A renamed folder keeps it (INFERENCE). On Linux the files had mode 600 (SOURCE). But a run record is there to be given to somebody.

Now both systems do the same: make the folder, and put each file in it as a new one. What is there already is never used, followed or replaced. What went: if somebody exchanges the folder within the milliseconds of saving, `run` doesn't notice, only `check` does.
