# Static analysis, the M1 files under the sanitizers, and a reading

**Result (SOURCE).** No undefined behaviour, memory fault or number overflow was found in this part. No tool finding has a consequence for a run, and every dynamic run below was clean. Two observations are of use without being faults (section 1).

A *finding* here is one place that one tool names with one warning. *Reachable* means: some offer that the launcher can send brings a run there in the state that the tool assumes. An *account* is the record of the live channel, which counts blocks and owners.

## 1. Findings with consequence

None that is a fault. Two observations:

| Place | Label | What |
| --- | --- | --- |
| `m1_nat.c:32-41` (parse), `:101-109` (print) | SOURCE for the times, INFERENCE for the last | Both are quadratic in the number of digits. An E1 start (`MIX3`) with one more pool entry `"zz":999...`, used by nothing: 50,000 digits 0.21 s, 100,000 digits 0.82 s, 200,000 digits 3.1 s (gcc -O2). The transport takes offers up to 8,000,000 bytes. By the same growth one such number takes about 80 minutes. The answer stays right. It is a matter of time only |
| `child.c:13` and `a1_runtime.c:1707` | SOURCE; the fix is PROPOSED | `m1_program_run` is declared by hand in `child.c`, and the unit that defines it sees no declaration. The two agree today. If one is changed alone, no compiler says so, and the call is then undefined. A line in `m1_runtime.h` would let each build check it |

A lesson for the other checks (SOURCE). `child.c` reads the offer into a block that grows by doubling, so AddressSanitizer does not see a read just past the text: a planted one (`peek` looks one byte too far) went unseen over 1,168 offers. `TIGHT` in `m1_lab.py` gives the text a block of its exact size, and then the plant is seen. `tight_wire.py` does the same for E1, E2 and E3.

## 2. Warnings without consequence

Four starts (E1 `MIX3`, E2 `LC1u`, E3 `MixA`, and E3 `BareArg` with a `case_of`) and the M1 program of shape P01, production and development: 59 different units. In all 331 findings at 233 places, and 777 notes of gcc's analyser that it cut a function short. `gcc`, `mingw` and `clang` name many places alike, so the counts of the tools overlap. Lines are those of the repository.

### Judged one by one: these would be faults if the tool were right

| Tool and warning | Place | Why it is not one |
| --- | --- | --- |
| clang `core.NonNullParamChecker` | `a1_records.c:39` (E1), from `P(o->accept)` in the reader record | Not reachable. The tool takes a statement without `accept`. `statement_fields` in `child.c:525-528` refuses that: all three members are required |
| clang `core.BitwiseShift` | `a1_runtime.c:1362`, `x->arity>>(32*i)` | Not reachable. The tool takes `i` = 2. The block was reserved for `bits(arity)` <= 64 bits, so it has at most 2 limbs and `i` <= 1 |
| clang `core.NullDereference` | `m1_runtime.c:13` | Not reachable. It needs a null run and a cell with no run but an ordinal. No caller passes a null run, and a cell is written whole or cleared whole |
| gcc deep `null-dereference` | `m1_runtime.c:161`, `args[1]->assigned` | Not reachable. The tool leaves the loop over the two arguments after one turn. The loop at `:153` tests both for null |
| gcc deep `malloc-leak` | `a1_runtime.c:1548`, `e.box=NULL` | False. A block made for this event has `refs` 0 and state `PRIVATE` until the commit, so `discard` frees it. The tool has lost both values on the way |
| clang `ArrayBoundV2` | `child.c:194,203,221` | False. Each decoded string with its end is no longer than its quoted form, so `length+1` bytes hold all (the comment at `child.c:600` says why). `tight_wire.py` and part `wire` ran over it |
| clang `ArrayBoundV2` | `m1_nat.c:39` | False. Eight digits need less than 32 bits, so `1+(length-1)/8` limbs hold the number |
| clang `ArrayBoundV2` | `m1_nat.c:78` | False. The loop ends at the first limb that is not 0, and the zero natural is refused before |
| clang `ArrayBoundV2` | `a1_runtime.c:605` | False. `r->pool` has `n+2` places: each entry is registered once, and the constants are at most two |
| clang `ArrayBoundV2`, `MallocOverflow`; gcc `-Walloc-zero` | `a1_runtime.c:396,399` | False. Two walks over the same links: the first counts, the second fills from the top down. The count is 1 or more, since the walk starts at an entry, and at most the number of entries |
| clang `ArrayBoundV2` | `m1_records.c:98,143`, `m1_runtime.c:234` | False. `args.count` stops at 2 (`m1_runtime.c:106`), and `image_shape` refuses an arity above 2 |
| cppcheck `memleak` | `a1_nat.c:40` | False. The block goes to the caller in `*z` |
| cppcheck `unassignedVariable` | `a1_runtime.c:59` | False. In production `text` is only named by `(void)text`. In development it is filled before use |
| gcc `-Wconversion` | `a1_runtime.c:1762,1766`: `size_t` added into `unsigned grounds` | It can't lose a digit. `choice_faults` is at most a small multiple of the program's sites (8,000,001 at most). The walks stop at 100,000 steps or grounds each, with two grounds a step at most. 2^32 is far off |
| mingw `-Wbad-function-cast` | `a1_records.c:694`, handle from `_get_osfhandle` | `intptr_t` to a pointer of the same size, as the Windows interface wants. A bad descriptor gives a handle that `WriteFile` refuses, and the run ends with exit 3 |
| gcc `-Wjump-misses-init` (24) | `a1_runtime.c`: 19 `goto cancel` in `event_step`, 5 `goto done` in `m1_program_run` | No variable that a jump passes is read after the label. I compared both lists. The catalogue is freed before each `goto done` that follows its making |

### The rest, by kind

| Kind | Count | Reason |
| --- | --- | --- |
| clang `DeprecatedOrUnsafeBufferHandling` | 18 | Wants the `_s` functions of C11 Annex K. Each `memcpy` follows a check of its size, each `snprintf` has the size of its own array |
| clang-tidy `cert-err33-c` | 13 | Result of `snprintf` or `fprintf` not used. The texts are diagnostics: a long label gets cut, never overrun. The three that turn a `size_t` into digits have 25 or 32 bytes for at most 20 digits. `a1_runtime.c:32` does look at the result |
| clang-tidy `suspicious-string-compare` | 28 | `strcmp(...)` as a truth value. Each place reads as "differs", which is meant |
| clang-tidy `multi-level-implicit-pointer-conversion`, `sizeof-expression` | 24, 6 | Arrays of pointers from `calloc`, given to `realloc` or `free`. `sizeof(block *)` is the size of an element there |
| clang-tidy `easily-swappable-parameters`, `assignment-in-if-condition`, `inc-dec-in-conditions` | 23, 8, 1 | Style. I found no swapped call |
| gcc, clang, mingw `-Wswitch-default`, clang-tidy `switch-missing-default-case` | 6 each | Printed name functions: a `return` for any other number follows the `switch` |
| clang `-Wunused-macros` | 12 | `#define` lines of the bundle, `WIN32_LEAN_AND_MEAN`, a macro that one edition does not use |
| clang `-Wmissing-variable-declarations` | 7 | Public storage of one unit (`loom_a1_*`), named so for the map of the image |
| `-Wmissing-prototypes` | 2 each | `m1_program_run`, see section 1 |
| `-Wredundant-decls` | 1 each | `live_walk` is declared in `live.h` and `a1.h:305`, alike |
| `-Wshadow` (gcc, mingw), cppcheck `shadowFunction` | 2 each | A local `arm`, `digit` or `amount` beside a type or function of that name. The outer one is not meant in any of them |
| `-Wlogical-op` | 1 each | `child.c:275`: `KEYED` is 0 in E2 and E3, so both sides are the same test |
| `-Wduplicated-branches` | 1 each | `child.c:498`: in E1 and M1 both kinds of entry have the same size |
| clang `-Wsign-conversion` | 1 | `a1_runtime.c:398`: the kind of a root, 0 to 2, from `int` into its enumeration |
| clang unreachable code, 3 places | 1 + 2 | `a1_records.c:792,796` (E3 is always `LOCATED`), `child.c:437` (the tool's own guess) |
| clang `DeadStores`, cppcheck `redundantInitialization` | 1, 1 | `a1_records.c:762`: E2 and E3 set `handle` again two lines later |
| cppcheck `constParameterPointer`, `constVariablePointer`, `variableScope`, `funcArgNamesDifferent`, `duplicateCondition` | 13, 6, 1, 32, 1 | Style |
| cppcheck `unusedFunction` | 15 | The one program analysed does not use them. Others do, except `m1_audit_attach`, which the driver uses |
| clang `-Wused-but-marked-unused`, cppcheck `checkersReport` | 1, 1 | A mark that the printer puts on every function. A note about the tool itself |

Left out of clang `-Weverything` as style: `declaration-after-statement`, `padded`, `unsafe-buffer-usage`, `reserved-identifier`, `reserved-macro-identifier`, `pre-c11-compat`, `c++98-compat`, `c++-compat`, `covered-switch-default`, `gnu-zero-variadic-macro-arguments`, `c23-extensions`, `pre-c23-compat`.

## 3. The M1 files under the sanitizers

The sealed packet that `make_inputs.py` reads is not in the repository. So `m1_lab.py` writes the five shapes P1, P2, P4, P01 and P02 as forms, the repository's own `m1_emit.py` prints `program.c` from each, and the image is that with `child.c`, `live.c` and the `m1_*.c` of `compiler/m2/runtime`. The repository's `runtime_driver.c` runs unchanged with a table of inputs made here (71 starts and the driver's 29 modes, 30 in development). What a run must give (records, events, result, owners, exit) is worked out from the shape and the grant, apart from the code.

| Part | What | Judged in one configuration | Faults |
| --- | --- | --- | --- |
| `driver` | `runtime_driver.c`, each status against its expected one | 100 cases, 101 in development | 0 |
| `grants` | grants 0 to whole+1, both observers, every selection, wide numbers, reports, refusals | 274 | 0 |
| `alloc` | 16 starts, each allocation refused, alone and with all after it. Exit 3, the account closes, the output is whole first records of the full stream | 2,648 | 0 |
| `sink` | 16 starts, each `fwrite` refused, each cut to half, each `fflush` refused. Exit 3, the account closes, exactly the records before it | 159 | 0 |
| `wire` | the offer cut after each byte, each byte changed, over a tight buffer | 1,168 | 0 |
| `driver-alloc` | the driver with one of its some 7,400 allocations refused, at about 300 places | 306, 310 in development | 0 |

Configurations: gcc address+undefined, clang address+undefined, clang memory, each in production and development, and gcc -O2 and clang -O3 in production. `driver-alloc` ran in the six with a sanitizer. So 33,992 image runs were judged.

With clang's `integer` and `implicit-conversion` groups the M1 files wrap at one place only: `m1_nat.c:103`, `i-- > 0` at the end of its loop, which is defined.

`tight_wire.py`, E1 (2 starts), E2 (1) and E3 (2): 6,019 offers with gcc and the same with clang, address+undefined. No fault.

### Planted faults

Each check was seen to fail (`--part plants`, `--plant`, `--self-test`). Seen: a frame that leaks when its record can't be sent, a pool box that leaks when its number has no storage, an audit text that leaks, a box used after its end, too few limbs, a shift by 64, a text without its end, a field of an event not set, a freed block not counted, a failed record taken as sent, a full store taken as a record, a grant of one too many, a reader that looks past the end, a borrowed argument released. Each of the ten static tools was seen to name a fault planted for it. Three plants were first missed, and each for a reason in the plant or the check: the slack of the buffer (section 1), a field that nothing reads on that path, and MemorySanitizer, which does not guard the end of a block. The last is now asked of AddressSanitizer only.

## 4. The reading

I read `m1_*.c`, `live.c`, `child.c` in full, and `a1_*.c`, `a1_*.h` and one printed E3 program to judge the warnings. SOURCE unless marked.

- **`a1_cell_full(..)+sizeof "full destination"`** (`a1_runtime.c:39`, `a1_records.c:141`). In bounds: every printed text is `full destination ` with its space, so the address is at worst that of the closing NUL.
- **NULL to string functions.** `object` requires each member that a later `strcmp` reads. Only `W`, `C` and the E1 members of a reader can be missing, and each use of those stands behind a test.
- **64-bit Windows.** No `long` occurs, and no format or cast depends on its width. The real MinGW-w64 headers (11.0.1, gcc 13) give no warning under the team's flags with `-Werror` on all 59 units, and five images link. The formatted output of those objects goes to `__mingw_vsnprintf` and `__mingw_vfprintf`, which know `%zu` and `%llu`. INFERENCE: another version of the headers could choose the C library of Windows instead, so this is worth a look in the team's own map.
- **`live.c` counts for one run in one process**, as its first comment says. A program with several runs, such as the driver, gets sums of all of them. Not reachable in an image.
- **Dangling holders.** After a fault, `ticket.holder` can point into a frame that has ended. Close reads `box` only, so nothing uses it.

## 5. Commands and times

`LOOM_LAB` names a scratch folder, and all output goes there. Four cores were shared with other work, so times are loose.

    LOOM_MINGW=<x86_64-w64-mingw32-gcc> python3 analyse.py [TOOL ...]      python3 analyse.py --self-test
    python3 m1_lab.py CONFIG [--mode development] [--part PART]            python3 m1_lab.py CONFIG --part plants
    python3 tight_wire.py CONFIG [--plant]

| Tool | Time | Findings |
| --- | --- | --- |
| gcc 13.3 warnings, -O2 | 8 s | 40 |
| gcc `-fanalyzer` | 33 s | 0, and 338 notes of a function cut short |
| `gcc-deep`, larger bounds, production only | 327 s | 2, and 439 notes |
| clang 18 `-Weverything` | 8 s | 30 |
| clang `--analyze`, with alpha checkers | 418 s | 35 |
| clang-tidy `bugprone-*`, `cert-*` | 3 s | 109 |
| cppcheck 2.13, win64 | 37 s | 74 |
| MinGW-w64 gcc: the same warnings, the team's flags, `-fanalyzer` | 15, 9, 33 s | 41, 0, 0 |
| `m1_lab.py`, one configuration | 20 to 80 s | 0 faults |
| `tight_wire.py`, gcc and clang | 55 and 89 s | 0 faults |

Exact flags stand in `TOOLS` in `analyse.py`. The MinGW packages of Ubuntu 24.04 (`gcc-mingw-w64-x86-64-win32`, its runtime and base, `binutils-mingw-w64-x86-64`, `mingw-w64-x86-64-dev`, `mingw-w64-common`) were unpacked with `dpkg -x` into the scratch folder and not installed.

## 6. NOT RUN, and limits

- No image ran on Windows or under Wine. The MinGW images were compiled and linked only.
- gcc's analyser cut many functions short, also with larger bounds. On `a1_records.c` of E3 `gcc-deep` ran out of its 3 GB, so only the plain analyser covers that unit. Its silence proves little for the two large units.
- cppcheck 2.13 can't read `c?(pair_t){0}:x`. It got a copy with parentheses there (`readable` in `analyse.py`). It looks at the edition as built and at no `A1_PLANT_*` branch. No tool here looked at one.
- `gcc-deep` and `clang-analyze` ran before a last change of the script that touches only how the lines of the M1 development units are counted.
- The five M1 shapes are written here. They are not the sealed packet's bytes, and `check_results.py`, which needs that packet, was not run.
- Not run: scan-build (its analyser was called through `clang --analyze`), valgrind, a refusal of reads on stdin, development twins of `twins.py` (its archive is not in the repository).
