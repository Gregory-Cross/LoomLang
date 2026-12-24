# May the run sheet go into the repository?

| Question | Verdict |
|---|---|
| The run sheet itself | **Yes.** It works for editions 1 to 3 as they are, and for the edition 4 draft |
| The remade tool, c7c1cfc9 | **No.** The three old faults are gone, but it calls 672 of 2,910 genuine runs incomplete, 542 of them of editions 1, 2 and older profiles, and it can say `result` for a program that never read its start |
| A shorter tool | **Yes, this one:** 106 lines instead of 294. All 2,910 runs get the right word |
| Ready to install? | **After two steps:** a second reader, and ten checks on a Windows PC |

**Still open**

1. **Somebody else has to read the final tool.** I wrote it. A subagent attacked an earlier state and found five things that I then mended. Nobody has read the mended lines.
2. **Real Windows: NOT RUN.** The tests pass with Python 3.12 and 3.14 for Windows in Wine, which isn't Windows. The ten checks are in [WINDOWS.md](WINDOWS.md).
3. **For the owner:** scripts and compiled Loom programs can't have a sheet. A sheet for a script would name only the wrapper. PROPOSED: leave it so until somebody has an evaluator that is a script.
4. The commands of [INSTALL.md](INSTALL.md) were rehearsed with git on Linux, NOT RUN in PowerShell.

Unless marked, statements are INFERENCE from my own runs on Linux with Python 3.13 and OCaml 4.14.1.

## The seven parts

| | Where | In short |
|---|---|---|
| 1 | [PROMISES.md](PROMISES.md), [READING.md](READING.md) | Written from the page before the tool was opened. The tool promises too much in four places and too little for older editions and plain refusals |
| 2 | [ATTACKS.md](ATTACKS.md) | 42 played mishaps, a really full disk, signals, 278 limits on the real evaluator. A false `finished` is left only if the program itself ends with exit 0 and its lines are those of another program, or lack a free line or the last paid step. Only a second run shows that. **Not a full hour:** the whole session took 35 minutes, the attacks (mine and the subagent's) about 15 of them |
| 3 | [tool](tool) | See below |
| 4 | [WINDOWS.md](WINDOWS.md) | Line by line, and ten checks |
| 5 | [patches](patches) | Tool, page and tests go into `docs/start`, beside `read_record.py`. RUN.md, RECORD.md and CHECK-A-RECORD.md get one or two sentences each. `check_pages.py` now types the new page's commands too. Nothing under `compiler` or `reference` changes |
| 6 | [RUN-SHEET.md](tool/RUN-SHEET.md) | Two fresh subagents, one after the other, saw only the page. Both made and checked sheets without help and said rightly what a yes means. The first found six rough places, the second four. All are mended; nobody has read the last wording blind |
| 7 | [INSTALL.md](INSTALL.md) | Two patches on 875e89ad. They also apply after the six patches of the edition 4 draft |

## What went, and what it cost

- **The inspection of every event** (about 110 lines). It is the reason for the 542 false alarms. What stays: every line is whole and has the start's labels and grant, no paid step is missing in between, and the last line is an end that the start allows.
- **The threads, the hard link and the placeholders in the command.** The program reads and writes temporary files, and the folder is written after the run. All evaluators here that write records are called the same way, so the command needs only the program's name.
- **The new folder for each run of `linux-quickstart.py`.** That patch broke 4 commands on the visitor pages. A sheet is now made by its own command.

Of the author's 37 played cases, 24 end the same ([list](results/author-tests.txt)). Of the other 13, ten have lines that contradict each other or lack members, which no ordinary mishap makes, and no-context must pass for later editions. One repeats a member, one is an exit 2 with the words "out of storage", now `refused` with its words shown, and one leaves a child behind, now `finished`.

## What ran

| What | Result |
|---|---|
| 2,910 runs through the short tool: 1,524 of the suites and edition 3's test set, 188 mixed starts, 1,198 of the edition 4 draft | same bytes as through a pipe, right word, all of them |
| `test_run_sheet.py`, Python 3.10, 3.12 and 3.14, warnings as errors | 176 of 176 |
| the same in Wine, Python 3.12 and 3.14 for Windows | 162 of 162 |
| the tests against 41 planted faults | all 41 seen ([list](results/planted-faults.txt)) |
| `check_pages.py` with both patches | 89 as printed, 0 not |
| the same with the author's patch | 81 as printed, 4 not |

One of my expected answers was wrong and I changed it after the first run: when somebody drops a file into the folder during the run, the right outcome is `finished` with the program's own lines, not "no sheet".

NOT RUN: macOS; a real evaluator on Windows; a loss of power; the evaluator in `contrib`, which is called differently and can't have a sheet.

Lessons: test a checker first on many genuine cases, not on planted faults: 2,910 real runs showed in seconds what 49 tests of made-up lines had hidden, and a second pair of eyes found the exit code that Python loses when the caller ignores SIGCHLD.
New ideas: (1) other scripts here that start programs may lose exit codes in the same way: look for it in `linux-quickstart.py`, edition 3's `run.py` and the launcher; (2) keep the 2,910 runs as one command, so that every new tool for records is tried on all editions; (3) the author's inspection of events could start the missing checker of records, with one table for each edition; (4) `read_record.py` could take a run folder and check the sheet before the sums.
