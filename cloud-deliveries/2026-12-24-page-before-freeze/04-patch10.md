# 4 · Patch 10

**GO.** It changes a test alone. I planted the fault in the runtime itself, not in the test's own twin, and looked at the reason that the test gives.

| Tree | `a4_ends.py` | Why |
|---|---|---|
| eleven patches | exit 0, 90 runs, 11 twins | – |
| the limit's name hides a failed output and a failed storage | **exit 1**, all 8 new runs, nothing else | exit 3, 129 lines and their digest are right; only the words are `stack guard` where `record transport` or `record storage` is due. That is the fault planted |
| it hides only a failed storage | **exit 1**, the 4 runs of storage, not the 4 of output | the same |
| the first fault, with the test from before patch 10 | exit 0 | so the old test didn't see it, and the new lines are needed |

The digests of the 129 lines: made again by my own script from the evaluator (the start `calls` with a stop ordered at `hold` of the 64th call and the cause `stack guard`, its first 129 lines, with the start's own schedule put back): the same for both observers, and those of all 130 lines too.

One limit of the test, no reason to change it: a twin counts as seen if anything differs, not only the words. I looked at the reason by hand here.

Outputs: `results/patch10-plant-*.txt`.
