# Installing the seven operations

PROPOSED. Nothing here is installed. The base is main 93fdc265. Main moved to 67de2b18 during this work, in the design and the Lean text only, and everything applies there too: the rehearsal ran on it. The owner's three open choices (REPORT.md, "Still open") come first: another price for `and`, `or`, `xor` changes patches of the evaluator, the descriptor and stored digests.

- Every command is for the root of the repository, in Git Bash. `P` is a new folder outside the repository.
- Each block ends with what must be seen. If something else is seen, stop, and take back the block with `git restore --staged --worktree .` and `git clean -n` (look first, then remove only the files of that patch).
- The blocks marked **Linux** were run in this order in a fresh copy ([results/one-tree.txt](results/one-tree.txt)), Python 3.13, git 2.43, gcc 13, OCaml 4.14. The blocks marked **Windows** are NOT RUN.
- The commit texts are proposals.

## 0. The patches, outside the repository

```sh
git rev-parse HEAD                 # 67de2b18f442b4b3a6d169d07b1292d47c31fd29, or 93fdc265...
git status --porcelain             # nothing
B=origin/claude/cloud-2026-12-23; D=cloud-deliveries/2026-12-23
mkdir -p "$P"
git archive --format=tar -o "$P/1.tar" $B-seven-in-todays-evaluator $D-seven-in-todays-evaluator/patches
git archive --format=tar -o "$P/2.tar" $B-review-of-seven $D-review-of-seven/patches
git archive --format=tar -o "$P/3.tar" $B-seven-in-compiled-programs $D-seven-in-compiled-programs/patches
git archive --format=tar -o "$P/4.tar" $B-review-of-compiled-seven $D-review-of-compiled-seven/patches
git archive --format=tar -o "$P/5.tar" $B-gate-for-seven $D-gate-for-seven/patches
for n in 1 2 3 4 5; do tar -xf "$P/$n.tar" -C "$P"; done
E="$P/$D-seven-in-todays-evaluator/patches"; F="$P/$D-review-of-seven/patches"; C="$P/$D-seven-in-compiled-programs/patches"
R="$P/$D-review-of-compiled-seven/patches"; G="$P/$D-gate-for-seven/patches"
(cd "$P/$D-gate-for-seven/patches" && sha256sum -c SHA256SUMS)     # each line: OK
```

`git archive` writes the bytes as they are. Don't make a patch with `>` in PowerShell: it changes the text.
Two files have the name `1-bitwise.patch` for the compiler. The one in `$R` is right. The one in `$C` no longer applies.

## 1. The evaluator

```sh
for p in 1-bitwise 1-pins 2-mul-and-divmod 2-pins; do git apply --index "$E/$p.patch" && echo "$p applied"; done     # four times "applied"
git apply --index "$F/3-text.patch" && echo "3-text applied"                                                       # one sentence of PROGRAM-INPUT.md
git diff --cached --check          # nothing
sha256sum reference/ocaml/run.py   # 86706a1de6698a10822ae51109f914756cb98e5f3a575c6621d0a281f07d0e60, as in stream_reference.py
git commit -m "Teach the reference evaluator seven operations of profile a4-pair"
```

**Windows, before the push.** The digests of both images in `run.py` are still those of the old evaluator.
1. `run.py build --out A`, and `run.py build --probe --out B`. Each ends and says that its image differs from `REFERENCE_IMAGES`. That is expected once.
2. Put size and digest of the two images into `REFERENCE_IMAGES` of `run.py`, and the new digest of `run.py` into `RUNNER_SHA256` of `compiler/m2/development/stream_reference.py`.
3. Build both again. Expected: the images equal their rows.
4. `run.py run --suite NAME` for all 13 suites, on both images. Expected: 936 runs each, every record equal.
5. The source gate. Expected: the open item grows by 561 rows, which the owner has accepted or not.
6. `python -B compiler/check_pins.py`. Expected: exit 0. It can't run on Linux, also not on main.
7. Commit steps 2 to 6 together with the commit above.

## 2. The compiler: one commit

```sh
git apply --index "$R/1-bitwise.patch" && echo applied
git apply --index "$C/2-mul-and-divmod.patch" && echo applied
git apply --index "$C/3-development-tests.patch" && echo applied
git apply --index "$G/4-import-order.patch" && echo applied     # without it choice_shapes.py stops at its import
git diff --cached --check          # nothing
python3 -B compiler/m2/development/choice_shapes.py             # last line: ... pass
git commit -m "Let compiled programs of a4-pair do the seven operations"
```

`profile_names.py` needs the evaluator's records of part 1 and passes only from here on.

## 3. The kept test of the compiler

```sh
git apply --index "$R/4-kept-test.patch" && echo applied
git apply --index "$G/8-kept-count.patch" && echo applied
git commit -m "Keep a test of the seven operations in compiled programs"
```

## 4. The comparer: both patches in one commit

```sh
git apply --index "$G/5-comparer-e3.patch" && echo applied
git apply --index "$G/6-comparer-a4.patch" && echo applied
python3 -B compiler/m2/development/stream_compare_test.py       # Ran 6 tests, OK
git commit -m "Let the comparer take divisions, stops after a commit and failed calls"
```

`5-comparer-e3.patch` repairs faults that main has today. It also applies to main alone, and its test passes there, so it can go first and alone. With the compiler's patches and without patch 6 its test fails, as it should.

## 5. The gate

```sh
git apply --index "$G/7-gate.patch" && echo applied
for t in p2_e4 p2_gate p2_receive p2_receive_e3 p2_runs p2_verify; do python3 -B compiler/m2/integration/${t}_test.py 2>&1 | tail -1; done
# six times OK; p2_runs says (skipped=2), since the tables of E3 aren't there
git commit -m "Teach the gate profile a4-pair, and withhold it while its table is missing"
```

## 6. The planner of runs

```sh
git apply --index "$G/9-plan-runs.patch" && echo applied
python3 -B compiler/m2/development/plan_runs.py | tail -1       # plan runs: pass
git commit -m "Plan runs of a4-pair"
```

## 7. To build and run again on Windows, before anything is counted

| What | Expected |
|---|---|
| every test of `compiler/m2/development` that builds images, `a4_compared.py` among them | as on main; `a4_compared.py`: 87 starts, 12 twins, `"failed": 0` |
| `a1_offer.py`, `a1_rules.py`, `a1_jumps.py` | as on main. They need the pinned compiler or its assembler, so no one has seen them end with these patches |
| `check_image.py`, the reader of the assembly and the stack frames, for images of a4-pair | MATCH. An event is larger there |
| one image of each older edition and mode | the same object code as before; receipts that bind digests of runtime sources get the new ones |
| `gate_trial.py` | every case as expected. It runs the launcher with the new gate |
| `stream_compare.py` on one division, one stop after a commit, one analysis | agreement; incomplete, "ended with a result, not a stop"; agreement |
| digests of the gate's files for `p2_runs.table` | those of the commit. Every receipt made before has another gate and isn't counted with it |

## 8. What still keeps a4-pair from being counted

1. **The table of stored starts `frozen/A1/addenda/E4-A4`** (name PROPOSED). Until it is there the gate withholds every run and says so.
2. With the table come: the suite's name in `later` of `a1_emit.py` and in the list of `a1_sparse.py`; the words of refused documents in `a1_compare.py` (`BUILD_REFUSALS_E3` names `a3[ab]-pair`); a sibling of `a1_e3_rows.py`.
3. **`optional-three-forms.patch`**, only after the owner's yes. Without it the gate withholds each start of E3 and E4 with a planned stop, with rules or with a shared operand, and each such row is a failed run. It goes on top of patch 7:

```optional
git apply --index "$G/optional-three-forms.patch"
```
