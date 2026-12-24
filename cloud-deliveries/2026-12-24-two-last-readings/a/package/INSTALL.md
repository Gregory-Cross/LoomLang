# Install the proofs about programs 06, 08, 09 and 10

These patches take the place of the commits 09 to 12 of `cloud-2026-12-23-three-installs` and of the whole package of `cloud-2026-12-24-prime-proof`. The 981 KB of the first proof about program 10 never enter the history then.

| From | Patches | What | Who says yes |
|---|---|---|---|
| three installs | 01 to 08 (without their 04) | as their page says, steps 1 to 8, and 07, 08 of step 9 | as there |
| here | 09 | the tool for any program | |
| | 10, 11, 12 | programs 06, 08, 10 | |
| | 13 | program 09's and 10's examples, the folder's README and check | |
| | 14 | README and list of theorems of `reference/lean/E3` | |
| | 15 | one sentence in `examples/README.md` | owner |
| | 16 | page of program 08: what is proved | owner |
| | 17 | page of program 08: whose criterion it is | owner |
| | 18 | page of program 06: what is proved | owner |
| | 19 | front page: `19-front-page.patch` (programs 08, 09, 10) **or** `19-prime-only.patch` | owner |

15 to 19 go in singly and in any order, after 14. 09 to 19 need only 07 and 08 of the three installs, not 01 to 06.

In step 9 of the other page, in place of its first two blocks:

```powershell
foreach ($k in '07', '08') { Put $k; Commit $k }
git archive --format=zip -o "$W\a.zip" origin/claude/cloud-2026-12-24-two-last-readings cloud-deliveries/2026-12-24-two-last-readings/a/package
Expand-Archive "$W\a.zip" "$W\a"
$P = "$W\a\cloud-deliveries\2026-12-24-two-last-readings\a\package"
Get-Content "$P\SHA256SUMS" | ForEach-Object { $h, $n = $_ -split '  ', 2; if ((Get-FileHash "$P\$n").Hash -ne $h) { "BAD $n" } }      # nothing
foreach ($k in '09', '10', '11', '12', '13', '14') { Put $k; Commit $k }
git rev-parse HEAD:reference/lean                           # b895186a673246e37b7dc69d89dcc13da9ad00f4
foreach ($k in '15', '16', '17', '18') { Put $k; Commit $k }      # only the numbers that the owner wants
git apply --index "$P\19-front-page.patch"; Commit '19'     # only if the owner wants it. Not with Put, which would take both files of 19
```

What the other page expects changes in three places. Step 9, `E3-shelf`: four lines "is that of the theorems", `kernel again: 40 files passed`, `21 of 21 faults noticed`. Step 10: the number of commits is 13 and one for each of 15 to 19; and with all five the names of `examples` and `reference/lean` are `54d5ec96b234ef7181909adc6e637e4126c56484` and `b895186a673246e37b7dc69d89dcc13da9ad00f4`; `contrib` stays as printed there. `docs` is `10172ffbf2249e7a7b4134ebbb1bf78db78a374e` on `main` at `c6ef29ca`, and another one if `main` has the run sheet by then.

That page was written for `main` at `875e89ad`. SOURCE: on `c6ef29ca` its patches 01 to 08 (without 04) and all of these apply, one after another.

Back: `git revert` the commits, the last one first.

SOURCE: the block above ran from this page in PowerShell 7.4.6 on Linux, with `/` for `\`, all five sentences included, to the names given here. NOT RUN: Windows.
