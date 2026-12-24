# Installing the evaluator's next change

PROPOSED. Nothing here is installed. Four steps, four commits, on main at `4f07c55f64c65d85cfdf6802b48e21183f93eb77`.

| Step | What it brings | Files |
|---|---|---|
| 1 ledger | a run of edition 3 keeps its last payment alone in memory; the kept test | `core.ml`, `tests/kept.py`, `tests/kept.json`, `README.md` |
| 2 text | the record's text is written in whole pieces; the source gate knows the new functions | `json.ml`, `nat.ml`, `guard_tree.ml`, `scope-rules.json` |
| 3 sites | a table for looking sites up | `program.ml`, the two tables of places |
| 4 words | two messages that named the wrong fault | `program.ml`, the two tables of places, `docs/start/MESSAGES.md`, the kept test |

Each step also changes `run.py` and `stream_reference.py`: the digests.

**Which digests only the PC can make:** size and SHA-256 of the two images (`REFERENCE_IMAGES` in `run.py`), and after them the SHA-256 of `run.py` in `stream_reference.py`. `step.py` writes all three. Every other digest is in the patches. The bound records and the bound lines of the probe image stay as they are.

- One script does a step: `step.py`. It applies the patch, builds both images, writes their digests, builds them again, runs every test, and prints `PASSED`. Only then does its `commit` work, and only for exactly that content. **A failed test can't be committed with it.**
- Run every line in the root of the repository. If a line begins with `STOP`, or you see something other than what stands here, stop and go to "Back".
- It needs Python 3.12 or later, since `check_pins.py` does.
- Hold the build slot and the run slot for each `try`, as always.
- SOURCE: on Linux the whole page was gone through in fresh clones, in both orders and with the ways back. There a `try` takes 16 to 22 seconds. **On Windows: NOT RUN.** The parts that only Windows has are the calls of `run.py build` and `run.py run`, `check_pins.py`, the source gate, and reading the memory in the kept test.

Has main moved? Then `git diff --stat 4f07c55f64c65d85cfdf6802b48e21183f93eb77 HEAD -- reference/ocaml docs/start/MESSAGES.md compiler/m2/development/stream_reference.py` must print nothing. If it prints something, stop. If the seven operations are in already, go on at "The other order".

## 0. Prepare

PowerShell:

```powershell
$env:LOOM_STEP = "C:/LoomBuild/evaluator-next"      # a new folder outside the repository; the script makes it
$P = "C:/LoomBuild/evaluator-next-patches"; mkdir $P
git status --porcelain                              # nothing
git rev-parse HEAD                                  # note it down as BASE: "Back" needs it
git fetch origin claude/cloud-2026-12-23-evaluator-next
git archive --format=tar -o "$P/d.tar" FETCH_HEAD cloud-deliveries/2026-12-23-evaluator-next
tar -xf "$P/d.tar" -C "$P" --strip-components=2
py -3 -B "$P/step.py" state                         # next can be 1 (main); last done none
py -3 -B compiler/check_pins.py; $LASTEXITCODE      # 0. If not, it isn't this change: stop
py -3 -B "$P/step.py" base                          # built main's probe image
```

Git Bash:

```sh
export LOOM_STEP=C:/LoomBuild/evaluator-next        # a new folder outside the repository; the script makes it
P=C:/LoomBuild/evaluator-next-patches; mkdir "$P"
git status --porcelain                              # nothing
git rev-parse HEAD                                  # note it down as BASE: "Back" needs it
git fetch origin claude/cloud-2026-12-23-evaluator-next
git archive --format=tar -o "$P/d.tar" FETCH_HEAD cloud-deliveries/2026-12-23-evaluator-next
tar -xf "$(cygpath -u "$P")/d.tar" -C "$(cygpath -u "$P")" --strip-components=2
py -3 -B "$P/step.py" state                         # next can be 1 (main); last done none
py -3 -B compiler/check_pins.py; echo $?            # 0. If not, it isn't this change: stop
py -3 -B "$P/step.py" base                          # built main's probe image
```

`LOOM_OCAML_TOOLCHAIN` is set as always. `base` has to come before step 1, because afterwards the tree can't make that image. In a new window set `LOOM_STEP` and `P` again.

## 1 to 4. The steps

The same lines in both shells, for N = 1, then 2, 3 and 4:

```text
py -3 -B "$P/step.py" try N
py -3 -B "$P/step.py" commit N
```

`try` must print this, and nothing with `FAILED` or `STOP`:

```text
applied N-....patch
pinned ................ ................            the first 16 letters of the two new images
built again, the same images
  ok     kept test
  ok     edition 3, PASS
  ok     edition 3, PASS, renamed
  ok     edition 3, PASS, probe
  ok     edition 3, PASS, probe, renamed
  ok     suite ..., regular                         13 lines
  ok     suite ..., probe                           13 lines
  ok     check_pins
  ok     source gate
PASSED step N in ... s. Next: python step.py commit N
```

`commit` prints `committed step N` and the commit's name. The messages are in `messages/`. If the team commits with its manifest, do that in place of `commit`, after `PASSED`, with the staged files as they are.

The four lines `edition 3` are step 7 of the freeze of edition 3. In step 4 the set also says `OTHER WORDS` for 4 refusals of 2 documents, those with too many faults; that is the change. All logs are in `LOOM_STEP`.

**The source gate** ends with exit 0 when no guard is open. It also counts rows that it carries as an open item. With OCaml 5.3 in place of 5.5.2 these were 18, 2,418, 2,888 and 2,975 after steps 1 to 4, against main. The owner accepts such rows or not. The exact numbers can differ on the PC.

## Afterwards

```text
git status --porcelain                                                                       # nothing
git diff --stat BASE HEAD -- compiler/m2/editions                                            # nothing
py -3 -B "$P/step.py" state                                                                  # next can be seven (main); last done 4 (main)
```

Then push all four together.

## The other order

**The seven operations after this change.** The first of their seven patches doesn't apply any more, since both change the same tables. Here it is moved:

```text
py -3 -B "$P/step.py" try seven
py -3 -B "$P/step.py" commit seven
```

It prints the same lines as above. Then follow the INSTALL.md of `claude/cloud-2026-12-23-final-tree-review` from its step 2 on. Its patches 2 to 7 apply unchanged. Its `new_images.py` isn't needed. Its last block (part 8) names an evaluator under `$W/regular2`: that is now `evaluator.exe` in `LOOM_STEP/main-seven-1/regular2`.

**The seven operations before this change.** Follow this page from the beginning. `state` says `next can be 1 (after-seven)`, and the script takes the patches of the folder `after-seven` by itself. Then also run the set of edition 4 with the new evaluator, as in part 8 of the other page.

Both orders end in the same tree. On Linux that is `37d089c4629926e7dcd66e86442be739d39e8725` with the images of that machine, and the same tree in both clones.

## Back

- **After `STOP` or a failure in `try`:** `py -3 -B "$P/step.py" undo N`. It prints `back at ... and clean`. It touches only the files of this step, and stops if one of them has content that neither side of the step has.
- **If `base` breaks off:** delete the folder that its message names, and run it again.
- **After commits:** `git revert --no-edit BASE..HEAD`, with the commit noted in part 0. It takes back all that came since, the last one first, and the tree is the old one, byte for byte. Look at `git log --oneline BASE..HEAD` first: it must name only commits of this page. Don't count commits instead. If a revert stops, `git revert --abort`.
- The folders under `C:/LoomBuild` can stay.
