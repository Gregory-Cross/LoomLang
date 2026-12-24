# On the PC, at most ten minutes

NOT RUN on Windows. The planted change of step 4 and the counts were run on Linux, the rest is from reading. It needs the pinned tools, the build slot for steps 2, 3, 4 and 6 and the run slot for steps 3, 4 and 6. PowerShell, in a clean clone at the commit that shall get the patch. `$D` is the folder of this delivery.

```powershell
$W = 'C:\LoomBuild\limits-1'; $T = $env:LOOM_OCAML_TOOLCHAIN; Test-Path $W          # False
New-Item -ItemType Directory $W | Out-Null
# 1. The patch
git apply --check "$D\limits.patch"; $LASTEXITCODE                                    # 0
git apply "$D\limits.patch"; git status --porcelain                                   #  M README.md, ?? tests/ (or ?? tests/limits.py)
# 2. The build, and its digests
py -3 -B reference/ocaml/run.py build --toolchain $T --out "$W\b"; $LASTEXITCODE      # a path, 0
$A = Get-ChildItem "$W\b" -Recurse -File | Get-FileHash | ForEach-Object { "$($_.Hash) $($_.Path)" }
# 3. The test
Measure-Command { py -3 -I -B reference/ocaml/tests/limits.py "$W\b" "$W\n" | Out-Host }   # 13 limits, 78 runs, 16 at the real number / PASS. Write down the time
# 4. A planted fault: the copy reads one byte too many
Copy-Item "$W\b" "$W\f" -Recurse
py -3 -c "import sys,pathlib; p=pathlib.Path(sys.argv[1]); b=p.read_bytes(); o=b'if (((size) > (input_bound))) then'; assert b.count(o)==1; p.write_bytes(b.replace(o,b'if size > input_bound + 1 then'))" "$W\f\driver.ml"
py -3 -I -B reference/ocaml/tests/limits.py "$W\f" "$W\g"; $LASTEXITCODE              # two lines FAILED bytes of input, 4097; FAILED; 1
# 5. The build is untouched, and the repository has nothing new
$B = Get-ChildItem "$W\b" -Recurse -File | Get-FileHash | ForEach-Object { "$($_.Hash) $($_.Path)" }
Compare-Object $A $B; git status --porcelain                                          # nothing; as in step 1
# 6. Only with edition 4, and only if width-on-edition-3.patch is applied
py -3 -B compiler/m2/development/a4_limit.py "$W\b" "$W\w"; $LASTEXITCODE             # cases 24, failed [], unseen []; 0
```

If step 3 stops with `FAILED ... has 0 times`, a line of the source has changed: compare it with `CUTS` in `limits.py`.

## What I looked at in `limits.py`

- **Paths.** All come from the two arguments. The longest file name in the copy has 18 characters, so a short NEW_FOLDER is enough.
- **Ends of lines.** Sources are read, changed and written as bytes. The repository has `* -text`.
- **Starting processes.** The compiler and its environment come from `BUILD/build.json`, as in `a4_limit.py`. The evaluators run in the environment of the shell, as there and in `kept.py`. If an evaluator needs a DLL of MinGW, those two would fail as well. The longest argument has 2,200 characters.
- **Text.** Standard error is decoded as UTF-8, and `\r\n` becomes `\n`.
- **Time.** 6 s on Linux, 172 starts of an evaluator and one compilation. Unknown on Windows.

## Why the author's form can't run there

`run.py` begins with `import resource`, which Windows doesn't have. After that: `read_text` and `write_text` without an encoding, which read the source in the code page of the PC and write `\r\n`; and `ocamlc` from the PATH, where the pinned tools aren't.
