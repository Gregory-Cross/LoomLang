# Installing the seven operations, final

PROPOSED. Nothing here is installed. This is the page of `cloud-2026-12-23-final-tree` with the corrections of its second reader, and takes its place.

Seven patches, seven commits, in this order. All go on main at `4f07c55f64c65d85cfdf6802b48e21183f93eb77` without an offset. If main has moved, `git diff --stat 4f07c55f64c65d85cfdf6802b48e21183f93eb77 HEAD -- compiler reference/ocaml` must print nothing. If it prints something, stop.

| Patch | What it brings | Files with their digests before and after |
|---|---|---|
| `1-evaluator` | the seven operations in the reference evaluator, its limit of 8,000,000 digits, the pins, the text | [digests/1-evaluator.tsv](digests/1-evaluator.tsv) (6) |
| `2-compiler` | the seven in compiled programs, reports of a4-pair, the message that names a limit | [digests/2-compiler.tsv](digests/2-compiler.tsv) (21) |
| `3-tests` | `a4_compared.py`, `a4_ends.py`, `a4_set.py`, the 508 documents in `editions/E4/tests`, `plan_runs.py` | [digests/3-tests.tsv](digests/3-tests.tsv) (17) |
| `4-gate` | the gate and the comparer | [digests/4-gate.tsv](digests/4-gate.tsv) (12) |
| `5-depth` | how many calls may be open, computed for each program | [digests/5-depth.tsv](digests/5-depth.tsv) (14) |
| `6-one-exit` | every limit of an E4 build ends with exit 3 | (8) |
| `7-set-and-words` | the set is held to its digests; the words about the 8,000,000 digits | (2) |

The first five are on the branch `claude/cloud-2026-12-23-final-tree`, the last two on `claude/cloud-2026-12-23-final-tree-review`.

- Run every command in the root of the repository, in Git Bash. `P`, `W` and `N` are new folders outside the repository. Write them absolute, as `/c/...`, without spaces and without backslashes: `sha256sum`, `tar` and `a1_frames.py` go wrong with other forms.
- On Windows `python3` can be the stub of the Microsoft Store. The blocks marked **both** use `$PY` for that reason.
- Each block ends with what must be seen. **If anything else is seen, stop** and go to "Back".
- The blocks marked **both** were run from this page in a fresh clone on Linux. The blocks marked **Windows** are NOT RUN.
- Hold the build slot and the run slot for every build and test, and start the tests under the memory cap (`run_capped.py`), as always.
- Each `git commit` below is made by whoever commits in the team, with the manifest. Push all seven together: after commit 1 alone the evaluator knows a4-pair and the compiler doesn't, so an image reports an unknown profile where the evaluator runs, and `profile_names.py` fails with six cases.

**Before you begin.** These are the owner's, and the patches already contain an answer to each: the price R+1 of `and`, `or`, `xor`; the order quotient, remainder, tuple; the 8,000,000 digits; a depth for each program in place of a fixed one (for "at most 1,000" see "Optional"). Another answer changes patches and stored digests, so ask first.

## 0. Fetch and check (both)

```sh
set -o pipefail
export PY="${PY:-python3}"                      # on Windows: export PY="py -3"
$PY --version                                   # 3.10 or later
git status --porcelain                          # nothing
export BASE="$(git rev-parse HEAD)" && echo "$BASE"      # note it down: "Back" needs it
git fetch origin claude/cloud-2026-12-23-final-tree
export P="${P:-$(cd .. && pwd)/loom-seven}" && mkdir -p "$P"
git archive --format=tar -o "$P/d.tar" FETCH_HEAD cloud-deliveries/2026-12-23-final-tree
tar -xf "$P/d.tar" -C "$P" --strip-components=2
(cd "$P/patches" && sha256sum -c SHA256SUMS)    # five times OK
git fetch origin claude/cloud-2026-12-23-final-tree-review
mkdir -p "$P/review" && git archive --format=tar -o "$P/r.tar" FETCH_HEAD cloud-deliveries/2026-12-23-final-tree-review
tar -xf "$P/r.tar" -C "$P/review" --strip-components=2
(cd "$P/review/patches" && sha256sum -c SHA256SUMS)      # two times OK
```

In a new shell set `set -o pipefail`, `PY`, `BASE`, `P`, `W` and `N` again, with the same values.

**Windows, before step 1.** Afterwards the tree can't make these any more.

```windows
export W=/c/LoomBuild/seven-w N=/c/LoomBuild/seven-n && mkdir "$W" "$N"
py -3 -B compiler/check_pins.py                                                                       # exit 0. If not, it isn't the patches: stop
py -3 -B reference/ocaml/run.py build --toolchain "$LOOM_OCAML_TOOLCHAIN" --out "$W/main-probe" --probe    # exit 0. The source gate compares with it
```

Also build one image of each older profile and mode from main and keep the objects: the table in part 8 compares with them.

Don't make a patch with `>` in PowerShell: it changes the bytes.

## 1. The evaluator

```sh
git apply --index "$P/patches/1-evaluator.patch" && echo applied
git diff --cached --check                       # nothing
sha256sum reference/ocaml/run.py                # ad719a17050ad38168ad38dab20fe5544468b3ffa3d3ae0a94e192caefbab6cc
```

**Windows, before the commit.** The digests of the two images in `run.py` are still those of the old evaluator. `LOOM_OCAML_TOOLCHAIN` is set as always. Exit 1 has other causes too, so read the message, and see that `evaluator.exe` and `build.json` are in both folders.

```windows
py -3 -B reference/ocaml/run.py build --toolchain "$LOOM_OCAML_TOOLCHAIN" --out "$W/regular"          # exit 1, "built evaluator differs from the regular reference". Expected this once
py -3 -B reference/ocaml/run.py build --toolchain "$LOOM_OCAML_TOOLCHAIN" --out "$W/probe" --probe    # the same for the probe
py -3 -B "$P/new_images.py" . "$W/regular" "$W/probe" --write                                         # last line: written
py -3 -B reference/ocaml/run.py build --toolchain "$LOOM_OCAML_TOOLCHAIN" --out "$W/regular2"         # exit 0
py -3 -B reference/ocaml/run.py build --toolchain "$LOOM_OCAML_TOOLCHAIN" --out "$W/probe2" --probe   # exit 0
for s in $(py -3 -B -c "import sys; sys.path.insert(0,'reference/ocaml'); import run; print(*run.SUITES)" | tr -d '\r'); do for k in regular2 probe2; do
  py -3 -B reference/ocaml/run.py run --build "$W/$k" --out "$W/$k-$s" --suite $s || echo "STOP $k $s"; done; done    # 26 runs, no STOP
R=$(sha256sum "$W/regular2/evaluator.exe" | cut -d' ' -f1); Q=$(sha256sum "$W/probe2/evaluator.exe" | cut -d' ' -f1); T=compiler/m2/editions/E3/tests/run.py
py -3 -I -B $T evaluator "$W/regular2/evaluator.exe" $R              # PASS
py -3 -I -B $T evaluator "$W/regular2/evaluator.exe" $R renamed      # PASS, renamed
py -3 -I -B $T evaluator "$W/probe2/evaluator.exe" $Q --probe        # PASS, probe
py -3 -I -B $T evaluator "$W/probe2/evaluator.exe" $Q --probe renamed   # PASS, probe, renamed
py -3 -B compiler/check_pins.py                                      # exit 0
git add reference/ocaml/run.py compiler/m2/development/stream_reference.py
```

Commands in this page that end in exit 1 on purpose are only the first two builds. The four PASS lines are step 7 of the freeze of edition 3. If one is missing, this evaluator doesn't go in.

```windows
py -3 -B reference/ocaml/tools/source-gate/source_gate.py --sources "$W/probe2" --base "$W/main-probe" --ocaml-root "$LOOM_OCAML_TOOLCHAIN" > "$W/gate.json"; echo $?     # 0
```

The source gate, against the probe build of main: exit 0 and no row in scope. The rows that it carries as an open item grow. Without the last changes the growth was 561; the new number is NOT RUN, and the owner accepts it or not.

```sh
git commit -q -m "Teach the reference evaluator seven operations of profile a4-pair" && echo committed
git status --porcelain                          # nothing. A line for run.py: the git add above was forgotten
```

## 2. The compiler

```sh
git apply --index "$P/patches/2-compiler.patch" && echo applied
git diff --cached --check                       # nothing
$PY -B compiler/m2/development/choice_shapes.py | tail -1        # ends with: pass
```

Only if all of that was seen:

```sh
git commit -q -m "Let compiled programs of a4-pair do the seven operations" && echo committed
```

## 3. The tests

```sh
git apply --index "$P/patches/3-tests.patch" && echo applied
git diff --cached --check                       # nothing
(cd compiler/m2/editions/E4/tests && sha256sum -c SHA256SUMS)        # six times OK
$PY -B compiler/m2/development/plan_runs.py trees | tail -1      # plan runs: pass
```

Only if all of that was seen:

```sh
git commit -q -m "Keep tests of the seven operations" && echo committed
```

## 4. The gate and the comparer

```sh
git apply --index "$P/patches/4-gate.patch" && echo applied
git diff --cached --check                       # nothing
$PY -B compiler/m2/development/stream_compare_test.py 2>&1 | tail -3        # Ran 6 tests, OK
for t in p2_e4 p2_gate p2_receive p2_receive_e3 p2_runs p2_verify; do $PY -B compiler/m2/integration/${t}_test.py 2>&1 | tail -1 || echo "STOP $t"; done    # six times OK, no STOP; p2_runs says (skipped=2)
```

Only if all of that was seen:

```sh
git commit -q -m "Teach the comparer and the gate profile a4-pair" && echo committed
```

## 5. The depth

```sh
git apply --index "$P/patches/5-depth.patch" && echo applied
git diff --cached --check                       # nothing
$PY -B compiler/m2/development/stream_compare_test.py 2>&1 | tail -3        # Ran 8 tests, OK
```

Only if all of that was seen:

```sh
git commit -q -m "Compute the depth of a compiled program from its frames" && echo committed
git diff --stat HEAD~5 -- compiler/m2/editions/E1 compiler/m2/editions/E2 compiler/m2/editions/E3     # nothing
```

On main at 4f07c55f `git rev-parse HEAD^{tree}` is now `ee5ab6a6b68d5a98c242ae7fef3b44cfde0b8db9`, if step 1 left the old image digests in place (as on Linux). On Windows compare with the last column of the digests instead: only `run.py` and `stream_reference.py` differ.

## 6. One exit for every limit

```sh
git apply --index "$P/review/patches/6-one-exit.patch" && echo applied
git diff --cached --check                       # nothing
$PY -B compiler/m2/development/stream_compare_test.py 2>&1 | tail -3        # Ran 8 tests, OK
```

Only if all of that was seen:

```sh
git commit -q -m "End every limit of an E4 build with exit 3" && echo committed
```

## 7. The set and the words

```sh
git apply --index "$P/review/patches/7-set-and-words.patch" && echo applied
git diff --cached --check                       # nothing
git commit -q -m "Hold the set to its digests, and say what meets the limit" && echo committed
git diff --stat "$BASE" -- compiler/m2/editions/E1 compiler/m2/editions/E2 compiler/m2/editions/E3     # nothing
```

## 8. What the PC still has to run, before the push

Every line must end with exit 0 unless it says otherwise.

```windows
D=compiler/m2/development
py -3 -B compiler/check_pins.py
py -3 -B compiler/m2/editions/E4/tests/run.py --set large --cmd "$(cygpath -m "$W")/regular2/evaluator.exe {key} {observer} program-stdin {bytes}"     # Every run is a match
py -3 -B $D/a4_compared.py "$N/compared"        # "failed": 0
py -3 -B $D/a4_ends.py --reference "$(cygpath -m "$W")/regular2/evaluator.exe"     # 2 starts, 4 runs, "failed": []
py -3 -B $D/a4_ends.py "$N/ends"                # 12 starts, 51 runs, "failed": []
py -3 -B $D/a4_set.py "$N/set"                  # match 1716, only reported 76, refused 216, no image 12, incomplete 12, "failed": []
py -3 -B $D/a1_deep.py "$N/deep"                # "failed": []
py -3 -B $D/a1_frames.py "$N/frames"            # "failed": []
for t in a1_offer a1_rules a1_jumps a1_case a1_order a1_form a1_kinds a1_log a1_analysis a1_compared e3_offer e3_shared e3_stops runtime_finds profile_names; do py -3 -B $D/$t.py "$N/$t" > "$N/$t.txt" 2>&1; echo "$t exit $?"; done
```

`a1_offer.py`, `a1_rules.py` and `a1_jumps.py` need the pinned compiler, so nobody has seen them end with these patches. They are the first to look at.

Then, by hand, since each needs a plan of the PC:

| What | Expected |
|---|---|
| the two-step build (`a1_bundle.py`, measure, again with `--frame`) of one recursive start of edition 3 and one a4-pair start with a division, both modes, and `check_image.py` | MATCH; the same frames in both builds; `stack.D` in the manifest is above 64 and equal in both modes |
| that recursive image one call below, at and above its `D`, 20 times each, both observers | exit 0 each time, a stop only above. Under wine 1 of 18 earlier runs showed a page fault that nobody could explain |
| `stream_compare.py` on the run above `D`, with `--bytes` large enough | incomplete, cause "stack guard" |
| `stream_compare.py` on one a4-pair division, and on one stop after its commit | agreement; incomplete |
| one image of each older profile and mode | the same object code as before |
| `gate_trial.py` | every case as expected |
| `twins_anchors.py MAPPING.json build-evidence.zip` | exit 0. The two files are only on the PC; a search of my own found no planted line missing |

**What must be made anew:** the two image digests and the digest of `run.py` (step 1, by `new_images.py`); every compiled image and every receipt that binds a runtime source or a file of the gate. Old receipts stay as evidence for the old bytes and are not counted with the new ones.

## Back

- **A step that isn't committed yet:** `git apply --index -R "$P/patches/N-....patch"`, for 6 and 7 `"$P/review/patches/..."`. In step 1 after `new_images.py`: first `git checkout HEAD -- reference/ocaml/run.py compiler/m2/development/stream_reference.py`, then `git apply --index -R --exclude=reference/ocaml/run.py --exclude=compiler/m2/development/stream_reference.py "$P/patches/1-evaluator.patch"`. Then `git status --porcelain` prints nothing.
- **Committed steps:** first take back the step that isn't committed, if there is one. Then `git revert --no-edit "$BASE"..HEAD` takes back all that is committed, however many steps that is, the last one first, and the tree is the old one, byte for byte. Don't count with `HEAD~5`: after fewer steps that also takes back commits of main. For the last two steps only: `HEAD~2..HEAD`. Always from the end; never an earlier step alone. If a revert stops, `git revert --abort` and begin this line again. Don't repeat `git revert HEAD`: the second one takes back the first.
- Images and folders under `W` and `N` can stay. Nothing in the repository points to them, except the two digests that the revert takes back.

## Optional, each only after the owner's yes

On top of step 7; both were applied, and the first passes `a1_frames.py` and `a1_deep.py`.

```optional
git apply --index "$P/optional/7-one-thousand.patch"          # never more than 1,000 open calls. Two offsets of 4 lines, the context is unique
git apply --index "$P/optional/optional-three-forms.patch"    # the gate opens planned stops, rules and shared operands
```

The gate withholds every run of a4-pair until the table of stored starts `E4-A4` is there. That is as intended and no fault of the installation.
