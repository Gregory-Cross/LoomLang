# The checks of this part

Linux, gcc, OCaml 4.14.1, Python 3. `T` is a clone with the patches in, `E` the folder of its evaluator (`linux-quickstart.py E build`). Nothing is written into `T`.

| Command | Question |
|---|---|
| `python3 -B twenty.py T E/evaluator` | twenty programs that break off, and five on a refused document: what do the page, the runner and the two comparers say? |
| `python3 -B runner_faults.py T` | six rules of the runner, each taken out once: do its own tests notice? |
| `norooms.py NAME ..` | a real compiled program whose N-th request for storage fails, for N = 0 to 249: what does it write, and what does the runner say? |

`norooms.py` needs `gcc -shared -fPIC -o failing.so failing.c` beside it, and `LOOM_TREE=T LOOM_EVALUATOR=E/evaluator LOOM_WORK=SCRATCH LOOM_CHECKS=...`, the folder `checks` of the branch `claude/cloud-2026-12-23-review-of-compiled-seven`.
