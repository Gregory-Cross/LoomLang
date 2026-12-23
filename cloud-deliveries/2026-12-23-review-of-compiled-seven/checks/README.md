# The checks of this review

They need gcc, Python 3 and the evaluator. Nothing is written into the repository. `S` is a scratch folder.

```
export LOOM_TREE=TREE            # today's main 93fdc265 with the patches, in the order of REPORT.md
export LOOM_EVALUATOR=EV         # the evaluator of that tree, built with checks/build_evaluator.py of the author's delivery
export LOOM_WORK=S               # images and objects
```

| Command | Question | Result |
|---|---|---|
| `nat_test.py RUNTIME S [-O2]`, `nat_test.py RUNTIME S all` | `a4_nat.c` alone against Python; its planted faults | nat.txt |
| `whole.py 0 700` | my own starts: evaluator = compiled program? | whole.txt |
| `dot29.py PACKED.json.xz.b64 PART OF [FAULT]` | the 2,000 starts of dot/0429 against both | dot29.txt |
| `limits.py [NAME ..]` | is a wrong line written where the two end differently? | limits.txt |
| `older.py OLD NEW [EVERY]` | the same tokens and object code for editions 1 to 3? | older.txt |
| `strangers.py` | the seven names under older profiles, and in other forms | strangers.txt |
| `faults.py`, `faults.py --row` | twelve planted faults: who sees them? | faults.txt |
| `places.py OLD NEW` | do the repository's tests still find their lines? | tests.txt |
| `on_linux.py TEST.py [arguments]` | a test of the repository on Linux, unchanged | tests.txt |
| `keep.py a4_template.txt OUT` | makes the kept test of patch 4 | |

`programs.py` makes the starts, `both.py` builds and runs. `shim/` (stand-ins for a few Windows calls) and the build script of the evaluator are the author's; everything else is mine.
