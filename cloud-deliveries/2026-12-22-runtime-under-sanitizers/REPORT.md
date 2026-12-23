# The C runtime under sanitizers on Linux

**Verdict (SOURCE).** No undefined behaviour, no access outside memory, no lost or wrongly freed block, no use of an unset value, no wrong number and no number that overflows was found in the runtime, in `child.c` or in the printed C of editions 1 to 3, at commit 7bae139. Two smaller faults were found, both in what a run says, with repairs tried on scratch copies: a start of E1 whose literal has no pool entry is refused only after its first record is out (F1), and a pre-entry report has no limit on its bytes (F2). Reading and printing long numbers takes time that grows with the square of their length (F3).

**Still open.**

- Nothing ran on Windows. "Reachable on the team's target" below is INFERENCE from the C text, which is the same there. The MinGW-w64 images were compiled and linked, not run.
- For the owner: a bound on the digits of a numeral (F3), and the sentence of E2 on the order of an offer's members (Q1).
- Rules are not supported by the emitter yet, nor a shared operand, nor a scheduled stop in E3. So no image of those exists, and they are NOT RUN.
- This is an author's evidence, made without a second reviewer. It grants no acceptance.

Words: *exit 2* is a refusal or an inner fault, *exit 3* a stop of the host or of the tool. A *planted fault* is an edit of a scratch copy that a check must notice. The *account* is the record of the live channel, which counts blocks and owners.

## 1. Finds

| | F1 | F2 | F3 |
|---|---|---|---|
| Place | `compiler/m2/runtime/a1_runtime.c:228` (`seed`), seen at `:1432` | `compiler/m2/runtime/a1_records.c:750` (`a1_report`) | `compiler/m2/runtime/m1_nat.c:32` (parse) and `:91` (print) |
| Smallest program | E1, one site `n0: ["literal","gone"]`, and no `gone` in the pool | E3, any start with one pre-entry ground and a very long label (E2 by INFERENCE, the code is the same) | any start with a long numeral, used or not |
| What happens | The record of the entry is sent. Then exit 2, `empty read source t1`. The account closes | The report is sent whole, however long: an offer of 7,800,578 bytes gives 11,700,378 bytes and exit 0. Every other record stops at 4,000,000 bytes | One digit for each pass over the limbs. 200,000 decimal digits: 7.9 s at -O0, 3.1 s at -O2. The answer is right |
| Real start on the target | Yes. The emitter takes it in E1. E2 and E3 refuse it before the image | Yes, but only with labels of megabytes. INFERENCE: the launcher takes 8,000,000 bytes and says CAPPED | Yes. INFERENCE: the launcher stops a child after 12 s, so from some 250,000 digits on the run is CAPPED |
| Consequence | A run that should not start publishes one paid event, and says "inner fault" about a fault of the document | An answer is lost to the cap instead of the tool's own "record bytes" | No wrong answer. A valid start can't be run |
| Repair, PROPOSED | At the end of `seed`, give `M1_INVALID` if a literal site names no entry. Also in `a1_emit.prepare` | Set `limit` and `at_limit` as `a1_project` does | Take nine digits for each pass: 8.5 times faster, equal to Python on 1,647,076 operations. The square stays |
| Tried | `tools/repairs.py`: 0 records, `catalogue`, exit 2 | `tools/repairs.py`: exit 3, `record bytes` | `fuzz/proposed_numerals.py` |

SOURCE: with the repairs of F1 and F2 in, all 1,814 frozen streams that agreed before still agree. The exact texts are in those two scripts.

Other places that grow with the square, each from 1 or 2 MB of offer on (table in `fuzz/NOTES.md`): E1 compares each pool name with all earlier ones (`child.c:491`) and each value too (`a1_runtime.c:247`). In E2 and E3 names chosen to crowd the text index (`a1_runtime.c:171-301`) do the same; common names don't.

**Q1, a question and no fault.** E2's page (`editions/E2/EDITION.md:29`) lets the reader accept permutations of the last three members only, in the original order of the others. `child.c` accepts any order, in E2 and E3. The reader can't know the original order, and of the 702 frozen E2 offers read, 606 have their members in alphabetical order. PROPOSED: change the sentence, not the reader. A fixed order in the reader would refuse those frozen offers.

**A caution, no fault today.** `child.c:13` declares `m1_program_run` by hand, and the unit that defines it sees no declaration. If one side is changed alone, no compiler says so and the call is undefined. PROPOSED: one line in `m1_runtime.h`.

## 2. How the images were made

SOURCE. The repository's own `a1_bundle.py` runs on Linux unchanged and gives the seven units and the headers. `tools/lab.py` compiles them with the team's flags and the sanitizers' own. The object of a runtime unit is shared by all programs of one edition and mode, since only `program.c` reads `A1_FILL`.

Stand-ins, all in `shim/`:

| Windows | Here |
|---|---|
| `WriteFile`, `CloseHandle` | `write`, `close`. The handle is the file's number |
| `GetEnvironmentVariableA` | `getenv`, with the same answer for a buffer that is too small |
| `SetNamedPipeHandleState` | gives TRUE |
| `_get_osfhandle`, `_fileno`, `_setmode` | the number itself, `fileno`, nothing |
| `DWORD` | 32 bits |
| `malloc`, `calloc`, `realloc` of Loom's objects | the same, and the n-th can be refused. So can the n-th write |

That the images are the right ones shows in their output: **1,814 rows of the frozen tables of E1 and E2 give the exact frozen stream**, and 1,454 streams of edition 3 have the SHA-256 that the development tables state, in each of three sanitizer builds and both modes. The four rows (two starts) that differ are expected: `grounds-5b` has a profile that no edition has, and `MR-schedule` is refused by the launcher and not by the image.

The table of the starts that the emitter refuses is printed by each script. Those have no image.

## 3. What ran

Every run is judged on its exit, on the sanitizers' words, on the text of exit 2 (a text that is no refusal of a document counts as a fault) and on the account.

| What | Builds | Amount | Faults |
|---|---|---|---|
| Frozen streams, production and development | gcc and clang address+undefined, clang memory | 6 × 1,814 equal | 0 |
| All starts below `compiler/` that give an image, both observers | the same | 6 × 1,482 runs | 0 |
| Starts inside the development tests | the same | 6 × 1,836 runs | 0 |
| **A refusal at every step**, 26 programs of our own: every W and every C up to 120 values an axis, a grid of pairs, each allocation refused alone and with all later ones, each write refused or halved | one mode in each of the three | 3 × 24,729 runs | 0 |
| The same with fewer points, 791 starts of the repository | gcc address | 70,868 runs | 0 |
| Large programs: loops of 4,000 turns, values 4,000 deep and pools 60,000 deep, 90,000 fields, 300 arguments, 64 frames, numbers of 1 to 200,000 digits, case numbers at the edge of a word | all three | 3 × 54 runs | 0 |
| Random programs of all profiles, each cut and with refusals of the host | all three | 3,600 programs, 8 runs each that has an image | 0 |
| Arrays with their exact size (`LOOM_TIGHT=1`): frozen streams, starts, random and own programs | gcc address | as above, once | 0 |
| The repository's own planted twins | all three | 174 rows | only A433, which loses a block on purpose |
| Broken owners: does the runtime's own diagnosis stay inside its memory? | gcc address, clang memory | 9 each | 0 |
| Names with marks that C could misread, warnings of all printed programs under `-Werror` | gcc | 13 names, 880 programs | 0 |
| Numbers against Python | three | 10,925,543 operations | 0 |
| Reading of offers, libFuzzer with leaks | address+undefined, memory | 39,607,523 documents | 0 |
| Reading of offers made by structure, against a Python model | three | 357,520 documents | F1, and Q1 |
| The older `m1_*.c` in the same folder | five | 33,992 runs | 0 |
| Static analysers and all warnings | gcc, clang, clang-tidy, cppcheck, MinGW-w64 | 331 findings judged | 0 |

The last five rows were made by two subagents; I read their notes, repeated F1, F2 and Q1 myself, and corrected one proposal (Q1). Details: `fuzz/NOTES.md`, `static/NOTES.md`.

**Lines reached** (`tools/coverage.py`, my own programs and the repository's): `a1_analysis.h`, `a1_case.h`, `a1_order.h` and `a1_nat.c` all lines, `a1_records.c` 593 of 596, `a1_runtime.c` 1,018 of 1,051, `child.c` 318 of 328, `live.c` 89 of 107, `m1_nat.c` 66 of 79. The number and offer tests reach the rest of `m1_nat.c` and `child.c` but the failure of `_setmode`. `tools/broken.py`, which is not in these figures, runs most of what is left in `a1_runtime.c`, the texts of inner faults. "Stage size", the last activation and a full 64-bit counter were reached by nothing: no run is long enough.

**Planted faults.** All were seen: 10 kinds in `tools/plants.py`, 13 for the numbers, 18 for the reader, one for the comparison of builds, and one for each static tool and M1 check. Three lessons came from plants or counts that first failed:

1. Storage one limb short was "well" at first, since the runtime itself refuses it with exit 2. Since then exit 2 needs a known text.
2. Random programs first passed because every one was refused: the writer in `plan_runs.py` names other descriptors than an image asks for. Counting the outcomes by kind showed it.
3. A read past the end of the offer is not seen by the address sanitizer, since the reader's arrays grow by doubling. `LOOM_TIGHT=1` gives them their exact size.

## 4. Warnings without a consequence

SOURCE. The full table with reasons is in `static/NOTES.md`, section 2. In short:

- Unsigned numbers that wrap (`tools/wraps.py`): only `i--` at the end of a loop, the product of the hash (`a1_runtime.c:171`) and the difference of two limbs (`a1_nat.c:108`). All are meant.
- `size_t` into `unsigned` for the count of grounds (`a1_runtime.c:1762,1766`). The count is bounded far below 2^32.
- clang's analyser on `a1_records.c:39`, `a1_runtime.c:1362` and nine places of array bounds: the state that it assumes is refused earlier.
- gcc's analyser on `a1_runtime.c:1548`: a false leak.
- Prototypes, shadowed names, unused macros, `strcmp` as a truth value, `snprintf` without a look at its result.

## 5. What the team should run after each change

PROPOSED: `sh tools/after_change.sh`. **3 min 21 s** on four cores from an empty scratch folder (SOURCE, one run; then with a stricter gate for the streams).

| Part | Time | Finds |
|---|---|---|
| `plants.py` | 13 s | whether the sanitizers still see anything |
| `corpus.py`, gcc address, frozen streams | 51 s | each changed byte of E1 and E2, and memory faults |
| `devstarts.py`, clang address, development | 101 s | the same for E3 |
| `own.py`, clang memory | 10 s | unset values, extremes |
| `sweep.py --short`, gcc address | 14 s | a leak on any refused step |
| `own.py --random 100` | 12 s | a new seed each day |

It needs a Linux with gcc, clang 18 with its runtime libraries (`libclang-rt-18-dev`) and Python (3.13 was used). A virtual Linux on the build host would do.
After a change of `child.c` add `fuzz/reader_fuzz.py` (2.5 min an edition) and `LOOM_TIGHT=1` (5 min). After a change of `m1_nat.c` or `a1_nat.c` add `fuzz/nat_check.py` (3.5 min a build). Before a milestone add the full `sweep.py`, own programs and repository (4 to 12 min each). The static tools gave nothing beyond the sanitizers here; `-Wconversion` with MinGW-w64 gcc (15 s) is the one worth keeping.

## 6. NOT RUN

- Windows, Wine, the launcher, the pinned compiler, Windows' C library.
- Valgrind. The memory and address sanitizers cover its ground here.
- `-O0` images under the memory sanitizer (they were made at -O1), and link-time optimisation.
- Two separate refusals of the host in one run, other than "this one and all after it".
- Time at 8,000,000 bytes of offer: those figures are extrapolated.
- Offers over 5,000 bytes in libFuzzer. Larger ones only in the made and the large programs.
- The random programs' results against the reference evaluator. Only the sanitizers and the account judged them.

Two alarms were the lab's own. In the coverage build an image crashes after a refused allocation, because gcov's own storage goes through the same stand-in; no other build does. And with `LOOM_TIGHT=1` four starts with pools of some 100,000 entries or slots were too slow for the time limit, until the exact size was kept to the first 2,000 items; then all four passed.

## Files

`shim/` stand-ins. `tools/` the lab: `lab.py`, `corpus.py`, `devstarts.py`, `own.py`, `sweep.py`, `planted.py`, `broken.py`, `plants.py`, `emitted.py`, `wraps.py`, `slow.py`, `coverage.py`, `repairs.py`, `after_change.sh`. `fuzz/` numbers and reader. `static/` analysers and the M1 files. All write to the folder that `LOOM_LAB` names, never to the repository.

Lessons: a check passes for nothing when its subject is refused or its arrays have slack: count the outcomes by kind, plant a fault for each kind, and give each buffer its exact size (`tools/plants.py`, `LOOM_TIGHT`, section 3).
New ideas: PROPOSED — keep this lab as a second, independent platform whose byte-equal streams test the compiler as well as the runtime; let the image check each literal of E1 as E2 does; add outcome counts to every development test, so that a run in which all is refused fails.
