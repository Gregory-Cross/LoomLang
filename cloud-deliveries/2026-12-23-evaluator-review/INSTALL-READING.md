# INSTALL.md and step.py of the evaluator's next change, read by somebody who will follow it

A subagent read and rehearsed them in fresh clones on Linux; I checked the points marked ✓ myself, by reading the script or by running it. **Windows: NOT RUN.** Statements are SOURCE unless marked. "Mended" means in [package/](package), whose page and script are PROPOSED and unread.

**Verdict: RETURN**, for points 1 to 3. No call for Windows was found that wouldn't work.

| | Finding | Mended |
|---|---|---|
| 1 ✓ | **`commit` can take back somebody else's commit.** The mark of a pass names the tree of the index, not the commit below it (`step.py:163, 169`). If HEAD moves meanwhile and the index doesn't, the commit undoes the other one. It was done in a clone: a foreign change of `AGENTS.md` was reverted. An ordinary commit or pull also moves the index, and then `commit` refuses | yes |
| 2 | **The page doesn't fit AGENTS.md.** There the writer never commits; whoever commits uses a manifest. The page makes `step.py commit` the usual way and the manifest the exception | yes |
| 3 ✓ | **The final tree named on the page is wrong.** It says `37d089c4…`; both orders give `7f4a4a0b2c478200b678898c07f7adf3a9e39744`, with the same nine pairs of images as `rehearsed.txt`. INFERENCE: the tree is that of a rehearsal before the last repairs of the kept test | left to the author |
| 4 ✓ | `undo` also takes back somebody's change of the two image rows of `run.py`, even if no `try` ran | yes |
| 5 ✓ | `undo 2` after `try 1` takes back half of step 1 and ends with exit 0 | yes |
| 6 ✓ | `base` without `LOOM_OCAML_TOOLCHAIN` ends with a Python traceback | yes |
| 7 | AGENTS.md wants check scripts under `run_capped.py`; the page and the script don't use it | no: whoever holds the slots should say how |
| 8 ✓ | After a failed `try` the advice is "try 1", which then refuses until `undo`; `state` calls a failed step "last done" | yes |
| 9 | Somebody has to read the refusals with `OTHER WORDS`; no command for it | yes |
| 10 | No expected answer for `mkdir`, `git fetch`, `git archive`, `tar`, `git revert`; `check_pins.py` prints some 600 lines before its 0 | yes |
| 11 | `BASE` typed as it stands makes git fail; `main-seven-1` can have a higher number | yes |
| 12 | A Python of WSL or MSYS2 counts as Linux: it prints `PASSED` without `check_pins.py` and gate | it now prints `REHEARSAL … Never for main` |
| 13 | A package damaged on the way: `undo` then refuses, and the page has no way out | the digests are checked first |

**The parts for Windows, by reading and with stand-ins for the compiler:** the first build ends with exit 1 and the very words that the script looks for, the second with 0; the 26 calls of `run.py run` fit; `check_pins.py` needs no argument, and with stand-ins for the files of the PC it left no digest unaccounted for; the gate takes both folders. `core.autocrlf=true` does no harm, since `.gitattributes` has `* -text`.

**Controls of the changed script** ([tools/controls.sh](tools/controls.sh)), each seen on Linux: a foreign change of an image row stays, `undo` of another step refuses, a moved HEAD refuses `commit` and `undo`, a damaged patch stops `try`, and a passed step goes back clean.
