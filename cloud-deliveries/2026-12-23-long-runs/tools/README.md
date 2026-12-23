# Run it again

Linux, Python 3.11 or later, gcc, OCaml 4.14. The tools borrow three files from other branches, which are not copied here:
`checks/` of `claude/cloud-2026-12-23-compiled-certificate` (`lab.py`, `build_evaluator.py`, `shim/`) and `tools/build.py` of `claude/cloud-2026-12-23-alive-reader`.

~~~sh
export LOOM_REPO=...       # a clone at 4f07c55f; nothing is written there
export LOOM_WORK=...       # an empty folder for images
export LOOM_CHECKS=...     # the folder checks/ named above
python3 $LOOM_CHECKS/build_evaluator.py EV0                 # the evaluator as it is
# a second clone, patches 1 to 3 applied with `git apply`, then:
python3 repin.py CLONE PATCHED                              # pins and tables of places, in PATCHED
python3 -I BUILD.py PATCHED EV1 --locked                    # the alive-reader's build.py; --probe for the other image
export LOOM_EVALUATOR=EV1/evaluator                         # EV0/evaluator for the first
~~~

| Tool | For |
|---|---|
| `long_programs.py sum 1770` | the start of a program (sum, pairs, mutual, lookup, edges) |
| `matrix.py OUT sum 1770` / `sizes.py` | time, memory, bytes |
| `both.py sum:17500 linked-exact` | the streamed comparison; `--plant N` changes one bit |
| `formula.py check sum 1770 88175061` | the predicted size |
| `rules.py 1 2 3` / `chain_test.py` | the pairs of LOOPS.md, the long chain |
| `walls.py deep 60 64` / `comparers.py launcher sum 170` | the limits |
| `keep.py` | a note of a record, a stretch made again |
| `text_test.ml` | the old writer against the new; copy `nat` and `json` of both trees beside it as `old_…` and `new_…` |
| `slots.py EV...` | `get` far into a list |

The kept test needs none of this: `python3 -I -B ../test/long_loop_test.py CLONE EVALUATOR`.
