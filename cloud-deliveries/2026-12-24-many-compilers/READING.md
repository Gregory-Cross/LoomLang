*Written by a subagent from the sources alone, before anybody opened 0634's list. The verdicts and corrections stand in REPORT.md. Its folder `scratchpad/tree` is the base named there.*

# What the C of an image supposes beyond C11

Paths are relative to `scratchpad/tree`. `RT` = `compiler/m2/runtime`, `MA` = `compiler/m2/machine`, `CH` = `compiler/m2/integration/child.c`, `LX` = `compiler/m2/editions/E3/tests/linux`.
SOURCE = it stands in the code at the line cited. INFERENCE = my reading of C11 or of a compiler's habits. CHECKED = I also ran a small trial (gcc 13.3, clang 18.1, tcc 0.9.27, pcc 1.2.0, x86-64 Linux, scratch copies only).
No image was run and no record was compared.

**Read.** All of: a1.h, a1_runtime.c, a1_records.c, a1_nat.{c,h}, a4_nat.{c,h}, a4_event.h, a1_case.h, a1_analysis.h, a1_rules.h, a1_order.h, m1_nat.{c,h}, m1_internal.h, m1_runtime.h, live.{c,h}, CH, both shims; the printers in calls.py, arms.py, a1_emit.py; program.c of docs/start/sum-4 and parts of others (725 of the 843 E4 starts, and both docs starts, gave C text; the other 118 are refused by the emitter).
**Skipped branches** (no production image of E3/E4 takes them): every `A1_PLANT_*`, `A1_O9_LIVE`, `A1_FAIL_KIND`, `A1_SEND_*`, `A1_OBSERVE`, `A4_WATCH`, `M1_DEVELOPMENT`; the bodies of `A1_GUARD` (development builds); `#ifndef LOOM_A3` / `#ifndef LOOM_A2` (E1 and E2: seed, lookup, the index of contents). I read those last ones, but list nothing from them.
**Not exercised:** no one of the 725 starts prints an `a1_hand` or a `group_N` driver (CHECKED). Those I read only as templates (MA/calls.py:1191-1206, 1357).

## A. Suppositions

### A1. Stack and depth

| # | What | Where | Class | What breaks it | How it shows | Guard |
|---|---|---|---|---|---|---|
| 1 | **The limit D on open calls is worked out from the frame sizes that the compiler reports.** If the calls form a cycle, D = as many frames as fit in 2 MiB - 1 MiB - 4000. A run that reaches D writes a stop with the cause `stack guard`. So the record of such a run depends on compiler, level and the distribution's default flags | SOURCE MA/a1_bundle.py:156-179, 226; compiler/linux-compile.py:25-26; RT/a1_runtime.c:1681-1684 | unspecified (C11 says nothing on frames) | any change of compiler or flag. CHECKED on E4 line 655 (from 0): gcc -O0 2611, gcc -O0 without Ubuntu's stack protector and CET 2720, gcc -O2 2838, clang -O0 2291, clang -O2 3036 | **record bytes**, only for programs whose calls (not self tail calls) nest deeper than the least D | none on Linux. By design: "Its size ... belongs to the compiled program" (compiler/m2/editions/E3/EDITION.md:178), and such a run "never counts as agreement". E1/E2 have the fixed 64 (MA/a1_emit.py:26-28). In the 725 starts only 5 have a D above 64 |
| 2 | The program has a stack of 2 MiB | SOURCE MA/a1_bundle.py:41-42 | outside C11 | Linux: a `ulimit -s` below about 1.1 MiB, or a thread with a small stack. The usual 8 MiB has room to spare | SIGSEGV near D, a broken-off record | Windows: MA/check_image.py:468-476 reads the header. **Linux: nothing** (compiler/linux-compile.py sets only RLIMIT_AS, line 35) |
| 3 | 1 MiB is enough for all that is not a generated function | SOURCE MA/a1_bundle.py:38-40: "An assumption, so provisional" | outside C11 | nothing I see; see section C | crash | none, but a wide margin |
| 4 | The frames of the first compile are those of the image | SOURCE linux-compile.py:24-27: program.c is measured alone with `-c`; then everything is compiled anew and linked, and not measured again | tool | LTO or whole-program builds: a1_step and event_step (896 bytes in E4) could move into `definition_N` after the measuring (INFERENCE) | D too large for the reserve: crash | `-fno-lto`, and two compiles with the same flags |
| 5 | A frame is below 4000 bytes, else no image | SOURCE MA/a1_bundle.py:37, 222 | tool, for Windows' stack probe | Linux needs no probe and refuses too. CHECKED: root of E4 line 1 has 4656 bytes at gcc -O0 | "NOT COMPILED". **Which programs compile at all depends on the compiler** | the refusal itself |
| 6 | Function names in the `.su` file are plain words | SOURCE linux-compile.py:25 (`\w+`) | extension (`-fstack-usage`) | gcc -O2 renames: CHECKED `definition_1.constprop`. tcc and pcc have no such report | KeyError, "NOT COMPILED" | caught at linux-compile.py:100 |

The depth guard itself supposes nothing: it **counts** (`f->level`, RT/a1.h:91, set in program.c as `caller->level+1`, MA/calls.py:1226). No address of a local is compared, no VLA, alloca, setjmp, signal handler, thread, asm, `__int128` or `__builtin_*` anywhere in the units (CHECKED by grep). The one `volatile` is in the development `fill` (MA/calls.py:1516-1518).

### A2. Input, output, system

| # | What | Where | Class | What breaks it | How it shows | Guard |
|---|---|---|---|---|---|---|
| 7 | **write() takes the whole block of up to 1 MiB, or fails.** A short count ends the run as `record transport` | SOURCE RT/a1_records.c:816, 827, 830; LX/windows.h:18 loops only for EINTR with nothing sent | POSIX allows a short count | Linux: a signal that stops or resumes the program while the pipe is full. CHECKED with a small program: SIGSTOP, then SIGCONT, `write` of 1048576 returned 65536. Also Ctrl-Z, a debugger, a non-blocking pipe, a full disk | exit 3, record broken off after a block; only for a line above the free room of the pipe | run-time test, and it treats a healthy case as a fault |
| 8 | A closed pipe gives an error return | SOURCE RT/a1_records.c:830 (no handling of SIGPIPE anywhere) | POSIX default is death by SIGPIPE | any Linux reader that stops early | killed by signal 13 instead of exit 3; no live line. linux-compile.py kills both sides anyway (line 43) | none |
| 9 | No room gives NULL | SOURCE every calloc/malloc/realloc is tested, e.g. RT/a1_runtime.c:84-87, RT/a1_records.c:37-38 | C11 7.22.3 promises it; Linux overcommit breaks it | overcommit without a limit | killed by the kernel instead of the stop `memory guard` or exit 3 | linux-compile.py:35 (RLIMIT_AS 4 GiB); without that wrapper none |
| 10 | Where `memory guard` strikes is the machine's affair | INFERENCE from RT/a1_runtime.c:1425-1426, 1500-1501 | unspecified | another allocator or limit | record bytes of such a stop | none, by design |
| 11 | A HANDLE is a file descriptor, carried int -> intptr_t -> void * -> intptr_t -> int | SOURCE LX/io.h:10, LX/windows.h:18-19; CH:45; RT/live.c:209; RT/a1_records.c:813 | implementation-defined (6.3.2.3) | CHERI; a number above INT_MAX is cut | write to a wrong descriptor: exit 3 | value checked for overflow of uintptr_t only (CH:42) |
| 12 | stdout is written with `write` past stdio, unbuffered | SOURCE RT/a1_records.c:810-833. The only use of `stdout` is CH:618, so nothing mixes | POSIX | nothing now. A later `printf` to stdout would come out of order | record order | none |
| 13 | No text mode: `_setmode` does nothing | SOURCE LX/io.h:7-8; RT/a1_runtime.c:2036; CH:588 | true on POSIX | - | - | on Windows the real call is tested for <0 |
| 14 | `LOOM_M1_READY` names an open descriptor | SOURCE CH:33-50, 587 | environment | run by hand | exit 3, "readiness pipe unavailable" | run-time test |
| 15 | fprintf to stderr is not checked | SOURCE CH:579, 614; RT/a1_runtime.c:2160-2162 | allowed | - | a missing diagnostic; the exit is still right | none |

### A3. Widths and representation

| # | What | Where | Class | What breaks it | How it shows | Guard |
|---|---|---|---|---|---|---|
| 16 | size_t has 64 bits. uint64_t numbers go through `size_t` printers (`N`) and hashes shift by 32 | SOURCE RT/a1_records.c:65, 101; RT/a1_runtime.c:177, 337; RT/a4_event.h:164 | implementation-defined | 32-bit targets, x32 | compile error | **yes**, `_Static_assert` RT/a1_runtime.c:11, linked into every image |
| 17 | `uint32_t` is not promoted to a wider signed type, so int has at most 32 bits. `word<<k>>31` drops the high digits only then | SOURCE RT/a4_nat.c:304 (normalising the divisor) | implementation-defined | ILP64 only | wrong k, and with it wrong quotients: silent | **none**, and RT/a1_runtime.c:11 doesn't cover it. Repair: `_Static_assert((uint32_t)-1>0 && sizeof(int)==4,...)`, or cast the shift's result |
| 18 | int has at least 32 bits for `(int)k` (rule or path number) | SOURCE RT/a1_rules.h:186; RT/a1_analysis.h:170 | implementation-defined above INT_MAX | 16-bit int | - | RT/a1_runtime.c:1867 bounds the nodes by 8000001 |
| 19 | **A block has at most 88 bytes: sizeof(block)+4 <= 92** | SOURCE RT/a1_case.h:39. CHECKED: sizeof is 88, so **nothing to spare** | implementation-defined layout | one more member of 4 bytes or more in `block`; 8-byte enums; 128-bit pointers | compile error | **yes**, it is the assertion. It doesn't count the allocator's own bytes, so the "account of memory" (lines 37-38) is about sizeof alone |
| 20 | All bits zero is a null pointer: calloc'd pointers are tested as NULL | SOURCE RT/a1_runtime.c:84 (slots, link, id.pool, limbs; tested e.g. at 133 and RT/a1_nat.c:36), 561-567 (made, pool, literals), 303 | not promised by C11 | no known target | crash | none |
| 21 | uint32_t and uint64_t exist | RT/m1_nat.h:9 | optional types (7.20.1.1) | exotic | compile error | the compiler |
| 22 | A char literal above 127 keeps its byte | SOURCE RT/a1_records.c:982, 1005 (`\xe2\x9f\xa9`); names as octal in program.c, MA/calls.py:909-913. Read back as `const unsigned char *` (a1_records.c:47) | the value in a signed char is implementation-defined; two's complement gives the byte back | nothing real | record bytes | none needed |
| 23 | ASCII: letters lie side by side, JSON text is written in the execution set | SOURCE CH:138-139, 213; RT/a1_records.c:44-64 | implementation-defined (digits alone are promised) | EBCDIC, `-fexec-charset` | record bytes | none |
| 24 | `gen` is 32 bits and wraps | SOURCE RT/a1_runtime.c:880; RT/a1.h:57 | guaranteed (unsigned) | - | after 2^32 releases of one ticket a stale cell could match. Holder and activation are tested too (line 805) | partly |

### A4. What looks doubtful and is guaranteed after all

- **Order of evaluation.** I looked at each nested call and each `++` in an argument or initialiser. None has two side effects on one object without a sequence point. `P(..); N(..);` are statements. Calls on one run that change it are joined by `||`/`&&` (e.g. RT/a1_runtime.c:1800, RT/a1_analysis.h:65). `block_name(text,...)` is used once per call (77, 115). `*w->text++ = *w->next++` (CH:231, 233) touches two objects. `*t=(ticket){... t->gen ...}` (RT/a1_runtime.c:1211, 880; RT/a1_rules.h:182) reads before it stores. The pairs of `a1_short` calls (1496, 1552; a1_order.h:77) are pure.
- **Signed overflow.** Sums are size_t or uint64_t. The only signed arithmetic on data is one digit (RT/a1_records.c:91-93). PTRDIFF_MAX is mixed with size_t, always positive (RT/a1_runtime.c:83, 1402).
- **Shifts.** Every count is below the width: `32-s` and `32-k` are 1..32 on 64-bit values (RT/a4_nat.c:230, 285, 316, 351), `s ? ... : 0` at 246, `(size_t)1<<b` only after b<=62 (82-83), `32*i` for i<2 (RT/a4_event.h:159; RT/a1_runtime.c:1559, where the count is at most 2). `while(!(word<<k>>31)) ++k` needs a highest word that is not zero: kept by the rule at RT/a4_nat.c:3-6; a broken natural would shift by 32 (undefined), and nothing tests it there.
- **Structures.** No structure is hashed, compared or copied by bytes. memcmp and one memcpy work on uint32_t arrays, the other memcpys on char (RT/m1_nat.c:57, 69; RT/a1_records.c:41, 89; RT/a4_event.h:62). Padding is never read. Contents are hashed member by member. Endianness never shows.
- **Flexible array** `block.slot[]` (RT/a1.h:50): room is `sizeof *b + slots*sizeof *b->slot`, with a check for overflow (RT/a1_runtime.c:83-84). An automatic `block subject={.id=...}` (RT/a1_analysis.h:95) is allowed; only `id` is read from it.
- **Strict aliasing.** No object is read through another type. `void *` always goes back to its own type (RT/a4_event.h:15, 19). So `-fstrict-aliasing` changes nothing by my reading.
- **Pointers to cells** serve as identities (`t->holder!=c`, RT/a1_runtime.c:805, 993), by `==` alone; no `<` between pointers. A ticket can keep the address of a cell in a dead frame only after a fault, and then only `box` is read (727-730, 761-765). `caller->inner` can go stale, but each printing writes the whole chain before it reads it (RT/a1_records.c:239-240). The cast there takes `const` from an object that is not const (the `f` of the generated functions).
- **Zero sizes.** `append` returns at n=0 before memcpy and realloc (RT/a1_records.c:16), so a NULL source with 0 never gets there. calloc counts are at least 1 (`+1` at RT/a1_runtime.c:556-583); `grow` starts at 16 (CH:55).
- **Uninitialised reads.** I found none. `cell pass[N];` of a driver is filled whole by `a1_carry` (RT/a1_runtime.c:1141-1143). `depth`, `b` (RT/a1_rules.h:144-145) are set by `a1_fits` before use. `goto done` jumps over `catalogue entries={0}` (RT/a1_runtime.c:2050-2053): allowed, and `done:` doesn't use it.
- **snprintf** with `%zu`, `%llu`, `%u` and casts to match: right in C11. Buffers of 25 and 32 chars hold 20 digits. Diagnostics can be cut (RT/a1_runtime.c:63, 384 bytes), which touches stderr only.

### A5. Extensions and names

| # | What | Where | Class | What breaks it | How it shows |
|---|---|---|---|---|---|
| 25 | `__attribute__((noinline))`, `((unused))` | SOURCE MA/calls.py:1222-1224, 1191; LX/windows.h:15-21 | extension | MSVC. gcc, clang, tcc and pcc compile the units (CHECKED on two starts; pcc warns inside the system's own headers) | compile error |
| 26 | `_GNU_SOURCE` is defined in windows.h, which RT/a1_records.c:3 includes **after** a1.h has brought in stdio.h. So there it has no effect (CHECKED) and `-std=c11` keeps strict ISO names. It works because unistd.h declares write/close/ssize_t anyway and the shim declares `fileno` itself (LX/io.h:6, LX/windows.h:14). In live.c and CH the shim comes first, and it has effect | SOURCE | reserved identifier, order of includes | a libc where write is hidden or `fileno` is a macro (some BSDs) | compile error |
| 27 | Reserved names: file-scope functions `string` (str + small letter: CH:207, RT/a1_records.c:44) and `token` (to + small letter: CH:110); enum constant `ENTRY` (E + capital: RT/a1.h:120) in a unit that reads errno.h; `pair_t` (POSIX `_t`, RT/a1.h:212) | SOURCE for the text; class by 7.1.3 and 7.31 INFERENCE | reserved, so formally undefined | a later libc | compile error, never silent |
| 28 | Common words as names beside system headers: `end`, `range`, `pair`, `work`, `pool`, `escape`, `object`, `line`, `key`, `run`, `name`, `AND`, `OR`, `GET`, `CALL` | SOURCE RT/a1.h, RT/a4_event.h, CH | allowed | real Windows headers, another libc | compile error |
| 29 | One printed `if(b==0) {` per analysis or rule, one inside the other | SOURCE MA/arms.py:597-599. Deepest braces in the 725 starts: 5 (CHECKED) | C11 promises 127 levels (5.2.4.1) | clang stops at 256 (CHECKED with a made-up file) | compile error |

## B. Options on our compile line

Linux: SOURCE compiler/linux-compile.py:13. Windows: the same seven, SOURCE compiler/m1/machine/production_build.py:10 and compiler/m2/development/c_forms.py:49, with GCC 16.2.0 of mingw64 pinned by hash (c_forms.py:39-47), link options at production_build.py:11-12, GCC's own `-mtune=generic -march=nocona` at line 53, runtime library `msvcrt.dll` (MA/production_profile.py:16).
**Nowhere in the tree did I find a stated reason for the choice of the flags.** So the reasons are INFERENCE but where a quotation stands.

| Option | Why |
|---|---|
| `-std=c11` | INFERENCE: `_Static_assert`, designated initialisers; strict names. Also turns trigraphs on: harmless, since `?` in names is printed in octal (MA/calls.py:913). On Windows with msvcrt.dll it very probably also chooses mingw's own printf, which knows `%zu`; four places **decide** by `%zu` text (RT/a1_case.h:57, RT/a1_rules.h:206, RT/a1_analysis.h:186, CH:438). Not checked here |
| `-O0` | SOURCE, the fact: "The images are built without optimisation" (compiler/m2/development/a1_jumps.py, docstring of `texts`). Reasons nearest to it: the printed text is shaped for it, "GCC -O0 would keep 32 bytes of the frame for each `(cell){0}`" and "GCC clears the whole array first ... and the check of the image refuses both" (MA/calls.py:1369-1372); at other levels "the check may refuse a right text" (a1_jumps.py, same place). So it serves the reader of the assembly, not the meaning of the C |
| `-fno-inline`, and `noinline` in the text | INFERENCE: each generated function must exist, for the frame report, the bound B and the check of call sites. "The compiler keeps every printed function, also one that nothing calls" (MA/a1_bundle.py:47-48) leans on it, and on -O0 |
| `-fno-lto` | INFERENCE: the frames measured per unit are those of the image; one object per unit for the check |
| `-Wall -Wextra -Werror` | SOURCE as a finding, "No compiler warning" (compiler/m2/OPEN-ITEM.md, A-1b). A newer gcc with a new warning turns it into a compile error. CHECKED: no warning on two starts with gcc -O0, -O2, -O3 and clang -O0, -O2 |
| not set | `-fwrapv`, `-fno-strict-aliasing`: by A4 not needed. `-fno-stack-protector`, `-fcf-protection`, PIE: left to the distribution, and they move D (row 1). `--stack`: left at 2 MiB (row 2) |

**What would break under ...** (by reading)
- **-O2, -fstrict-aliasing:** nothing in the meaning that I can find. The frames and so D change (rows 1, 6). A pure tool break: `.constprop` names.
- **Inlining:** `noinline` holds the generated functions; runtime inlining only moves bytes from the margin's side to itself. No harm without LTO.
- **LTO:** row 4: frames measured before linking are no longer true. The only optimisation that can turn into a crash.
- **clang:** same meaning; D differs even at -O0; 256 levels of brackets.
- **tcc, pcc:** they compile the text, but give no frame sizes, so linux-compile.py can't size D. With a hand-made D the meaning should hold; their own faults are another matter.

## C. Does a bound on frames depend on program.c only?

Yes. SOURCE: MA/a1_bundle.py:44-66 lists `root`, `definition_N`, `group_N` and nothing else; linux-compile.py:24 measures program.c alone. All the rest (main, m1_program_run, a1_root, the whole runtime, libc) is in the assumed 1 MiB.

**Recursion in the runtime: none.** SOURCE: releases use links in the dying blocks (RT/a1_runtime.c:118-145), the walk likewise (724-741), the catalogue uses arrays (510-535), the projection a heap array (RT/a1_records.c:970-1011), pending frames a chain (237-240). CHECKED: the call graph of gcc for the runtime units has no cycle. The one call through a pointer is CH:266, in the reader of the offer: `object` -> `context` -> `object` ... It is recursive in the graph and bounded by the fixed schema (offer, context, descriptors or schedule fields: three levels), and over before the first generated frame.

Worst chain at gcc -O0, E4 (CHECKED, from `-fcallgraph-info=su`, bytes): above root 480 + 912 + 32 = 1,424 (main, m1_program_run, a1_root); below the last generated frame 2,400 (a1_step 48, event_step 896, reckon, stage, prepare_stop, a1_record, pending ... append). Together 3,824, and what libc takes for snprintf, malloc or write (not measured; a few KB, INFERENCE). Against 1,048,576: more than a hundredfold. The runtime's depth doesn't grow with program or data.
gcc calls 18 runtime frames "dynamic,bounded" (pushed arguments); the figures hold the bound. The generated ones are "static".

## D. The five most likely to bite

1. **D comes from the compiler's frames (row 1).** Another gcc, clang, level or distribution gives another `stack guard` place: different record bytes for deep recursion that isn't a self tail call, with nobody at fault. Compare such runs as the edition says, or give D from outside.
2. **Short writes count as a broken transport (row 7), and SIGPIPE kills (row 8).** Ctrl-Z and `fg` in a long run with large lines is enough on Linux. The repair is a loop in the shim's WriteFile.
3. **Stack and memory of the host (rows 2, 9).** Nothing on Linux checks `ulimit -s`; overcommit turns `memory guard` into a kill. Crash or signal, never a wrong record.
4. **The tool chain round the C (rows 4-6, 29, -Werror).** Frame above 3999 bytes, `.constprop` names, no `.su`, clang's 256 levels, LTO after measuring. All loud except LTO.
5. **Two layout suppositions with no slack or no guard:** sizeof(block)+4 == 92 exactly (row 19, guarded, trips at the next member) and int of at most 32 bits in the division (row 17, unguarded, silent, but on no common target).

I found **no** undefined behaviour that a correct optimiser could use against the E3/E4 production text. That is the result of one reading, not a proof.
