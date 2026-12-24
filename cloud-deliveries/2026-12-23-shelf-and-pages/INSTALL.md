# Install on Windows, PowerShell 5.1

NOT RUN on Windows: written on Linux, where the Git commands of steps 3 to 5 were run. Stop at the first step whose answer is another one. Patches 1 to 3 need no decision. **Patch 4 is PROPOSED: apply it only after the owner's yes.**

**1.** Go into a clean clone of the repository, on `main`. Name the folder of the delivery, outside the clone or in a second one.

~~~powershell
$d = 'C:\PATH\cloud-deliveries\2026-12-23-shelf-and-pages'
git status --porcelain
~~~

Expected: nothing.

~~~powershell
git rev-parse HEAD
~~~

Expected: `841eb91f13d22a39ee7c0df37af62a899f774bc8` or `fb5279fe9430a8fc9dd6a509db2f124a75b52080`. On a later commit the tree names below don't hold.

**2.** Check the digests.

~~~powershell
Get-Content "$d\DIGESTS.sha256" | ForEach-Object { $h, $n = $_ -split '  '; if ((Get-FileHash "$d\$n" -Algorithm SHA256).Hash -eq $h) { "ok $n" } else { "WRONG $n" } }
~~~

Expected: eight lines that begin with `ok`.

**3.** Apply and commit patches 1 to 3.

~~~powershell
foreach ($n in '1-loop-page', '2-second-set', '3-table') { git apply --index "$d\$n.patch"; if ($LASTEXITCODE) { "STOP $n"; break }; git commit -q -F "$d\$n.msg" }
git rev-parse 'HEAD^{tree}'
~~~

Expected: no `STOP`, and one name, by the commit of step 1:

| Began at | After patch 3 | After patch 4 |
|---|---|---|
| `841eb91f…` | `9ae2a1ce9089f4d01c16a2df336573ec2b4fcbc2` | `2a81247bf6ff521d1ea3a1d85514c3746150385e` |
| `fb5279fe…` | `bae1d353263773c2147dfb328d1966cf207b675e` | `7a7f7715868458a53a6014e1275bcf6e46324f37` |

**4.** Edition 3 is untouched.

~~~powershell
git diff --stat HEAD~3 HEAD -- compiler reference
~~~

Expected: nothing.

**5.** After the owner's yes only.

~~~powershell
git apply --index "$d\4-front-pages.patch"; if ($LASTEXITCODE) { 'STOP' } else { git commit -q -F "$d\4-front-pages.msg" }
git rev-parse 'HEAD^{tree}'
~~~

Expected: the last column of the table.

**6.** Tests, with the reference evaluator as `$e`. They need Python 3.10 or later.

~~~powershell
$e = 'C:\PATH\evaluator.exe'
python -B contrib\second-set\run.py -- $e | Select-Object -Last 1
~~~

Expected: `PASS: 140 of 140 runs match, 140 in the set`.

~~~powershell
python -B examples\run.py 14-changing-table --evaluator $e
~~~

Expected:

~~~text
14-changing-table input-1.json | Result: 14 | 478 work and 43 construction | MATCH
14-changing-table input-2.json | Result: 510 | 3174 work and 339 construction | MATCH
~~~

~~~powershell
python -B examples\run.py all --evaluator $e | Select-String 'MATCH$' -CaseSensitive | Measure-Object | ForEach-Object Count
~~~

Expected: `28`. (A line with `MISMATCH` would be counted too; look for one with `Select-String MISMATCH`, expected nothing.)

~~~powershell
Push-Location contrib\second-set; python -B test_runner.py; Pop-Location
~~~

Expected: the last line is `OK`, after `Ran 15 tests`.

`docs/start/check_pages.py` and `stream-loop.py` run on Linux only. There, on the tree of patch 4, the first said `96 as printed, 0 not`.
