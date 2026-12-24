# Edition 4 in its real order

**Go, with the pages of this folder: [INSTALL.md](INSTALL.md) and [DAY.md](DAY.md).** Not with those of `last-lines-four`: they begin after commits that aren't on main yet.

**Main moved on 2026-12-24 while I worked:** the team put the shelf and the evaluator there itself (`b8747ba`, `8ba9ad8`). The pages here fit that main and begin with the proofs. The logs marked *old main* show the whole order from `c6ef29ca`, rehearsed before that; the last run was made again on the new one.

Written 2026-12-24T10:52:36Z, after everything else here was pushed. SOURCE unless marked.

## My lines

**On the pages:** almost only commands, and each was typed from the page on Linux. By the task's rule no further reader is needed for them. All changes of the two pages are in [checks/pages.py](checks/pages.py), each as an old and a new text. What isn't a command:

- the table "Lost in ..." of INSTALL. Its rows for 1, for 0 and for 2 and 3 were played through; those for A, B, for C, for 4, for 5, 7 and for 6 NOT RUN
- three commit messages, `before/proofs`, `more`, `sheet` (`.msg`): **they become public for good, and nobody but me has read them**
- [WINDOWS.md](WINDOWS.md), which is INFERENCE throughout

No line of the edition, of a program or of a test is mine.

## Verdicts

| | Part | Verdict |
|---|---|---|
| 1 | The mends of last-lines-four | **PASS.** The two series differ by them and by nothing else: the same Git tree. The three sentences are right ([ORDER.md](ORDER.md), end) |
| | Sentence 3 | right, and needed: a program that ends in order with exit 1 where a refusal is due is settled by nothing else. **The owner decides**: programs and judges in [EXITS.md](EXITS.md), the page without it in [no-third](no-third/README.md) |
| 2 | more-pins | **PASS WITH NITS, it goes in**: 11 of 13 weakenings seen, before it none ([PINS.md](PINS.md)) |
| | PAGE.diff | **PASS**, both numbers recomputed |
| 3 | The real order | **PASS.** Every patch applies unchanged, all forty names of the old table hold. What to print elsewhere: [ORDER.md](ORDER.md) |
| 4 | Rehearsal | **PASS** under `core.autocrlf=true`, cp1252, PowerShell 7.4.6 with the arguments of 5.1. After it 10,164 files, 0 other than in a clone with Linux's settings; a planted CR is noticed |
| 5 | Switched off, and a wrong byte | **PASS after a mend.** Below |
| 6 | What only Windows shows | [WINDOWS.md](WINDOWS.md) |

On the three sentences: (1) "no line of a record" is right; the next line of the page says "exit 2 and no line" of the screen, where the same could be added (a nit, no doubt about the rule). (2) "with a capital letter" means the word, not what follows; the sentence before it says so.

## Still open

1. **The owner's yes** to: sentence 3; the new folder `reference/lean/E3-shelf`; and on the day the new number of the source gate.
2. **The source gate's new number should be 2,863, 0 in scope**, not "near 2,800". Counted five times with the repository's tool and OCaml 5.5.2, on Linux.
3. **Windows and PowerShell 5.1: NOT RUN.**
4. The row on `L`, its record, and the six rows with a plan stand as they did.
5. The patches for the pages of the shelf (`a/package` 15 to 19) aren't in this order.

## The rehearsal

- **New main, the page as delivered, whole:** [new-main.txt](results/new-main.txt). Every answer as printed but for the four things under *can't run here* and the one test of the run sheet, both explained below.
- **Old main:** the whole order once ([whole.txt](results/whole.txt)), sections 2, 3, 6 and 7 again after a stop ([go-on-3.txt](results/go-on-3.txt)), section 4 again ([image-tests.txt](results/image-tests.txt)), its last page from the start to the end of section 3 ([final-page.txt](results/final-page.txt)). Rows 9 to 11 of DAY against a stand-in for GitHub ([day-9-to-11.txt](results/day-9-to-11.txt)).
- **In `whole.txt` section 4 fails:** my stand-in lacked a setting. In `image-tests.txt` all 23 tests end with 0, on the same tree.
- **A folder with a blank:** all blocks marked `both` pass, with the Lean builds. The runs with `--cmd` in section 3 can't take a blank, so the page forbids it. **A path of 223 characters:** A to D pass on Linux; on Windows the limit is 260 and the longest path below `$ROOT` has 120, so the page allows 60 for `$ROOT`.
- **Stand-ins:** images by OCaml 5.5.2 and GCC 13 of Linux, their suites, the source gate with that compiler, `check_pins.py` for all pins inside the repository, the compiled tests through the Linux stand-in of `edition-four-final`.
- **Can't run here, so they failed as they must:** `test_a1_import.py`, `gate_trial.py`, `long_rows.py` for its two starts (`_winapi`), and so the line that counts their digests.
- My first test clone of DAY went to `/seen` in this session's throwaway container, through a slip of my driver; its removal was refused, so it was left there.
- One test of the run sheet failed in the logs, `258 as expected, 1 not`: my driver ran in the background, where a shell hands on SIGQUIT ignored. In the foreground 259 of 259. It can't happen on Windows, where that part isn't run.

**What the rehearsal found in my own page, all mended:** PowerShell swallows a bare `--` handed to a function, so the second set didn't start; `git rev-parse --short` takes one name only.

## Switched off

`kill -9`, on the old main: in the evaluator's section (after its pins were written), in step 3 (during its tests), in section 3, in 0. **A fresh reader (a model), with the page alone,** brought the first two to their end. They found that the page led astray in one place: its reset also took away the patch of an earlier block, and the old folders made the next builds end with the 1 that is expected. The table in INSTALL is the mend. By it I went on after the other stops ([go-on-3.txt](results/go-on-3.txt), [go-on-D.txt](results/go-on-D.txt), [go-on-0.txt](results/go-on-0.txt)), and on the new main after a stop in section 3. The row for 0 was tried there on the folders of a finished run, without a kill ([new-go-on.txt](results/new-go-on.txt)). Every answer as printed.

## A wrong byte

One in each of the 19 patches, one at a time ([wrong-byte.txt](results/wrong-byte.txt)). **`Sums` in section A notices all 19**, before anything is done. If the list of digests were wrong too: 14 are noticed in their own step. The other five, in patches 3, 4, 6, 7 and 8, change no name that the old page prints; the new line `Whole HEAD` before the push notices them. The tests of the steps weren't run for this.

If main has moved, `git rev-parse HEAD` in section A shows it ([main-moved.txt](results/main-moved.txt)). It really did, once.

## NOT RUN

Windows, PowerShell 5.1, the pinned compiler, the launcher, the rows with a plan, the long rows, FREEZE.md and rows 12 to 16 of DAY, "Back" by `git revert`.

## Who did what

Three subagents: the Lean pins, the exits, and the blind reader of the page. I judged their results and ran samples of the second. All else is mine.

**The word:** go. Every patch, name and digest holds in the real order, the page was typed through and survives being switched off, and a wrong byte is stopped at the door. Before the first line the owner must have answered point 1.

Lessons: look at main once more before the last line of a report, since the ground can move during a run; and a page that says how to go on after a stop must be tried by a real stop in each section, since "take the rest away" was right in one section and wrong in the next.
New ideas: PROPOSED (1) one digest over the whole tree but the files that the PC writes, printed before each push (install pages); (2) `linux-quickstart.py` and `stream-loop.py` should ask for `program:` before they say "Refused" (docs/start); (3) three rows for `broken_off_test.py`: exit 1, a crash and exit 0 where a refusal is due (tests of judges).
