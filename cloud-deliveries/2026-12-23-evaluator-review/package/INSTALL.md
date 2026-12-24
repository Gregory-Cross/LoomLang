# The evaluator's four steps on top of edition 4

PROPOSED. Nothing here is installed. SOURCE: the whole page was gone through on Linux ([../results/rehearsal.txt](../results/rehearsal.txt)). **On Windows: NOT RUN.** This page and the changes in `step.py` need a reader of their own.

**First** the nine patches of edition 4 and its step 10, the commit that names the two images, by the page of `claude/cloud-2026-12-23-edition-four`. Then this page. [SERIES.txt](SERIES.txt) names all patches with their digests. The four commits of `claude/cloud-2026-12-23-evaluator-next` are **not** used: these patches take their place.

Run every line in the root of the repository, in Git Bash. If a line begins with `STOP` or `FAILED`, or shows something other than what stands here, stop and go to "Back". The slots are held as always for `base` and each `try`.

## 0. Prepare

```sh
export LOOM_STEP=C:/LoomBuild/evaluator-on-four       # made by the script, outside the repository
P=C:/LoomBuild/evaluator-on-four-patches; mkdir -p "$P"   # nothing
ls -d "$LOOM_OCAML_TOOLCHAIN"                         # the folder of the pinned compiler
git status --porcelain                                # nothing
BASE=$(git rev-parse HEAD); echo $BASE                # note it: the commit that named the images of edition 4
git fetch origin claude/cloud-2026-12-23-evaluator-review   # names the branch and FETCH_HEAD
git archive --format=tar -o "$P/d.tar" FETCH_HEAD cloud-deliveries/2026-12-23-evaluator-review/package   # nothing
tar -xf "$(cygpath -u "$P")/d.tar" -C "$(cygpath -u "$P")" --strip-components=3   # nothing
(cd "$P" && tail -n +12 SERIES.txt | grep package/ | sed 's#package/##' | sha256sum -c)    # five lines, each OK
py -3 -B "$P/step.py" state                           # next can be 1 (after-edition-4); last done none
py -3 -B compiler/check_pins.py | tail -1; echo ${PIPESTATUS[0]}   # one line of JSON, then 0
py -3 -B "$P/step.py" base                            # built main's probe image
```

`main's probe image` means here that of edition 4, against which the source gate holds each step.

## 1 to 4. The steps

For N = 1, 2, 3, 4, with the number typed in:

```sh
py -3 -B "$P/step.py" try N
```

It ends with `PASSED step N in ... s`. Before that come `applied`, `pinned`, `built again, the same images`, then only lines with `ok`: the kept test, four of edition 3, three of edition 4, 26 of the suites, `check_pins`, `source gate`. With OCaml 5.5.2 on Linux the gate has 0 open guards after every step, and carries 18, 2,440, 2,917 and 3,006 rows against edition 4.

**Who commits.** The writer stops after `PASSED`, leaves the index as it is and seals the manifest over the staged files. Whoever commits in the team uses that manifest and the message in `messages/`. For a clone, or somebody working alone, there is `py -3 -B "$P/step.py" commit N`; it answers `committed step N` and a name. Try the next step only when `git status --porcelain` prints nothing.

After step 4, read the refusals in other words, once:

```sh
E="$LOOM_STEP/after-edition-4-4-1/regular2/evaluator.exe"      # the highest number at the end, if step 4 was tried more than once
py -3 -I -B compiler/m2/editions/E3/tests/run.py evaluator "$E" $(sha256sum "$E" | cut -d' ' -f1) --own-words
```

It says `OTHER WORDS: 4 refusals of 2 documents`, both about more than 100,000 faults, and ends with `PASS`.

## 5. More for the kept test (may be left out)

It changes only the kept test: two programs more, and one refusal is held to its last letter. Three faults that every stored test lets pass are then seen.

```sh
git apply --index "$P/patches/after-edition-4/5-kept-more.patch"          # nothing
py -3 -I -B reference/ocaml/tests/kept.py "$E"                              # PASS
py -3 -B compiler/check_pins.py > /dev/null; echo $?                      # 0
```

Message: `Let the kept test see many sites, choices that differ by capitals, and a wrong word`.

## Afterwards

```sh
git status --porcelain                                  # nothing
git diff --stat $BASE HEAD -- compiler/m2/editions      # nothing
py -3 -B "$P/step.py" state                             # next can be none; last done 4 (after-edition-4). After step 5: last done none
```

## Back

- **After a failed `try`, or one that passed and isn't committed:** `py -3 -B "$P/step.py" undo N`. It must say `back at ... and clean`. It refuses if no `try` of that step was made on this commit, or if another file is changed.
- **`base` broke off:** delete the folder `LOOM_STEP/base-probe`, then run it again. If it said `built evaluator differs from the probe reference`, the compiler or the pin of step 10 is another one: stop.
- **After commits:** `git log --oneline $BASE..HEAD` must name only commits of this page. Then `git revert --no-edit $BASE..HEAD`, and `git diff --stat $BASE HEAD` prints nothing.
