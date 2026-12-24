# Changes to INSTALL.md of edition 4

PROPOSED. Read this beside `cloud-deliveries/2026-12-23-edition-four/INSTALL.md`. Where they differ, this page is the later one. The blocks marked **both** were run from this page in a fresh clone on Linux, on a main that had got two small commits (one file under `contrib`, one line of Lean). **Windows is NOT RUN.**

## 1. Take the reviewed bytes by their name

INSTALL fetches the tip of a branch, and `SHA256SUMS` comes from the same tip, so it can't show that somebody pushed there later. Take the commits by name (**both**), in place of the three lines `git fetch`, `git archive`, `tar`:

```sh
set -o pipefail
export PY="${PY:-python3}"                      # on Windows: export PY="py -3"
git status --porcelain                          # nothing
export BASE="$(git rev-parse HEAD)" && echo "$BASE"      # note it down
export A=1e2c98c79045adeb25e7b564cfc3cd6792016810 B="${B:?the commit of the review}"
export P="${P:-$(cd .. && pwd)/loom-four}" && mkdir -p "$P/r"
git fetch origin claude/cloud-2026-12-23-edition-four claude/cloud-2026-12-23-edition-four-review
git archive --format=tar -o "$P/d.tar" $A cloud-deliveries/2026-12-23-edition-four && tar -xf "$P/d.tar" -C "$P" --strip-components=2
git archive --format=tar -o "$P/r.tar" $B cloud-deliveries/2026-12-23-edition-four-review && tar -xf "$P/r.tar" -C "$P/r" --strip-components=2
(cd "$P/patches" && sha256sum -c SHA256SUMS) && (cd "$P/r/patches" && sha256sum -c SHA256SUMS)    # nine times OK, then three times OK
cp "$P/r/patches/10-broken-off.patch" "$P/patches/"
```

`B` is the last commit of the branch of this review; whoever relays it writes it into the card.

## 2. Main may have moved

**The old table of trees fails after any commit on main, also one that touches nothing of edition 4.** It names the tree of the whole repository. I saw all nine differ after a commit under `contrib`. Compare the two folders that the patches change instead. The guard stays as it was and must print nothing (**both**):

```sh
git diff --stat 4f07c55f64c65d85cfdf6802b48e21183f93eb77 HEAD -- compiler reference/ocaml .gitattributes     # nothing
```

| What gets a commit on main before | What it does here |
|---|---|
| `reference/lean`, `contrib`, `docs`, `examples` | nothing. The table below still holds. A tool under `contrib` with digests in its code is one more file for `compiler/check_pins.py`: run that before step 1, as INSTALL says |
| the comparer for long runs, `compiler/m2/development/stream_compare*.py` | **patches 4, 5 and 9 change the same files.** The guard prints them: stop. Put that commit after edition 4, or have the patches made again |
| `reference/ocaml/src` or `run.py` (such as the three patches for long runs) | patches 1 and 9 move pins there: stop, for the same reason. These three apply on top of edition 4 without a conflict, but then the pins and both images are due again |

## 3. The steps

The function `step` ends with the two folders in place of the tree (**both**):

```sh
step() {  # step PATCH "commit message" test ...    each test is one command
  local p="$1" m="$2" t; shift 2
  git apply --index "$P/patches/$p.patch" || { echo "STOP: $p doesn't apply"; return 1; }
  git diff --cached --check || { echo "STOP: white space in $p"; return 1; }
  for t in "$@"; do (eval "$t") > "$P/last.txt" 2>&1 || { tail -5 "$P/last.txt"; echo "STOP before the commit of $p: $t"; return 1; }; done
  git commit -q -m "$m" && test -z "$(git status --porcelain)" && echo "committed $p $(git rev-parse --short=7 HEAD:compiler) $(git rev-parse --short=7 HEAD:reference/ocaml)"
}
```

Then the lines of INSTALL from `export D=...` to `step 9-decisions-and-set ...`, unchanged, and one more:

```sh
step 10-broken-off "Hold what a broken-off run wrote against the record" '$PY -B $E4/tests/run.py --check' '$PY -B $E4/tests/run_test.py'
git rev-list --count "$BASE"..HEAD              # 10
```

| Patch | `compiler` | `reference/ocaml` |
|---|---|---|
| 1 | `1194c70` | `79c77cb` |
| 2 | `33202f0` | `79c77cb` |
| 3 | `fb72c8f` | `79c77cb` |
| 4 | `08852b8` | `79c77cb` |
| 5 | `3308e47` | `79c77cb` |
| 6 | `fe173f8` | `79c77cb` |
| 7 | `8737e4d` | `b4c42d1` |
| 8 | `6215e5c` | `b4c42d1` |
| 9 | `67ee0ca` | `c509a82` |
| 10 | `d4dd62d` | `c509a82` |

The commit with the two images is now number 11, and **eleven commits are pushed together.** `new_images.py` and `fill_freeze.py` work unchanged on the tree with patch 10 (tried with stand-ins for images and record).

If the owner wants the two others: `should-11-limit-test.patch` gives `compiler` `22fb256`, then `should-12-words.patch` gives `f493256`. Each goes in by `step` in the same way, after 10 and before the images. With 11, one more test on the PC (NOT RUN there): `py -3 -B $D/a4_limit.py "$W/regular2" "$N/limit" --ocamlopt "$LOOM_OCAML_TOOLCHAIN/ocaml/bin/ocamlopt.exe"` ends with `"failed": []` and `"unseen": []`.

## 4. Where INSTALL has no command or no expected answer

| Place | What is missing |
|---|---|
| Before step 1, "Also build one image of each older profile and mode from main and keep the objects" | the command, the names of the folders, and how the objects are compared in step 11. Once patch 1 is in, main's images can be made only from another clone. A second clone at `$BASE` that stays until the end removes the trap |
| Step 11, the first four tests | the expected answer. It has to be exit 0 for each; anything else stops the push. "Without it if it complains" leaves open what a complaint is |
| Step 11, the last seven rows | commands. They are left "by hand". Whoever runs them writes the command and its last line into the note, or the point counts as open |
| Step 11, the page fault under wine, 1 of 18 | what to do if it comes on Windows. PROPOSED: one page fault in the 60 runs stops the push |
| Step 10, the source gate | a number to compare with. "Grow by 561 at the last count" is older than patch 9. The number is written down and the owner says yes or no to it |
| "Hold the build slot and the run slot", "under the memory cap" | the two commands of the PC, once |
| `step` commits by itself | but commits are made by the team's own commit tool with a manifest. Decide which one beforehand |

## 5. FREEZE.md

- Row 1 and "All ten commits": now eleven.
- Row 4 is met by this review for the bytes of patches 8 and 9 and for patch 10 with an eye on it: **patch 10 is mine, so somebody else has to read it** (two sentences of the page, eight lines of the runner and its tests).
- Row 5: `reference/ocaml/src` and `compiler/m2/editions/E4` hold no pin of the images. So the command must print nothing at all; the words "but for the pins of step 10" are wrong. REVIEWED is the commit of patch 10, or of 12 if it goes in.
- The table "What is frozen" leaves out `checks.json`. Step 3 reads it, but step 2 doesn't notice a change. Add it to the paths of step 2, or say that it goes on changing.
- "The pages in `docs/spec/evaluator` that the page names as the source of a rule": E4-h says that these hold for a4-pair in nothing. Better "as the origin".
