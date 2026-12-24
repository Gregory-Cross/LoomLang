# Windows

**Nothing here ran on Windows.** SOURCE: the Windows builds of Python 3.14.6 and 3.12.13 ran `test_run_sheet.py` in Wine 9.0 on Linux, WINECOUNT. Wine is another program with the same calls: it shows that the Windows branches work, not that Windows agrees. In Wine I also saw checks 6 and 9 below come out right (9 with two small programs of Wine in place of the evaluator), and a `.bat` file refused.

NOT RUN: a real `evaluator.exe`, PowerShell 5.1, a crash box, a path over 260 characters, a virus scanner that holds a file, Ctrl-C in a Windows console.

## Read line by line

| Point | What the tool does |
|---|---|
| Finding the program | The full path is made once, measured, and handed to Windows as the file to start. So Windows neither searches nor adds `.exe`: with `evaluator` and `evaluator.exe` side by side, the one named is the one that runs |
| Scripts | `.bat`, `.cmd` and `#!` files are refused. The sheet would name the wrapper |
| Open files that can't be replaced | While the program runs, its input and output are temporary files outside the folder. A child that lives on holds those, never a file of the folder. No file is renamed or linked |
| Children | At the time or size limit `taskkill /F /T` ends the program and its children. A child whose parent has already ended isn't found and runs on, and so does the program if somebody ends the tool in the Task Manager. Neither can change the folder. A job object, as in edition 3's `run.py`, would end them too, for about 20 more lines |
| Line ends | Everything is read and written as bytes. A program that writes CR LF is `unfinished` |
| Codes of a program that died | Windows gives large positive numbers, such as 3221225477 for a memory fault, and 1 from the Task Manager. All of them are `unfinished` |
| A missing DLL | Windows may show a box and wait. After 60 seconds the run is `unfinished` |
| Long paths | Above about 260 characters opening or starting fails, so there is no sheet, never a wrong one |
| Console | Letters that the console can't show are printed as `\u27e8`. The files keep them |
| Python 3.14 | Nothing the tool uses has changed. 3.10 to 3.14 pass on Linux with all warnings as errors |

## Ten checks for a person at a PC

In Windows PowerShell 5.1, in the clone, after [INSTALL.md](INSTALL.md) steps 1 to 4. First name your evaluator, for example: `$ev = "C:\LoomBuild\evaluator\evaluator.exe"`

| | Command | Expected |
|---|---|---|
| 1 | `py -3 docs\start\test_run_sheet.py` | last line `162 as expected, 0 not` |
| 2 | `py -3 docs\start\run_sheet.py run docs\start\first.json C:\LoomBuild\s2 $ev` | begins `finished:` and ends its first line with `"result": 7}` |
| 3 | `(Get-FileHash $ev).Hash.ToLower()` | the number after `program` in check 2 |
| 4 | `py -3 docs\start\run_sheet.py check C:\LoomBuild\s2 $ev; $LASTEXITCODE` | `The files are ...`, `Run again with the same program.`, `It gives the same bytes.`, the three lines of check 2, then `0` |
| 5 | `(Get-FileHash C:\LoomBuild\s2\start.json).Hash -eq (Get-FileHash docs\start\first.json).Hash` | `True` |
| 6 | `py -3 docs\start\run_sheet.py run docs\start\first.json C:\LoomBuild\s2 $ev; $LASTEXITCODE` | `No:` with `WinError 183`, then `1` |
| 7 | `py -3 docs\start\run_sheet.py run docs\start\read_record.py C:\LoomBuild\s7 $ev; $LASTEXITCODE` | `refused: program: start document: ...`, then `2` |
| 8 | `py -3 docs\start\run_sheet.py run docs\start\no-solution.json C:\LoomBuild\s8 $ev` | `finished:`, with `contradiction.0(` in it |
| 9 | `Copy-Item $ev C:\LoomBuild\ev9; Copy-Item $env:SystemRoot\System32\hostname.exe C:\LoomBuild\ev9.exe; py -3 docs\start\run_sheet.py run docs\start\first.json C:\LoomBuild\s9 C:\LoomBuild\ev9` | `finished:` with result 7: the file without `.exe` ran, not its neighbour |
| 10 | `Add-Content C:\LoomBuild\s8\record.jsonl x; py -3 docs\start\run_sheet.py check C:\LoomBuild\s8; $LASTEXITCODE` | `No: record.jsonl isn't the file that the sheet names`, then `1` |
