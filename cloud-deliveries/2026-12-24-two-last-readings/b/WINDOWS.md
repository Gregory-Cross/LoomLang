# Install on Windows, and eleven checks

**NOT RUN on Windows.** This page replaces the install and the checks of the first review's `WINDOWS.md`; its table "Point by point" still holds. There the helper was called `R`. In PowerShell `r` is another name of `Invoke-History`, and such a name goes before a function, so checks 2, 4 to 8 and 10 ended in an error there.

SOURCE: checks 2 to 8, 10 and 11 were typed in PowerShell 7.4.6 on Linux, with `/` for `\`, `utf8BOM` for `UTF8`, and an evaluator built there. Each gave what stands below; check 10 gave `finished`. Checks 1 and 9 need Windows. Copy from the page as it is shown, not from its raw text, where a bar in a table is written `\|`.

## Install

In Windows PowerShell 5.1, in a clean clone. Don't write a patch with `>`: PowerShell 5.1 changes its bytes.

```powershell
git status --short                       # nothing
git fetch origin claude/cloud-2026-12-24-two-last-readings
git archive --format=zip -o C:\LoomBuild\sheet.zip FETCH_HEAD cloud-deliveries/2026-12-24-two-last-readings/b/patches
Expand-Archive C:\LoomBuild\sheet.zip C:\LoomBuild\sheet
$p = "C:\LoomBuild\sheet\cloud-deliveries\2026-12-24-two-last-readings\b\patches"
Get-Content $p\SHA256SUMS | ForEach-Object { $h, $n = $_ -split '  '; "$n $((Get-FileHash "$p\$n").Hash -eq $h)" }      # True, True
git apply --check "$p\1-run-sheet.patch" "$p\2-pages.patch"      # nothing
git apply --index "$p\1-run-sheet.patch" "$p\2-pages.patch"
git status --short                       # 3 lines with A, 4 with M, all in docs/start
```

Back: `git apply --index -R "$p\1-run-sheet.patch" "$p\2-pages.patch"`. Both belong into one commit.

## Eleven checks, at most ten minutes in all

First name your evaluator and a new folder. `Sheet` saves typing:

```powershell
$ev = "C:\LoomBuild\evaluator\evaluator.exe"; $o = "C:\LoomBuild\sheet-checks"; New-Item -ItemType Directory $o | Out-Null
function Sheet { py -3 docs\start\run_sheet.py @args; "exit $LASTEXITCODE" }
```

| | Type | Expected |
|---|---|---|
| 1 | `py -3 docs\start\test_run_sheet.py` | last line `243 as expected, 0 not` |
| 2 | `Sheet run docs\start\first.json $o\a $ev` | `finished:` with `"result": 7}`, `program ...`, `sheet ...`, `exit 0` |
| 3 | `(Get-FileHash $ev).Hash.ToLower(); (Get-FileHash $o\a\run.json).Hash.ToLower()` | the two numbers of check 2 |
| 4 | `Sheet check $o\a $ev` | `The files are ...`, `Run again with the same program.`, `It gives the same bytes.`, the lines of check 2, `exit 0` |
| 5 | `Copy-Item $ev "$o\my ev é.exe"; Sheet run docs\start\first.json "$o\ä b" "$o\my ev é.exe"` | as check 2 |
| 6 | `Sheet run docs\start\first.json $o\a $ev` | `No: run folder already exists`, `exit 1` |
| 7 | `Get-Content docs\start\first.json \| Set-Content -Encoding UTF8 $o\mark.json; Sheet run $o\mark.json $o\b $ev` | `refused: program: start document: unexpected byte at byte 0 ...`, `exit 2` |
| 8 | `1..30 \| ForEach-Object { (Sheet run docs\start\first.json "$o\r$_" $ev)[-1] } \| Group-Object \| ForEach-Object { "$($_.Count) x $($_.Name)" }` | one line: `30 x exit 0`. This is the check for scanners |
| 9 | `(Get-Acl $o\a).AreAccessRulesProtected; (Get-Acl $o\a\record.jsonl).AreAccessRulesProtected` | `False`, `False`: the rights are those of the folder above |
| 10 | `$l = "$o\" + "x" * 230; Sheet run docs\start\first.json $l $ev; Sheet check $l` | twice the same exit: `No:` and 1, or, if long paths are switched on, `finished` and 0. Never a `Traceback` |
| 11 | `Sheet run docs\start\first.json $o\none\a $ev` | at once `No: there is no folder ...`, `exit 1` |

If check 8 shows another line, look at the words of that run and don't install.

The number 243 of check 1 is INFERENCE: 234 of the first review in Wine, and nine new ones that don't ask for the system. If another number comes with `0 not`, that is no fault.
