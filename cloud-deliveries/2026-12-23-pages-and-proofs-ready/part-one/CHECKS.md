# What was run

SOURCE unless marked. On Ubuntu 24.04 with OCaml 4.14.1, Python 3.13 and Chromium 159; main is `dcb7e119`. Start and end of the last run, from the clock: [started.txt](checks/logs/started.txt), [ended.txt](checks/logs/ended.txt).

## The patch

`git apply --check --whitespace=error-all` on a clean `dcb7e119` passes, and all 18 files are then byte for byte those in [pages/](pages/README.md). Nothing else changes. 14 files are new or were in the joined patch, 4 are the older pages. No file has CRLF line ends, before or after.

## Results by kind

| Check | Result | Seen to fail with |
|---|---|---|
| Every printed command, in an empty folder, as printed ([follow.py](checks/follow.py), [log](checks/logs/follow.txt)) | 10 of 10 end with exit 0 | see next row |
| Every shown output, byte for byte | 7 of 7 | one digit changed: [log](checks/logs/plant-output.txt) |
| 13 sets, 936 runs, ten of them refused | as the page says | one run more: [log](checks/logs/plant-count.txt) |
| Numbers on the pages, recounted by [model.py](checks/model.py), my own small evaluator written from the sheet alone | all | a wrong number, and a wrong price in the model: [log](checks/logs/plant-example.txt), [log](checks/logs/plant-price.txt) |
| Model against evaluator, step by step: the pages' starts and 1,500 random expressions | all equal, names of steps, payments and balances | the same wrong price |
| All of `follow.py` | 3,090 as expected, 0 not | |
| Links: 136 files and folders, 46 headings, 9 paths in backticks, on 11 pages ([links.py](checks/links.py)) | none broken | wrong file, wrong heading, wrong path: [log](checks/logs/plant-links.txt) |
| Browser: examples 2 and 3 as described, all 17 stepped to the end, the five example files and three changed ones; 11 drawn pages with 175 links ([browser.cjs](checks/browser.cjs)) | 300 as expected; no request outside the disk, no error | wrong result, wrong heading: [log](checks/logs/plant-browser.txt) |
| The Linux script itself ([helper.sh](checks/helper.sh)) | passes as it is | five faults, each noticed: [log](checks/logs/helper.txt) |
| Private things ([privacy.py](checks/privacy.py), [log](checks/logs/privacy-patch.txt)) | none added | address, home path, token, number of a machine |

The scripts of others, run again on today's main (their evidence, not mine): the reviewer's `follow.py`, [1,078 of 1,078](checks/logs/reviewer-follow.txt); the author's `msgs.py`, [48 of 51 quoted messages](checks/logs/author-messages.txt), and the other three are seen in the two `follow.py`; the playground's own comparison with the evaluator, [same output as the file on main](checks/logs/playground-compare.txt).

## How "as printed" was meant

- `git clone https://github.com/Gregory-Cross/LoomLang` was typed as printed, but a git setting led it to a local clone **with the patch**. The public address can't have the pages yet.
- `apt-get install` got `-y`. The packages were already there, so an installation from nothing is NOT RUN today. The reviewer did it on an empty Ubuntu.
- The line `Record: …` holds the path of the reader's own folder. The page describes it in words, and it was left out of the comparison.
- Pages were drawn by pandoc's reader for GitHub's Markdown, not by GitHub.

## Faults found

1. **`linux-quickstart.py … suites` broke off at the 13th set on today's main**, with `evaluator exit 2`. Since the change of names, five starts of that set must be refused, and the script didn't know it. Reviewed and joined pages both have the fault. Repaired.
2. **904 runs is no longer true: it is 936.** Repaired.
3. The same script said `Refused:` when the evaluator itself broke off (exit 3 to 5). Repaired.
4. The reviewed patch moved every line of `reference/ocaml/README.md` by two, and DESIGN-EXPLAINED.md cites that file by line. Repaired.
5. DESIGN-EXPLAINED.md, 13.1 and 13.7: "twelve suites", moved line numbers, and a quotation of the old rule for names. Repaired there only.
6. The message for a wrong label `K0` or `H0` was missing. Added.
7. The sheet's row for `case_of` was not exact. Repaired.

No digest was changed or added: the script reads them all from `run.py`. `compiler/check_pins.py` ends with `INCOMPLETE` (exit 2, `unexpected scanner tool entry for gcc.exe`) on Linux, on main without the patch just the same. So it says nothing here.

## Windows and macOS

INFERENCE, from reading each command. The Linux script imports `resource`, which Python has only on Unix, so on Windows it can't start; `sudo`, `apt-get` and often `python3` are missing too. On macOS `apt-get` is missing, and the script's memory limit may be refused. The pages send both to the browser and say that the build wasn't tried there. In a ZIP opened without unpacking, the page would lack its other files; the page says to unpack the whole ZIP.

## Private things

The patch adds no address, no key, no path of a computer. It names Gregory Cross (public in LICENSE and README) and SpysyWeeb (public in README); the added lines with these names are old text that moved, and the project's public web address, which holds the first name. `C:\temp` is only in removed lines; `C:\LoomBuild` is in a context line that is public already.

## NOT RUN

- Any real person as a reader. The two new readers were AI sessions ([READERS.md](READERS.md)); after their repairs the commands, numbers, links and browser were run again, but the pages weren't read again by a newcomer.
- The planted faults were seen before the readers' repairs and not all planted again; the check scripts are unchanged.
- Windows, macOS, Debian and other systems; Firefox, Safari and a screen reader on the pages.
- The link to LoomLang-previous: this machine may not open that address. The link to LoomLang answers.
- A clone from GitHub with the pages in it.
- The rest of DESIGN-EXPLAINED.md, about 1,600 lines. SOURCE: outside 13.1 and 13.7 it still cites `run.py` and DESIGN.md by line numbers, some of which have moved ("Nothing is proved" is cited at 1705 and stands at 1726).
- The theorems in `reference/lean/E3`: the front page only repeats what that folder's README says.
- Compiled programs.
