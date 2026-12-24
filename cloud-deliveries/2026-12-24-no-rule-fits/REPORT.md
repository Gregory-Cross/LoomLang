# No rule fits: review of the compiler's missing part

Written 2026-12-24T10:42:40Z, after everything else here was pushed. SOURCE unless marked: run or read here on Linux with GCC 13 and OCaml 4.14.1.

## Verdicts

| | |
|---|---|
| **The author's patch, as delivered** | **RETURN.** What it does is right: not one byte differs in any run. But 8 kept tests fail with it, it brings no test of its own, and three things in the runtime needed a mend |
| **The mended patch** ([MENDED.patch](MENDED.patch)) | **Ready for somebody else to read.** I wrote part of it, so I give it no PASS. All kept tests that run on Linux pass |
| Does the author's patch still apply strictly? | **Yes**, to the final series too, byte for byte as the author bound it |
| Is the page silent anywhere? | **No**, on nothing that a record shows ([OWED.md](OWED.md), pushed before I opened the patch) |
| Edition 4 | Untouched: no file under `editions`, `reference` or `docs` changes |

## My own lines, for somebody else to read

MENDED.patch is the author's patch with mine folded in. [MEND-ONLY.patch](MEND-ONLY.patch) has mine alone, on top of the author's.

| Where | What |
|---|---|
| `a1_rules.h` `reserve_failure`, `a1_match`; `a1.h`; one call in `a1_runtime.c` | (1) The room for the failing arguments is there before the first event, no longer asked for when the run ends. Without it: exit 3, `memory guard`, a word the comparer knows |
| `a1_runtime.c`, end of the run | (2) After an internal fault nothing is released any more (contract line 88). Before, the second fault covered the name of the first |
| `a1.h` `a1_covered`; `a1_records.c`; comments | (3) One function says whether a head covers. `walk_value` keeps its old lines, so older tests still find their places |
| 8 kept tests, listed in [PLACES.md](PLACES.md), and one argument in `a1_analysis.py` | They no longer expect the refusal. `plan_runs.py` has learned such an ending in both halves of its model |
| **new:** `a1_unmatched.py`, `a1_unmatched.json` | 20 starts against the evaluator, 43 planted changes, each request for storage refused in turn |

## Still open

1. **Somebody has to read my lines.**
2. **Windows: NOT RUN**, all of it. The list is [WINDOWS.md](WINDOWS.md). Every image gets a new digest, also those without rules.
3. **For the team: is a whole failure an agreement?** One comparer would say yes, the other says no. The writer of frozen rows refuses such a row until that is settled ([PLACES.md](PLACES.md)).
4. **The gate lets no program by rules through yet**, whether a rule fits or not. That is older than this patch.
5. **A gap in edition 4's own tests:** no kept test saw that the origin is lost when a call is handed over. The line is right. My new test sees it. INFERENCE: its one start would fit edition 4's series alone.

## The points

| | Result | More |
|---|---|---|
| 1 | Price [1,0], one line of the search, then the projection, exit 0. The compiled program does all of it | [OWED.md](OWED.md) |
| 2 | Before the line the callee's parameters own the arguments, after it the run itself. A planned stop and the allowance both come first. Lack of storage: exit 3, a right beginning, nothing left over | [REVIEW.md](REVIEW.md) |
| 3 | Only unwritten. Nothing in the printed texts relied on it; some judges and tests did | [PLACES.md](PLACES.md) |
| 4 | **Nothing changes.** 6,056 texts with their manifests are the same bytes; the 76 new ones were all refused for this one reason. Records and exits of the kept sets are the same. Time: no difference beyond the scatter, which is some percent | [results/speed.txt](results/speed.txt) |
| 5 | **1,000 programs, 2,000 runs, 0 differ**, with the author's patch and with the mended one, there also in the development mode. 574 runs end where no rule fits: 156 after a division by zero, 154 with bindings thrown away, 366 with operands open. 192 stop at a shift, only 8 of them certified | [results/runs-prod.txt](results/runs-prod.txt) |
| 6 | Address, undefined and leak checks: clean on the 1,000 programs and the new test, on the final tree. On the kept tests in part: 153 of edition 4's documents and 151 starts by rules. Two planted controls were seen | [results/runs-san.txt](results/runs-san.txt) |
| 7 | 35 faults, 20 of them new ideas. **4 were seen by no kept test**, all are now | [FAULTS.md](FAULTS.md) |
| 8 | "Handover discards waiting origin": the start that was meant to catch it never returns, so nobody asks for the origin. The author's test that sees it is **not** a kept one | [FAULTS.md](FAULTS.md) |

Besides: edition 3's frozen set runs compiled in 433 of 434 documents, 421 before, none failing. The last one needs more than 64 open calls. 8,959 drawn runs of `plan_runs.py` agree with a second model that never saw the runtime's code.

## NOT RUN

Windows and the pinned compiler; the launcher, the gate and the check of an image on real images of such programs; `check_pins.py` to its end (it stops at `gcc.exe`, with and without the patch); `a1_e2_rows.py` and `a1_e3_rows.py` (they need Windows to start); a pipe that really breaks, instead of one that is planted; the kept tests under the sanitizers beyond the parts named.

The scripts in [checks](checks) need the Linux stand-in of the branch `claude/cloud-2026-12-24-edition-four-final`, folder `set/linux`.

Lessons: a patch that lifts a refusal is judged first by the tests that expect the refusal: the author's 4,048 equal records were true, and 8 kept tests failed all the same. And a fault that goes unseen asks where the value is used, not only where it is lost.
New ideas: PROPOSED (1) `a4_set.py` compares the owners of the live record too, not only the blocks: two of my faults passed it (kept tests); (2) every patch that takes a form out of `choices.waiting` names in its report each file that contains the form's words (cards for compiler patches); (3) `plan_runs.py` draws programs for each new way to end before its patch is written, as a second model that costs no build (compiler).
