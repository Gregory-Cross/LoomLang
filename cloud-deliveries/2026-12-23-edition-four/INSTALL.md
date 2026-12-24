# Installing edition 4

PROPOSED. Nothing here is installed. This page takes the place of the two earlier ones. It is made from the one of `cloud-2026-12-23-final-tree-review`.

Nine patches, nine commits, then one commit that only the PC can make. All go on main at `4f07c55f64c65d85cfdf6802b48e21183f93eb77` without an offset. If main has moved, `git diff --stat 4f07c55f64c65d85cfdf6802b48e21183f93eb77 HEAD -- compiler reference/ocaml .gitattributes` must print nothing. If it prints something, stop.

| Patch | What it brings | Tree after it |
|---|---|---|
| `1-evaluator` | the seven operations in the reference evaluator | `03cd479` |
| `2-compiler` | the seven in compiled programs | `6f4187d` |
| `3-tests` | the tests of the compiled side, the first test set | `ae047a0` |
| `4-gate` | the gate and the comparer | `2908fd8` |
| `5-depth` | how many calls may be open, for each program | `ee5ab6a` |
| `6-one-exit` | every limit of an edition 4 build ends with exit 3 | `a44a31c` |
| `7-set-and-words` | the set is held to its digests | `f323ed8` |
| `8-page` | page, MEMBERS, DIVISION, descriptor, WORDS | `f27a07e` |
| `9-decisions-and-set` | the owner's five decisions in evaluator, runtime, planner and tests; the final test set with its runner | `5840335` |
| commit 10, made on the PC | the digests of the two Windows images | – |

Patches 1 to 7 are the reviewed bytes, unchanged. The column on the right is the start of what `git rev-parse HEAD^{tree}` prints after each commit, on Windows too.

- Run every command in the root of the repository, in Git Bash. `P`, `W` and `N` are new folders outside the repository. Write them absolute, as `/c/...`, without spaces and without backslashes.
- Each block ends with what must be seen. **If anything else is seen, stop** and go to "Back".
- The blocks marked **both** were run from this page in a fresh clone on Linux. The blocks marked **Windows** are NOT RUN by anybody.
- Hold the build slot and the run slot for every build and test, and start the tests under the memory cap (`run_capped.py`), as always.
- Each `git commit` is made by whoever commits in the team, with the manifest. **Push all ten together.** Between the first and the last commit the tree is not consistent: after 1 the evaluator knows a profile that the compiler doesn't, and until 10 `run.py build` refuses the new images on Windows.

## 0. Fetch and check (both)

```sh
set -o pipefail
export PY="${PY:-python3}"                      # on Windows: export PY="py -3"
$PY --version                                   # 3.10 or later
git status --porcelain                          # nothing
export BASE="$(git rev-parse HEAD)" && echo "$BASE"      # note it down: "Back" needs it
git fetch origin claude/cloud-2026-12-23-edition-four
export P="${P:-$(cd .. && pwd)/loom-four}" && mkdir -p "$P"
git archive --format=tar -o "$P/d.tar" FETCH_HEAD cloud-deliveries/2026-12-23-edition-four
tar -xf "$P/d.tar" -C "$P" --strip-components=2
(cd "$P/patches" && sha256sum -c SHA256SUMS)    # nine times OK
```

In a new shell set `set -o pipefail`, `PY`, `BASE`, `P`, `W` and `N` again, with the same values. Don't make a patch with `>` in PowerShell: it changes the bytes.

**Windows, before step 1.** Afterwards the tree can't make these any more.

```windows
export W=/c/LoomBuild/four-w N=/c/LoomBuild/four-n && mkdir "$W" "$N"
py -3 -B compiler/check_pins.py                                                                            # exit 0. If not, it isn't the patches: stop
py -3 -B reference/ocaml/run.py build --toolchain "$LOOM_OCAML_TOOLCHAIN" --out "$W/main-probe" --probe    # exit 0. The source gate compares with it
```

Also build one image of each older profile and mode from main and keep the objects. The table in step 11 compares with them.

## 1 to 9. The patches (both)

One function applies one patch, runs its quick tests and commits. A failed test stops it before the commit.

```sh
step() {  # step PATCH "commit message" test ...    each test is one command
  local p="$1" m="$2" t; shift 2
  git apply --index "$P/patches/$p.patch" || { echo "STOP: $p doesn't apply"; return 1; }
  git diff --cached --check || { echo "STOP: white space in $p"; return 1; }
  for t in "$@"; do (eval "$t") > "$P/last.txt" 2>&1 || { tail -5 "$P/last.txt"; echo "STOP before the commit of $p: $t"; return 1; }; done
  git commit -q -m "$m" && test -z "$(git status --porcelain)" && echo "committed $p $(git rev-parse --short=7 HEAD^{tree})"
}
export D=compiler/m2/development I=compiler/m2/integration E4=compiler/m2/editions/E4
gate() { local t; for t in p2_e4 p2_gate p2_receive p2_receive_e3 p2_runs p2_verify; do $PY -B $I/${t}_test.py || return 1; done; }
```

```sh
step 1-evaluator "Teach the reference evaluator seven operations of profile a4-pair"
step 2-compiler "Let compiled programs of a4-pair do the seven operations" '$PY -B $D/choice_shapes.py'
step 3-tests "Keep tests of the seven operations" '(cd $E4/tests && sha256sum -c SHA256SUMS)' '$PY -B $D/plan_runs.py trees'
step 4-gate "Teach the comparer and the gate profile a4-pair" '$PY -B $D/stream_compare_test.py' gate
step 5-depth "Compute the depth of a compiled program from its frames" '$PY -B $D/stream_compare_test.py'
step 6-one-exit "End every limit of an E4 build with exit 3" '$PY -B $D/stream_compare_test.py'
step 7-set-and-words "Hold the set to its digests, and say what meets the limit"
step 8-page "Add the page of edition 4" '$PY -B $D/choice_shapes.py'
step 9-decisions-and-set "Put the five decisions into every part, and add the final test set" '$PY -B $E4/tests/run.py --check' '$PY -B $E4/tests/run_test.py' '$PY -B $D/plan_runs.py trees' '$PY -B $D/plan_runs.py kept' '$PY -B $D/stream_compare_test.py' '$PY -B $D/a4_descriptor.py' gate
```

Nine lines `committed ...` must be seen, each with the tree of the table above, and no line `STOP`. Patch 9 also prints a warning of `git apply` about one line with white space: that is the document that tests white space. Paste them one at a time: the shell doesn't stop by itself after a `STOP`.

```sh
git diff --stat "$BASE" -- compiler/m2/editions/E1 compiler/m2/editions/E2 compiler/m2/editions/E3     # nothing
git rev-list --count "$BASE"..HEAD              # 9
```

## 10. The evaluator's images (Windows)

`run.py` still names the two images of the old evaluator. **These two digests, that of `run.py` in `stream_reference.py`, and nothing else can only be made on the PC.** `LOOM_OCAML_TOOLCHAIN` is set as always.

```windows
py -3 -B reference/ocaml/run.py build --toolchain "$LOOM_OCAML_TOOLCHAIN" --out "$W/regular"          # exit 1, "built evaluator differs from the regular reference". Expected this once
py -3 -B reference/ocaml/run.py build --toolchain "$LOOM_OCAML_TOOLCHAIN" --out "$W/probe" --probe    # the same for the probe
ls "$W"/regular/evaluator.exe "$W"/regular/build.json "$W"/probe/evaluator.exe "$W"/probe/build.json  # all four. If one is missing, exit 1 had another cause: stop
py -3 -B "$P/tools/new_images.py" . "$W/regular" "$W/probe" --write                                   # last line: written
py -3 -B reference/ocaml/run.py build --toolchain "$LOOM_OCAML_TOOLCHAIN" --out "$W/regular2"         # exit 0
py -3 -B reference/ocaml/run.py build --toolchain "$LOOM_OCAML_TOOLCHAIN" --out "$W/probe2" --probe   # exit 0
py -3 -B compiler/check_pins.py                                                                       # exit 0
```

The tests of this step. Nothing is committed unless the last line says `all good`.

```windows
bad=0; R=$(sha256sum "$W/regular2/evaluator.exe" | cut -d' ' -f1); Q=$(sha256sum "$W/probe2/evaluator.exe" | cut -d' ' -f1); T3=compiler/m2/editions/E3/tests/run.py; M="$(cygpath -m "$W")"
py -3 -B $E4/tests/run.py --set large --cmd "$M/regular2/evaluator.exe {key} {observer} program-stdin {bytes}" || bad=1             # 552 documents, Every run is a match
py -3 -B $E4/tests/run.py --set large --renamed --cmd "$M/regular2/evaluator.exe {key} {observer} program-stdin {bytes}" || bad=1   # the same
py -3 -B $E4/tests/run.py --set large --cmd "$M/probe2/evaluator.exe {key} {observer} program-stdin {bytes}" || bad=1               # the same
py -3 -I -B $T3 evaluator "$W/regular2/evaluator.exe" $R || bad=1                    # PASS
py -3 -I -B $T3 evaluator "$W/regular2/evaluator.exe" $R renamed || bad=1            # PASS, renamed
py -3 -I -B $T3 evaluator "$W/probe2/evaluator.exe" $Q --probe || bad=1              # PASS, probe
py -3 -I -B $T3 evaluator "$W/probe2/evaluator.exe" $Q --probe renamed || bad=1      # PASS, probe, renamed
py -3 -B $D/a4_ends.py --reference "$M/regular2/evaluator.exe" || bad=1              # "failed": []
for s in $(py -3 -B -c "import sys; sys.path.insert(0,'reference/ocaml'); import run; print(*run.SUITES)" | tr -d '\r'); do for k in regular2 probe2; do
  py -3 -B reference/ocaml/run.py run --build "$W/$k" --out "$W/$k-$s" --suite $s || { echo "STOP $k $s"; bad=1; }; done; done     # 26 runs, no STOP
py -3 -B reference/ocaml/tools/source-gate/source_gate.py --sources "$W/probe2" --base "$W/main-probe" --ocaml-root "$LOOM_OCAML_TOOLCHAIN" > "$W/gate.json" || bad=1    # no row in scope
test $bad = 0 && echo "all good"
```

```windows
git add reference/ocaml/run.py compiler/m2/development/stream_reference.py
git commit -q -m "Name the two images of the evaluator of edition 4" && echo committed
git status --porcelain                          # nothing
```

The four PASS lines are step 7 of the freeze of edition 3. If one is missing, this evaluator doesn't go in. The rows that the source gate carries as an open item grow, by 561 at the last count, before the last changes. The new number is NOT RUN, and the owner accepts it or not.

## 11. What the PC still has to run, before the push

**First these four,** since nobody has ever seen them end with these patches. They need the pinned compiler or the launcher.

```windows
for t in a1_offer a1_rules a1_jumps test_a1_import; do py -3 -B $D/$t.py "$N/$t" > "$N/$t.txt" 2>&1; echo "$t exit $?"; done      # test_a1_import takes no folder: without it if it complains
```

Then these. They end with exit 0 on Linux, with gcc in place of the pinned compiler.

```windows
for t in a4_set a4_compared a4_ends a1_deep a1_frames profile_names a1_case a1_order a1_form a1_kinds a1_log a1_analysis a1_compared e3_offer e3_shared e3_stops runtime_finds; do py -3 -B $D/$t.py "$N/$t" > "$N/$t.txt" 2>&1; echo "$t exit $?"; done
```

`a4_set` says: match 1856, only reported 76, refused 252, no image 12, incomplete 12, `"failed": []`.

Then, by hand, since each needs a plan of the PC:

| What | Expected |
|---|---|
| the two-step build (`a1_bundle.py`, measure, again with `--frame`) of one recursive start of edition 3 and one a4-pair start with a division, both modes, and `check_image.py` | MATCH; the same frames in both builds; `stack.D` in the manifest is above 64 and equal in both modes |
| that recursive image one call below, at and above its `D`, 20 times each, both observers | exit 0 each time, a stop only above. Under wine 1 of 18 earlier runs showed a page fault that nobody could explain |
| `stream_compare.py` on the run above `D`, with `--bytes` large enough | incomplete, cause "stack guard" |
| `stream_compare.py` on one a4-pair division, and on one stop after its commit | agreement; incomplete |
| one image of each older profile and mode | the same object code as before, but for edition 3, which patch 5 changes |
| `gate_trial.py` | every case as expected |
| `twins_anchors.py MAPPING.json build-evidence.zip` | exit 0. The two files are only on the PC |

**What must be made anew:** the pins of step 10; every compiled image and every receipt that binds a runtime source or a file of the gate. Old receipts stay as evidence for the old bytes and are not counted with the new ones.

**Then push all ten commits at once.**

## Back

- **A `step` that stopped before its commit:** `git apply --index -R "$P/patches/NAME.patch"`, then `git status --porcelain` prints nothing.
- **In step 10 before the commit:** `git checkout HEAD -- reference/ocaml/run.py compiler/m2/development/stream_reference.py`.
- **Committed steps:** first take back what isn't committed. Then `git revert --no-edit "$BASE"..HEAD` takes back all of it, however many steps that is, the last one first, and `git diff --stat "$BASE"` prints nothing. Never an earlier step alone. If a revert stops, `git revert --abort` and begin this line again.
- Images and folders under `W` and `N` can stay. Nothing in the repository points to them.

## Not part of this

The author of patches 1 to 5 has two optional ones on `claude/cloud-2026-12-23-final-tree`, never more than 1,000 open calls and three more forms for the gate. They aren't tried on top of patch 9. The gate withholds every run of a4-pair until the table of stored starts `E4-A4` is there. That is as intended and no fault of the installation.
