# `step.py`, read and broken off

**Verdict: RETURN.** It can still undo somebody else's commit, and a locked file leaves a state from which it doesn't find back. [b/INSTALL.md](b/INSTALL.md) does the same with plain commands, more safely; it takes the script's place.

SOURCE, all of it: tried in clones on Linux ([tools/st.sh](tools/st.sh), [logs/step.txt](logs/step.txt)). For these trials the list of tests was one stand-in of three seconds; everything about Git and files is the delivered text. A locked file is one that can't be deleted or replaced (`chattr +i`), which is what Windows does to a file that a program holds open. **Windows itself: NOT RUN.**

| What was tried | What it does | |
|---|---|---|
| **HEAD moves while `try` runs**, by a commit past our index, in a file of the step (`reference/ocaml/README.md`) | `PASSED`. Then `commit` commits, **and somebody else's change is gone from HEAD** | **must** |
| **A file is locked during `try`** (`run.py`) | `git apply` stops half way: `core.ml` is deleted, README is new. `undo` says **"somebody else changed core.ml"** and refuses, also when the file is free again. The page has no way out | **must** |
| **Broken off inside the writing of `run.py`** | the same: `undo` blames somebody else and refuses, `state` knows nothing | should |
| **Somebody edits an image row of `run.py` after a `try`** | `undo` takes it back without a word | should |
| **Somebody types `git commit -a` in the same folder during the tests** | their commit holds our seven files as well, and `try` still says `PASSED`. No script can help that; only another folder can | should |
| HEAD moves after `PASSED` | `commit` and `undo` refuse | good |
| Somebody edits a file of the step after `PASSED` | both refuse and name it | good |
| Killed after `applied`, or after `pinned` | `undo` takes it back, `try` passes again | good |
| `try` twice, `commit` twice, `undo` of a committed step | each refuses | good |
| Two `try` at once | one runs through, the other stops at Git's own lock | good |
| A file is locked during `undo` | it stops, and works when the file is free | good |

**Why the first one happens.** The mark of a pass is written at the end and names the HEAD of that moment (line 173), not the one that the tests ran on. The check before it (line 169) compares the changed files with the step's own, so a foreign change in one of just these files isn't seen. The reader before me had mended the case after `PASSED` and not this one.

**It could be mended** by noting HEAD at the start of `try`. I didn't, because all of these faults have one cause: the script works in the folder where others work too, and has to tell their changes from its own afterwards. In a clone of its own that question doesn't come up.

**A smaller thing:** on Linux a rehearsal may be committed. The script says "never for main", but its `commit` doesn't refuse.

## The page in its place

Build, tests and commit happen in a clone. Then `git merge --ff-only` brings the one commit in. Tried with somebody's work in the way ([tools/ff.sh](tools/ff.sh), [logs/ff.txt](logs/ff.txt)):

| What was tried | What happens |
|---|---|
| `main` has moved | refuses; nothing changed |
| somebody has edited, staged or newly made one of our files | refuses; their bytes stay |
| somebody has edited or staged another file | goes through; their work stays as it was |
| a file is locked | stops half way, `main` hasn't moved. The page has the way on; tried, ends clean |
| the merge twice | `Already up to date` |
| broken off anywhere before the merge | the repository was never touched |
| `git revert` afterwards | nothing differs from before |

One helper is left, [b/pin.py](b/pin.py), 41 lines without Git: it writes the size and digest of the two images into the clone, as `step.py` did.

**It costs** one commit in place of four. Each step alone was tested by the two deliveries before this one; here the six were tested together. If the team wants them apart, the same page works with one patch at a time.
