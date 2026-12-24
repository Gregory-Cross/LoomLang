# Windows: read, tried in Wine, and ten checks

**Nothing here ran on Windows, nor in PowerShell.** SOURCE: Wine 9.0 with the Windows builds of Python 3.12.16 and 3.14.11: 234 of 234 tests of the final form, each. With a small program of my own in place of the evaluator, the Python commands of checks 2 to 6, 8 and 10 gave what stands below, but 10 `finished`. Wine isn't Windows.

## Point by point

| Point | The final form |
|---|---|
| Renaming over a folder | No rename any more. A folder that is there, also an empty one, is `No:` |
| Open files | During the run only temporary files outside the folder are open. While saving, a virus scanner that opens a new file disturbs nothing, since nothing is renamed or replaced |
| Ends of lines | All files are written as bytes. A program that writes CR LF is `unfinished` (Wine: yes) |
| Signals | No `SIGTERM` from outside there; Ctrl-C and Ctrl-Break end the program too. Ended in the Task Manager, the tool leaves the program running, and no folder |
| Children | At a limit `taskkill /T` ends the program and its children. A child whose parent has ended lives on, but can't change the folder (Wine: yes) |
| Spaces and letters | Program, start and folder with spaces, é, ä, ⟨ and 漢 work (Wine: yes). The console shows letters that it lacks as `\u27e8` |
| Name without `.exe` | The file named is the one that runs, not its neighbour (Wine: yes) |
| Long paths | Above about 260 characters: `No:` (without long paths switched on). At 300 in Wine: `No:` |
| A program that dies | A large number such as 3221225477: `unfinished` (Wine: yes) |
| PowerShell 5.1 | It drops an empty argument, so `check FOLDER $ev` with `$ev` unset is a check without a second run. The tool can't see that; the line `It gives the same bytes.` is missing then. It writes a byte order mark into files: such a start is `refused` |

## Install

In Windows PowerShell 5.1, in a clean clone. Don't write a patch with `>`: PowerShell 5.1 changes its bytes.

```powershell
git status --short                       # nothing
git fetch origin claude/cloud-2026-12-24-run-sheet-review
git archive --format=zip -o C:\LoomBuild\sheet.zip FETCH_HEAD cloud-deliveries/2026-12-24-run-sheet-review/patches
Expand-Archive C:\LoomBuild\sheet.zip C:\LoomBuild\sheet
$p = "C:\LoomBuild\sheet\cloud-deliveries\2026-12-24-run-sheet-review\patches"
Get-Content $p\SHA256SUMS | ForEach-Object { $h, $n = $_ -split '  '; "$n $((Get-FileHash "$p\$n").Hash -eq $h)" }      # True, True
git apply --check "$p\1-run-sheet.patch" "$p\2-pages.patch"      # nothing
git apply --index "$p\1-run-sheet.patch" "$p\2-pages.patch"
git status --short                       # 3 lines with A, 4 with M, all in docs/start
```

Back: `git apply --index -R "$p\1-run-sheet.patch" "$p\2-pages.patch"`. Both belong into one commit.

## Ten checks, at most ten minutes in all

First name your evaluator and a new folder; `R` saves typing:

```powershell
$ev = "C:\LoomBuild\evaluator\evaluator.exe"; $o = "C:\LoomBuild\sheet-checks"; New-Item -ItemType Directory $o | Out-Null
function R { py -3 docs\start\run_sheet.py @args; "exit $LASTEXITCODE" }
```

| | Type | Expected |
|---|---|---|
| 1 | `py -3 docs\start\test_run_sheet.py` | last line `234 as expected, 0 not` |
| 2 | `R run docs\start\first.json $o\a $ev` | `finished:` with `"result": 7}`, `program ...`, `sheet ...`, `exit 0` |
| 3 | `(Get-FileHash $ev).Hash.ToLower(); (Get-FileHash $o\a\run.json).Hash.ToLower()` | the two numbers of check 2 |
| 4 | `R check $o\a $ev` | `The files are ...`, `Run again with the same program.`, `It gives the same bytes.`, the lines of check 2, `exit 0` |
| 5 | `Copy-Item $ev "$o\my ev é.exe"; R run docs\start\first.json "$o\ä b" "$o\my ev é.exe"` | as check 2 |
| 6 | `R run docs\start\first.json $o\a $ev` | `No: run folder already exists`, `exit 1` |
| 7 | `Get-Content docs\start\first.json \| Set-Content -Encoding UTF8 $o\mark.json; R run $o\mark.json $o\b $ev` | `refused: program: start document: unexpected byte at byte 0 ...`, `exit 2` |
| 8 | `1..30 \| ForEach-Object { (R run docs\start\first.json "$o\r$_" $ev)[-1] } \| Group-Object -NoElement` | one line: 30, `exit 0`. This is the check for scanners |
| 9 | `(Get-Acl $o\a).AreAccessRulesProtected; (Get-Acl $o\a\record.jsonl).AreAccessRulesProtected` | `False`, `False`: the rights are those of the folder above |
| 10 | `$l = "$o\" + "x" * 230; R run docs\start\first.json $l $ev; R check $l` | twice the same exit: `No:` and 1, or, if long paths are switched on, `finished` and 0. Never a `Traceback` |

If check 8 shows another line, look at the words of that run and don't install.
