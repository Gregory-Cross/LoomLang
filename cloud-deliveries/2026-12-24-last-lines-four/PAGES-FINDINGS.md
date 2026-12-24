# Findings on INSTALL, DAY, FREEZE (edition-four-final, branch commit 408fa50)

SEEN = shown by a run on Linux (PowerShell 7.4, Legacy argument passing). INF = inference about Windows / PowerShell 5.1. Nobody ran 5.1. All mends are PROPOSED. Runs: ps-work/reh1.txt (plain), reh2.txt (autocrlf=true, cp1252), reh3.txt (mended page), asc.txt, t*.ps1.

| Step | What can go wrong | Seen? | How to go back | Page right? | Minimal mend |
|---|---|---|---|---|---|
| INSTALL 1, `Step '1-evaluator'` | core.autocrlf=true (Git for Windows default): patch 1 changes .gitattributes itself, so `git apply --index` writes 7 files with CRLF. The commit is made, status shows 7 ` M`, "STOP: the commit of 1-evaluator" | SEEN | page's line 1 (`apply -R`) fails, 7x "does not match index". `git checkout HEAD -- .` cures it (SEEN) | NO | M1 |
| INSTALL 1, steps 2, 3, 5 | `*>` makes Python's stdout a pipe, so ANSI (cp1252) before Python 3.15; call_shapes.py prints Arabic digits: UnicodeEncodeError, exit 1, STOP. The PC has Python 3.14 (compiler/README) | SEEN with cp1252; that Windows uses cp1252 there: INF, sure | line 1 of Back works | NO | M2 (three-installs had this line; lost here) |
| INSTALL 1, a STOP and the next line pasted | next patch goes on top, both land in one commit, names printed equal the table; only the count 8 shows it | SEEN | revert all | NO | M3 |
| INSTALL 1, a test leaves a file | says "STOP: the commit of", but the commit exists. "Back" line 1 then undoes a committed patch in the tree | SEEN | committed steps line | NO | M3 |
| INSTALL 0-4, second attempt | every folder-making tool refuses an existing folder (SEEN a4_limit, older.py, fill_freeze; SOURCE run.py `out.mkdir()`). In section 2 that gives the *expected* exit 1; in 4 `*>` overwrites the good log | SEEN/SOURCE | rename the old folder | says nothing | M4 |
| DAY 9 | main moved: Back by `git revert` leaves 2 x n commits, the push stays non-fast-forward for ever | SEEN | - | NO | M5 |
| DAY 11, INSTALL 1 last block, Back | "nothing" also comes when $BASE/$COMMIT are unset (new window) or the folder is reference\lean\E4 (section 5 interrupted): a planted change in E1 wasn't shown | SEEN | - | vacuous | M6 |
| Reopen recipe | $BASE,$A,$P,$D,... restored: SEEN. Missing: a $WORK of one's own; section 3's $U,$BAD,$E3,$H,$J,$SUITES ($null += 0 gives 0, so an earlier failure is lost); where one stood (names of steps 5 to 8 are equal); "first two blocks of section 1", the second is only calls | SEEN / read | - | partly | M7 |
| FREEZE 5 on DAY 15 | $IMAGES is set nowhere; "$WORK/images" has backslashes that shlex eats: FileNotFoundError | SEEN | - | NO | M8 |
| DAY 14 | FREEZE says the records "cover six things"; the block doesn't say which files to give; the script accepts any one | SEEN with stand-ins | delete the file | gap | M9 |
| DAY 8 | no command for the row and its commit; 5.1's Set-Content would write ANSI and Add-Content/`>` other bytes | read; INF | revert | gap | M10 |
| DAY 10 | nobody is told to write down the commit of patch 8; with L it is HEAD~2. That commit's bytes were made by the writer, not read | SEEN | - | weak | M11 |
| INSTALL 3, `# PASS` | the last line is PASS, but it begins with "OTHER WORDS: 4 refusals of 2 documents", so "anything else: stop" stops a careful person. Same with the evaluator before patches | SEEN | nothing | incomplete | M12 |
| INSTALL 4, older.py and the compiled tests | they call gcc.exe with the window's PATH; cc1.exe's DLLs (libgmp, libmpc, libmpfr, libisl) lie only in mingw64\bin. Without it cc1 can't start, mostly without words | INF, medium. a4_limit's own text says "a shell on Windows need not have them" | set PATH, again | says nothing | M13 |
| INSTALL 0, Expand-Archive | in 5.1 a script module: execution policy Restricted refuses it | INF, medium | - | probably | M14 |
| INSTALL 0, second time | New-Item and Expand-Archive write errors, old files stay, Sums still 8 OK if same branch | SEEN | new $WORK | ok | M4 |
| DAY 14, second time | fill_freeze refuses the existing file, exit 1 | SEEN | delete file and images | ok | - |

## Right, tried
- Eight `committed`, eight rows of names, last block (nothing, nothing, 8, nothing): all as the page says; 445 s on a shared machine.
- Back: failed test after apply; section 3 before commit, also after `git add`; revert of ten commits (8 + images + L): `git diff --stat $BASE` empty, names as before.
- autocrlf=true: clone, `git archive`, SHA256SUMS, revert are right; only `git apply` of patch 1 isn't.
- pin.py, block 9, 10 (2 files, 3 with L), 11, 14, 16; no gap in the filled FREEZE.md; its steps 1 to 6 with stand-in images (regular and probe, OCaml 4.14), run after the commit of block 16.
- L's row: $COMMIT is taken after it, so FREEZE names the later commit; no step looks at DECISIONS.md. No effect.
- Nineteen rows in DECISIONS; page digest a5832886...; 843/457; 1686; 128 of 128; 470; 23; 13 suites; 740; ten exits; the four $DIG, byte counts and exits (evaluator run); 8 lines (from the source of long_rows.py: one row a line).
- PROGRAM-INPUT.md blob c1f40ae exists and prints.
- 5.1 (INF, fairly sure): splat, `& @(..)[0]`, `Select -Skip 1`, `"${Name}:"`, `"$BASE..HEAD"`, Test-Path/Get-FileHash with lists, `ForEach-Object Count`, UTF-16 of `*>` read back by Get-Content, no embedded double quotes in the marked blocks, paths below 260 (longest 113 + 25). `cmd /c "... > C:\..\four/w/gate.json"`: medium. $ErrorActionPreference='Stop' in a profile would break `Step` at stderr under `*>`.

## NOT RUN
5.1; all Windows builds; the 26 suites by run.py; source gate; gate_trial; long_rows.py itself; compiled tests of section 4; section 5 (Lean); rows with a plan; check_pins to its end (INCOMPLETE on Linux); existence of branch cloud-2026-12-23-last-place-final (not among the refs here).

## Mends, old line -> new line
See the hand-back; the same text:

M1+M2, INSTALL 0. Old: `$FORM = 'series'`
New: `$FORM = 'series'; $env:PYTHONUTF8 = '1'; $env:GIT_CONFIG_COUNT = '1'; $env:GIT_CONFIG_KEY_0 = 'core.autocrlf'; $env:GIT_CONFIG_VALUE_0 = 'false'      # for this window only`

M3, INSTALL 1. Old: `function Step($Name, $Message, $Tests) {`
New: the same line, then `  if (git status --porcelain) { "STOP: the tree isn't clean, $Name was not begun"; return }`
Old: `git commit -q -m $Message; if ($LASTEXITCODE -or (git status --porcelain)) { "STOP: the commit of $Name"; return }`
New: `git commit -q -m $Message; if ($LASTEXITCODE) { "STOP before the commit of ${Name}: git commit"; return }; if (git status --porcelain) { "STOP: $Name IS committed, but the tree isn't clean"; return }`

M4, Back. Old: "- `$WORK` can stay. Nothing in the repository points to it." New: "- `$WORK` can stay. Nothing in the repository points to it. **A second try of a line that makes a folder:** first give the old folder, and its `.txt`, another name: `Rename-Item "$N/a1_hand" a1_hand.old1`. After "Back" and a new `$BASE`: a new `$WORK`."

M5, DAY 9 block, new first line: `git fetch -q origin main; git merge-base --is-ancestor FETCH_HEAD HEAD; $LASTEXITCODE      # 0. If 1, main has moved: no push`
DAY, old: "if it does, take back all commits ("Back") and begin again at row 3 with a new `$WORK` and a new `$BASE`" New: "if it does, `git rebase FETCH_HEAD` (nothing is pushed yet), set `$BASE = git rev-parse FETCH_HEAD`, and compare `Names` with the last row of the table. The same: only the rows whose files main changed run again. Another name or a conflict: `git rebase --abort`, stop, ask the coordinator". The rebase itself: NOT RUN.

M6, DAY 11. Old: `git diff --stat $BASE $COMMIT -- compiler/m2/editions/E1 compiler/m2/editions/E2 compiler/m2/editions/E3      # nothing`
New: `git rev-parse "${BASE}^{commit}" "${COMMIT}^{commit}"; git diff --stat "$BASE" "$COMMIT" -- :/compiler/m2/editions/E1 :/compiler/m2/editions/E2 :/compiler/m2/editions/E3      # two names of 40 characters, then nothing`
The same `:/` and check for the line in INSTALL 1. SEEN: shows the planted change from reference/lean/E3; with BASE unset git says fatal.

M7, reopen paragraph. Old: "and the first two blocks of section 1, without the calls of `Step`. For DAY set `$COMMIT` too." New: "and the first block of section 1. If you chose another `$WORK`, set it before all this. `git log --oneline "$BASE..HEAD"` shows which steps are in. Section 3 is always begun again at its first line, with the old folders renamed. For DAY set `$COMMIT` too."

M8, DAY, new block 15: `$IMAGES = "$WORK/images" -replace '\\', '/'; Test-Path "$IMAGES/regular/evaluator.exe", "$IMAGES/probe/evaluator.exe"      # twice True`

M9, DAY, old: "`RECORD` stands for the path of a file with an answer of the owner; there can be more than one." New: "Give the path of every record that FREEZE.md's six points rest on: the freeze, the five choices, the judging rules, the four judging points, the two prices, the calls in last place, `L`. The script doesn't notice a missing one."

M10, DAY, new block 8 after the row is put in with an editor that keeps UTF-8 without BOM and LF: `git diff --stat; git diff --check      # one file, 1 insertion` and `git add docs/design/DECISIONS.md; git commit -q -m 'Enter the decision on L in the register'; $LASTEXITCODE      # 0`

M11, DAY 10. Old: `$SEEN = Read-Host 'commit of the last reviewed patch'` New: `$SEEN = @(git -C "$WORK/seen" rev-list --reverse "$BASE..$COMMIT")[7]      # the commit of patch 8`
and after it, so that the pushed bytes are held against the reviewed patches: `git -C "$WORK/seen" checkout -q $BASE; Get-ChildItem "$P/series/*.patch" | Sort-Object Name | ForEach-Object { git -C "$WORK/seen" apply --index $_.FullName }; git -C "$WORK/seen" write-tree; git -C "$WORK/seen" rev-parse "$SEEN^{tree}"      # twice the same name` (SEEN: equal, f83d7af7...)

M12, INSTALL 3. Old: `# PASS` (first of the four) New: `# last line PASS. Before it "OTHER WORDS: 4 refusals of 2 documents" and a table are right, here and in the next three`

M13, INSTALL 0. Old: `$TOOLS = $env:LOOM_OCAML_TOOLCHAIN; Test-Path $TOOLS` New: `$TOOLS = $env:LOOM_OCAML_TOOLCHAIN; $env:PATH = "$TOOLS\msys64\mingw64\bin;$env:PATH"; Test-Path $TOOLS`

M14, INSTALL 0. Old: `Expand-Archive "$WORK/d.zip" "$WORK/d"` New: `Py -m zipfile -e "$WORK/d.zip" "$WORK/d"; $LASTEXITCODE      # 0`

The mended page (M1+M2 only) under autocrlf=true and an ASCII locale: all eight committed, all names right, 422 s (reh3.txt). The unmended page under autocrlf=true and cp1252: 7 of 8 steps STOP or fail, count 5 (reh2.txt).

older.py on Linux with /usr/bin/x86_64-w64-mingw32-gcc: its end stands in older3.txt; two earlier runs were cut by my time limit. DAY 12 has no command for its copies.
One PowerShell run (t2.ps1 or earlier) tried to send telemetry to dc.services.visualstudio.com; the proxy refused it. Later runs switch it off.
