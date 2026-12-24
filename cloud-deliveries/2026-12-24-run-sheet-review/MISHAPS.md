# Forty mishaps: the expected answers, before the first run

Frozen 2026-12-24T06:55:03Z, before any of them ran. SHA-256 of the scripts then: `c3d728d225bf164f485c23c96e6dd4f90814f74f9831dcb20cc24969df95d0af` mishaps.py  `0400a8e832a744404008e5f45f7563a177b72ab38f9decb58b5704ea4687aa6c` player.c  

Answer: exit of `run`; is there a folder with a sheet; exit of `check`; exit of `check` with the program.

| | Mishap | Expected |
|---|---|---|
| 1 | a byte order mark before the first line | `3 sheet 3 3` |
| 2 | the lines come as UTF-16 | `3 sheet 3 3` |
| 3 | a line in the middle that pays nothing is lost: only the second run can tell | `0 sheet 0 1` |
| 4 | a line that pays nothing stands twice: only the second run can tell | `0 sheet 0 1` |
| 5 | one digit of the result is another (7 to 5): only the second run can tell | `0 sheet 0 1` |
| 6 | 4096 zero bytes inside, as after a loss of power | `3 sheet 3 3` |
| 7 | an empty line after the last | `3 sheet 3 3` |
| 8 | an empty line before the first | `3 sheet 3 3` |
| 9 | the lines go to the error output, nothing to the other | `3 sheet 3 3` |
| 10 | exit 2 and the only words are blanks | `3 sheet 3 3` |
| 11 | exit 1 with words like a refusal | `3 sheet 3 3` |
| 12 | a Rust program panics (exit 101) | `3 sheet 3 3` |
| 13 | the program gives another number at each run | `0 sheet 0 1` |
| 14 | the lines have exactly 64,000,000 bytes, the most allowed | `0 sheet 0 0` |
| 15 | one byte more than that | `3 sheet 3 3` |
| 16 | a daemon in a session of its own writes a line a second later: not in the record | `0 sheet 0 0` |
| 17 | the program cuts its own input file to nothing after reading it: start.json is whole | `0 sheet 0 0` |
| 18 | the program moves its own file away while it runs | `1 none - -` |
| 19 | the program's file has no right to be run | `1 none - -` |
| 20 | the program is a folder | `1 none - -` |
| 21 | the program is for another processor | `1 none - -` |
| 22 | the program's file is empty | `1 none - -` |
| 23 | the program is called `-ev äö ⟨1⟩`, given without a folder, and PATH has another of that name | `0 sheet 0 0` |
| 24 | built anew before the second run: another fingerprint, the same bytes, and the check says ANOTHER | `0 sheet 0 0` |
| 25 | the start is empty | `2 sheet 2 2` |
| 26 | the start has a byte order mark, as PowerShell 5.1 writes it | `2 sheet 2 2` |
| 27 | the start has a member twice | `2 sheet 2 2` |
| 28 | a start whose key is too long for a command line (3,000,000 letters) | `1 none - -` |
| 29 | the start comes through a pipe, /dev/stdin | `0 sheet 0 0` |
| 30 | the folder's parent doesn't exist | `1 none - -` |
| 31 | the folder's name is a link that leads nowhere: the link stays | `1 none - -` |
| 32 | no free entry on the disk after the folder itself (a disk with two inodes) | `1 none - -` |
| 33 | sent through a mail program: stderr.txt, which is empty, is left out (check: No); a second folder gets CR LF (check: No); a plain copy is right | `0 1 1 0` |
| 34 | an editor lays run.json out anew: same content, so finished, but the sheet's fingerprint is another | `0 0 other` |
| 35 | check with an empty PROGRAM (a variable that isn't set): the second run was asked for, so no yes without it | `1` |
| 36 | TMPDIR names a folder that doesn't exist | `0 sheet 0 0` |
| 37 | only four files may be open | `1 none - -` |
| 38 | the folder where the tool was started is deleted | `0 sheet 0 0` |
| 39 | the tool can't print (its output is a full disk): it doesn't say yes, and the sheet is whole | `not 0, sheet, 0` |
| 40 | the tool is killed (SIGKILL, SIGTERM) at 60 moments, 30 MB of lines: a sheet that checks as finished is whole, else No | `0 wrong of 60` |

## What came out

SOURCE: [the form as delivered](results/mishaps-delivered.txt), **38 of 40**; [the final form](results/mishaps-final.txt), **40 of 40**. No expected answer was changed.

- **Case 1, a false `finished`:** Python takes a byte order mark away in silence when it is given bytes. Mended.
- **Case 35, a second run left out:** `check FOLDER ""` ended with 0, though a second run was asked for. Mended.
- **Cases 3 and 4 failed at first because of my script**, not the tool: `first.json` has no line that pays nothing. They now take a start of edition 3's set that has such lines. The script's hash above is that of the first version.
- Case 40 was repeated with each form: 60 moments, no folder that checks as `finished` without being whole. It can happen that the tool is killed after the last file is written and says "No sheet", though the sheet is there and whole.
- Case 28 has 3,000,000 letters; the limit on Windows is much lower (INFERENCE), with the same answer.
