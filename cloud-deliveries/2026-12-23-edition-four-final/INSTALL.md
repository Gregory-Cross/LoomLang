# Installing edition 4

PROPOSED. Nothing here is installed. This page takes the place of all earlier ones, INSTALL-CHANGES.md included.

**Fourteen patches, fourteen commits, then one commit that only the PC can make.** They fit main at `4f07c55f64c65d85cfdf6802b48e21183f93eb77`. The patches and tools are those of commit `56d20416ec20bd7fec9676da743cc8fd67dc0533` on branch `claude/cloud-2026-12-23-edition-four-final`.

- Run every command in the root of the repository, in Git Bash. `P`, `W`, `N` and `M` are new folders outside it. Write them absolute, as `/c/...`, without spaces and without backslashes.
- Behind `#` stands what must be seen. **If anything else is seen, stop** and go to "Back".
- Blocks marked **both** were run from this page in a fresh clone on Linux, also on a main that had got two small commits. Blocks marked **Windows** are NOT RUN by anybody.
- Hold the build slot and the run slot for every build and test, and start tests under the memory cap, as AGENTS.md says.
- `step` commits by itself. If the team's commit tool must do it, take the line `git commit` out of `step` and call the tool there. Decide that before you start.
- **Push all fifteen commits together.** Between the first and the last the tree isn't consistent: after 1 the evaluator knows a profile that the compiler doesn't, and until 15 `run.py build` refuses the new images.

## 0. Fetch and check (both)

```sh
set -o pipefail
export PY="${PY:-python3}"                      # on Windows: export PY="py -3"
$PY --version                                   # 3.10 or later
git status --porcelain                          # nothing
export BASE="$(git rev-parse HEAD)" && echo "$BASE"      # note it down: "Back" needs it
export A=56d20416ec20bd7fec9676da743cc8fd67dc0533 DIR=cloud-deliveries/2026-12-23-edition-four-final
export P="${P:-$(cd .. && pwd)/loom-four}" && mkdir -p "$P"
git fetch origin claude/cloud-2026-12-23-edition-four-final
git archive --format=tar -o "$P/d.tar" $A $DIR && tar -xf "$P/d.tar" -C "$P" --strip-components=2
(cd "$P/patches" && sha256sum -c SHA256SUMS)    # fourteen times OK
git diff --stat 4f07c55f64c65d85cfdf6802b48e21183f93eb77 HEAD -- compiler reference/ocaml .gitattributes     # nothing
```

In a new shell set `set -o pipefail`, `PY`, `BASE`, `A`, `DIR`, `P`, `W`, `N` and `M` again, with the same values. Don't make a patch with `>` in PowerShell: it changes the bytes.

**If the last command prints something, main has moved under the patches.** Commits under `reference/lean`, `contrib`, `docs` or `examples` never do that. The new comparer for long runs does. Then:

```fit
bash "$P/tools/refit.sh" . 4f07c55f64c65d85cfdf6802b48e21183f93eb77 "$P/patches" HEAD "$P/fitted"      # last line: 14 patches: nothing changed but line numbers and context
```

It stops at each conflict and says how to go on; [PLACES.md](PLACES.md) names each place. It prints the new table of trees, which then takes the place of the one below, and `LOOK` lines, which a person reads. Then `export PATCHES="$P/fitted/patches"`, run the tests of the new comparer too, and go on. If it says CHANGED, the changed lines need a reader before anybody installs them.

**Windows, before step 1.** A second clone keeps the old main, since the tree can't make these things any more once patch 1 is in.

```windows
export W=/c/LoomBuild/four-w N=/c/LoomBuild/four-n M=/c/LoomBuild/four-main && mkdir "$W" "$N"
git clone -q . "$M" && git -C "$M" checkout -q "$BASE"
py -3 -B compiler/check_pins.py                                                                            # exit 0. If not, it isn't the patches: stop
py -3 -B reference/ocaml/run.py build --toolchain "$LOOM_OCAML_TOOLCHAIN" --out "$W/main-probe" --probe    # exit 0. The source gate compares with it
py -3 -B compiler/m2/development/test_a1_import.py; echo "exit $?"                                         # exit 0
```

## 1 to 14. The patches (both)

One function applies one patch, runs its quick tests and commits. A failed test stops it before the commit.

```sh
step() {  # step PATCH "commit message" test ...    each test is one command
  local p="$1" m="$2" t; shift 2
  git apply --index "${PATCHES:-$P/patches}/$p.patch" || { echo "STOP: $p doesn't apply"; return 1; }
  git diff --cached --check || { echo "STOP: white space in $p"; return 1; }
  for t in "$@"; do (eval "$t") > "$P/last.txt" 2>&1 || { tail -5 "$P/last.txt"; echo "STOP before the commit of $p: $t"; return 1; }; done
  git commit -q -m "$m" && test -z "$(git status --porcelain)" && echo "committed $p $(git rev-parse --short=7 HEAD:compiler) $(git rev-parse --short=7 HEAD:reference/ocaml)"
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
step 10-broken-off "Hold what a broken-off run wrote against the record" '$PY -B $E4/tests/run.py --check' '$PY -B $E4/tests/run_test.py'
step 11-limit-test "Test the evaluator's limit on the length of a number"
step 12-words "Say five things on the page of edition 4 more clearly"
step 13-mays "Settle five small doubts on the page of edition 4"
step 14-one-answer "Give a run that broke off one answer on the page and in the runner" '$PY -B $E4/tests/run.py --check' '$PY -B $E4/tests/run_test.py' '$PY -B $D/stream_compare_test.py'
```

Paste them one at a time: the shell doesn't stop by itself after a `STOP`. Each line must print `committed`, its patch and the two names of this table, and no line `STOP`. Patch 9 also prints a warning of `git apply` about one line with white space: that is the document that tests white space.

| After patch | `compiler` | `reference/ocaml` |
|---|---|---|
| `1-evaluator` | `1194c70` | `79c77cb` |
| `2-compiler` | `33202f0` | `79c77cb` |
| `3-tests` | `fb72c8f` | `79c77cb` |
| `4-gate` | `08852b8` | `79c77cb` |
| `5-depth` | `3308e47` | `79c77cb` |
| `6-one-exit` | `fe173f8` | `79c77cb` |
| `7-set-and-words` | `8737e4d` | `b4c42d1` |
| `8-page` | `6215e5c` | `b4c42d1` |
| `9-decisions-and-set` | `67ee0ca` | `c509a82` |
| `10-broken-off` | `d4dd62d` | `c509a82` |
| `11-limit-test` | `22fb256` | `c509a82` |
| `12-words` | `f493256` | `c509a82` |
| `13-mays` | `f72eee0` | `c509a82` |
| `14-one-answer` | `0e5ddc5` | `c509a82` |

These are the names that Git gives to the two folders. They don't depend on the rest of the repository, so a commit elsewhere on main doesn't change them.

```sh
git diff --stat "$BASE" -- compiler/m2/editions/E1 compiler/m2/editions/E2 compiler/m2/editions/E3     # nothing
grep -n PROPOSED $E4/*.md                       # nothing
git rev-list --count "$BASE"..HEAD              # 14
```

**On Linux** you can now build the evaluator and run the set. This isn't the pinned build and binds nothing.

```sh
$PY -B reference/ocaml/linux-quickstart.py "$P/ev" build                                                       # Built the evaluator in ...
$PY -B $E4/tests/run.py --set large --jobs 4 --cmd "$P/ev/evaluator {key} {observer} program-stdin {bytes}"    # 552 documents, 1104 runs: 1104 match ... Every run is a match
$PY -B $D/a4_limit.py "$P/ev" "$P/limit"                                                                       # {"cases": 23, "failed": [], "twins": 3, "unseen": []}
```

## 15. The evaluator's images (Windows)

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
bad=0; R=$(sha256sum "$W/regular2/evaluator.exe" | cut -d' ' -f1); Q=$(sha256sum "$W/probe2/evaluator.exe" | cut -d' ' -f1); T3=compiler/m2/editions/E3/tests/run.py; X="$(cygpath -m "$W")"
py -3 -B $E4/tests/run.py --set large --cmd "$X/regular2/evaluator.exe {key} {observer} program-stdin {bytes}" || bad=1             # 552 documents, Every run is a match
py -3 -B $E4/tests/run.py --set large --renamed --cmd "$X/regular2/evaluator.exe {key} {observer} program-stdin {bytes}" || bad=1   # the same
py -3 -B $E4/tests/run.py --set large --cmd "$X/probe2/evaluator.exe {key} {observer} program-stdin {bytes}" || bad=1               # the same
py -3 -B $E4/tests/run.py --set large --renamed --cmd "$X/probe2/evaluator.exe {key} {observer} program-stdin {bytes}" || bad=1     # the same
py -3 -I -B $T3 evaluator "$W/regular2/evaluator.exe" $R || bad=1                    # PASS
py -3 -I -B $T3 evaluator "$W/regular2/evaluator.exe" $R renamed || bad=1            # PASS, renamed
py -3 -I -B $T3 evaluator "$W/probe2/evaluator.exe" $Q --probe || bad=1              # PASS, probe
py -3 -I -B $T3 evaluator "$W/probe2/evaluator.exe" $Q --probe renamed || bad=1      # PASS, probe, renamed
py -3 -B $D/a4_ends.py --reference "$X/regular2/evaluator.exe" || bad=1              # "failed": []
py -3 -B $D/a4_limit.py "$W/regular2" "$N/limit" || bad=1                            # "failed": [] and "unseen": []
for s in $(py -3 -B -c "import sys; sys.path.insert(0,'reference/ocaml'); import run; print(*run.SUITES)" | tr -d '\r'); do for k in regular2 probe2; do
  py -3 -B reference/ocaml/run.py run --build "$W/$k" --out "$W/$k-$s" --suite $s || { echo "STOP $k $s"; bad=1; }; done; done     # 26 runs, no STOP
py -3 -B reference/ocaml/tools/source-gate/source_gate.py --sources "$W/probe2" --base "$W/main-probe" --ocaml-root "$LOOM_OCAML_TOOLCHAIN" > "$W/gate.json" || bad=1    # no row in scope
test $bad = 0 && echo "all good"
```

```windows
git add reference/ocaml/run.py compiler/m2/development/stream_reference.py
git commit -q -m "Name the two images of the evaluator of edition 4" && echo committed
git status --porcelain                          # nothing
git diff --stat HEAD~1                          # two files: reference/ocaml/run.py and compiler/m2/development/stream_reference.py
```

The four PASS lines are step 7 of the freeze of edition 3. If one is missing, this evaluator doesn't go in. The source gate carries more rows as an open item than before: 561 more at the last count, which is older than patch 9. **Write the new number down. The owner says yes or no to it.**

## 16. What the PC still has to run, before the push

**First these four.** Nobody has seen them end with the pinned compiler and these patches. On Linux, with gcc and mingw in its place, the first three end with exit 0 and nothing failed. The fourth can't run there. It takes no folder.

```windows
for t in a1_offer a1_rules a1_jumps; do py -3 -B $D/$t.py "$N/$t" > "$N/$t.txt" 2>&1; echo "$t exit $?"; done      # three times exit 0
py -3 -B $D/test_a1_import.py; echo "exit $?"                                                                      # OK, exit 0
```

Then these. All end with exit 0 on Linux.

```windows
for t in a4_set a4_compared a4_ends a1_deep a1_frames profile_names a1_case a1_order a1_form a1_kinds a1_log a1_analysis a1_compared e3_offer e3_shared e3_stops runtime_finds; do py -3 -B $D/$t.py "$N/$t" > "$N/$t.txt" 2>&1; echo "$t exit $?"; done      # seventeen times exit 0
tail -1 "$N/a4_set.txt"                                                    # match 1856, only reported 76, refused 252, no image 12, incomplete 12, "failed": []
py -3 -B "$P/tools/older.py" "$M" . "$N/older"                             # last line: as expected. Ten older profiles the same, a3a-pair and a3b-pair differ (patch 5)
py -3 -B $D/gate_trial.py stand-in "$(cygpath -m "$N")/trial"; echo "exit $?"       # exit 0
```

The rest needs plans or files that aren't in the public repository, so this page **can't give the whole command**. Whoever runs a row writes the command and its last line into the note. A row without them counts as open and stops the push.

| What | How it starts | Expected |
|---|---|---|
| one recursive start of edition 3 and one a4-pair start with a division, both build modes, in two steps | `a1_bundle.py START OUT MODE`, compile, measure, then again with `--frame FUNCTION=BYTES` for each function; `check_image.py PLAN PLAN_SHA256 WORK RECEIPT` | MATCH; the same frames in both builds; `stack.D` in the manifest above 64 and equal in both modes |
| that recursive image one call below, at and above its `D`, 20 times each, both observers | the launcher | exit 0 each time, a stop only above. **One page fault stops the push.** Under wine 1 of 18 earlier runs showed one that nobody could explain |
| the run above `D` | `stream_compare.py` with `--bytes` large enough | exit 2, incomplete, cause "stack guard" |
| one a4-pair division, and one stop after its commit | `stream_compare.py` | exit 0, agreement; exit 2, incomplete |
| the gate on a real plan | `gate_trial.py plan NEW_DIR PLAN COMPARISON START` | exit 0 |
| the anchors of the planted controls | `twins_anchors.py MAPPING.json build-evidence.zip` | exit 0 |

**What must be made anew:** the pins of step 15, and every compiled image and receipt that binds a runtime source or a file of the gate. Old receipts stay as evidence for the old bytes and aren't counted with the new ones.

**Then push all fifteen commits at once.**

## Back

- **A `step` that stopped before its commit:** `git apply --index -R "${PATCHES:-$P/patches}/NAME.patch"`, then `git status --porcelain` prints nothing.
- **In step 15 before the commit:** `git checkout HEAD -- reference/ocaml/run.py compiler/m2/development/stream_reference.py`.
- **Committed steps:** first take back what isn't committed. Then `git revert --no-edit "$BASE"..HEAD` takes back all of it, however many steps that is, the last one first, and `git diff --stat "$BASE"` prints nothing. Never an earlier step alone. If a revert stops, `git revert --abort` and begin this line again.
- Folders under `W`, `N`, `M` and `P` can stay. Nothing in the repository points to them.

## Not part of this

- Two optional patches on `claude/cloud-2026-12-23-final-tree`: never more than 1,000 open calls, and three more forms for the gate. They aren't tried on top of this series.
- The gate withholds every run of a4-pair until the table of stored starts `E4-A4` is there. That is intended.
- If the owner says no to patch 13 or to a sentence of 12 or 14: these change the same paragraph of the page, so the later ones must be made again. Don't leave one out by hand.
