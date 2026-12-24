# What only the PC can show

INFERENCE, all of it: nobody has seen these on Windows. In every other case: stop, keep the text of the window.

| Where | If it fails you see | Then |
|---|---|---|
| The window | a line breaks off with `Unexpected token`, or `>>` stays | copied wrongly. Press Ctrl+C and copy the block again, from the raw text of the page |
| The window, all steps | `The term 'py.exe' is not recognized` | `$PYTHON = , 'C:\Python314\python.exe'` (the path on your PC), then the block again |
| A, `Sums` | `Get-FileHash ... running scripts is disabled on this system` | the execution policy. Ask who looks after the PC. If it is yours to decide: `Set-ExecutionPolicy -Scope Process RemoteSigned`, which ends with the window |
| A, clone or unpacking | `Filename too long`, or a file not found that has a long name | `$ROOT` is too long: take a shorter one. The longest path below it has 120 characters |
| C to 1, a commit | `STOP: 1-evaluator IS committed, but the tree isn't clean`; `git status` shows seven files | line ends. `git --version` below 2.31 doesn't know the setting of the window: `git config core.autocrlf false`, then `git reset -q --hard`; `git status` must be empty |
| Steps 2, 3, 5 | `UnicodeEncodeError` | the block "The window" wasn't pasted into this window. Paste it; "Back", first row; the step again |
| Any git line | `index.lock': File exists` | the PC went off while Git wrote. If no Git runs: `Remove-Item "$REPO/.git/index.lock"`, `git status --short`, and go on as after a lost window |
| D and 2, builds | a second build ends with 1 | the PC builds another image each time, or the toolchain isn't the pinned one. Once more from the start of D or 2 with the old folders renamed. Again 1: stop |
| D and 2, a fresh `.exe` | `Access is denied`, `PermissionError` | the virus scanner holds the new file. Wait, rename the folder, the line again |
| D, `contrib/second-set`, `examples` | anything else than printed | their first run on Windows. The evaluator isn't at fault if the lines above passed. Stop all the same |
| 3, source gate | an empty `gate.json`, or `cmd` complains | the line of section D in its place, with `$W/probe2`, `$W/main-probe` and `$W/gate.json` |
| 3, its number | another one than 2,863 | if in scope is 0, no fault by itself. The owner decides on the number |
| 4, compiled tests | a test ends at once, and GCC says nothing | `cc1.exe` doesn't find its DLLs. `$env:PATH += ";$TOOLS\msys64\mingw64\bin"`, rename the folder and its `.txt`, the line again |
| 4, `a1_hand`, `a1_jumps` | a right text is refused | the pinned GCC writes it in another way. Stop and send the text |
| 4, `test_a1_import`, `gate_trial`, `long_rows` | not 0, or another count of bytes | they can't run on Linux at all, so nobody has seen them after these patches. Stop |
| 4, rows with a plan | a page fault, or a stop below `D` | **stops the push**, whatever else passed |
| E and 5, Lean | `lake` isn't found, or no toolchain | `elan toolchain install leanprover/lean4:v4.34.0`, a new window |
| E and 5, Lean | it ends without a word, or `out of memory` | less than 2.5 GB free. Close programs, no native build beside it, again |
| 6, the run sheet | another count, but `0 not` | no fault |
| 6 | `not` isn't 0 | `git reset -q --hard`. The run sheet can wait: the page's section 7 then counts 13, and `Whole HEAD` is the digest of block 10 in DAY |
| 7, `git log -p` | nothing for some minutes | 72,000 lines go through PowerShell. Wait |
| DAY 9 | `rejected` | main has moved. Never force. Stop |
