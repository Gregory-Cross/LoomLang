# One C text, several compilers

**gcc and clang agree with the evaluator, byte for byte. I found no fault in the C text or the runtime.** Three repairs belong to `linux-compile.py`, which knew only gcc at `-O0`. Everything ran on one machine: Ubuntu 24.04, x86-64.

## Verdicts

| | Part | Verdict |
|---|---|---|
| 1 | What the text supposes | The C uses what C11 guarantees, and what it takes from the machine is mostly guarded. Two suppositions about **Linux** can end a healthy run, below ([READING.md](READING.md)) |
| 2 | Compilers | gcc 9, 13, 14; clang 14, 18, 20; tcc 0.9.27; pcc 1.2.0; chibicc |
| 3 | Records | **SAME for gcc, clang, tcc and chibicc**, also ending, exit and standard error. pcc differs, by its own fault |
| 4 | Measured frames | gcc exact, **clang 8 bytes too small for each function**, tcc gives none. No run crashed by it: the room to spare is 1 MiB |
| 5 | Warnings | none matters |
| 6 | Differences | one fault of pcc; one start on which gcc and clang rightly differ |
| 7 | Time | `-O2` isn't worth having |
| 8 | Page | sentence and patches ready, not reviewed by anybody else |

## The table

883 starts: 0634's forty and all 843 of edition 4's set. 124 give no C text and 5 have a frame of 4,000 bytes or more, which the bundle refuses. The other 754 were run for both observers, so each row has 1,508 runs.

| Compiler and level | same record | both refuse | broken off | different | not finished |
|---|---|---|---|---|---|
| gcc 9, 13, 14, each at `-O0`, `-O2`, `-O3` (9 rows) | 1,371 | 131 | 6 | 0 | 0 |
| clang 14, 18, 20, each at `-O0`, `-O2`, `-O3` (9 rows) | 1,371 | 131 | 6 | 0 | 0 |
| gcc 13 `-O1`; gcc 13 and clang 18 with a plain `-O2` (3 rows) | 1,371 | 131 | 6 | 0 | 0 |
| tcc, which has no levels | 1,371 | 131 | 6 | 0 | 0 |
| chibicc, which has no levels | 1,371 | 131 | 6 | 0 | 0 |
| pcc `-O0`, fewer starts compiled | 1,193 | 131 | 6 | **136** | 0 |
| pcc `-O1`, fewer starts compiled | 1,287 | 131 | 6 | **54** | 0 |

SOURCE: [counts.tsv](results/counts.tsv), and every run in `results/runs.jsonl.xz`.

- **Broken off** is the same three starts everywhere (`far-shl-*`, two observers each): the build says `loom limit: quote capacity`, exit 3. That is a limit of the build. What was written agrees.
- **The answers** are the evaluator's, made anew here. They agree with all 1,686 rows of `expected.tsv` and with 0634's forty.
- **No undefined behaviour seen:** gcc's address and undefined-behaviour sanitizers and clang's memory sanitizer were silent on the forty and the small set (748 runs that ended as the evaluator, each).
- **Levels with other names:** at `-O2` and `-O3` gcc renames functions, so `linux-compile.py` couldn't take the frames of 76 of 759 programs. My tool reads the renamed ones too.
- pcc and chibicc needed small helps against this system's headers; they stand in [matrix.py](tools/matrix.py).

## The sentence

> **Seen to work:** gcc 9, 13 and 14 and clang 14, 18 and 20 (Ubuntu 24.04, x86-64) gave the evaluator's record or refusal, byte for byte, on every start of edition 4's test set that could be compiled, except three that break off at a limit of the build; choose with `--cc clang-18`, and note that the script names a version that nobody tried but goes on, and refuses a compiler that doesn't report its stack use, such as tcc.

All six compilers also went through the patched script itself with all 883 starts: one verdict per start, the same from all six ([through.txt](results/through.txt)).

## 1. Suppositions

The reading was done before 0634's list was opened.

| Supposition | Can it bite? |
|---|---|
| **`write` takes a whole block or fails** | **Yes, SEEN.** Ctrl-Z and `fg` in a long run: Linux writes a part, the runtime takes that for a broken stream, exit 3. Mended |
| **The stack is at least 2 MiB** | **Yes, SEEN.** With `ulimit -s 512` a deep run crashes (signal 11). Mended |
| Every printed function is in the compiler's report | Yes: clang leaves out those that nothing calls, at `-O0` too. 9 programs weren't compiled. Mended |
| How many calls may be open comes from the compiler's frames | Yes, by design; part 6 |
| `size_t` has 64 bits; a block has at most 88 bytes | Guarded: it wouldn't compile |
| `int` has at most 32 bits (`a4_nat.c:304`) | Not guarded and silent, but no usual machine breaks it |
| Order of evaluation, padding, aliasing, signed overflow, bytes never set | Nothing found that leans on them |

**Against 0634's list:** it agrees on number sizes, structures, evaluation order and provisional stack numbers. It has one that my reading lacked: a byte has 8 bits (`a1_nat.c`). It lacks short writes, the stack limit, functions left out, and the size of `int`.

**The options of our own way.** The sources give no reason for the choice, so these are INFERENCE unless a place is named:

| Option | Why |
|---|---|
| `-std=c11` | `_Static_assert` and named initialisers |
| `-O0` | keeps the machine code close to the printed text, for the check of the Windows image (SOURCE: `calls.py:1369`). The records don't need it |
| `-fno-inline` | keeps each function and its frame. The text says `noinline` too |
| `-fno-lto` | a frame measured before linking must still hold after it. With `-flto` neither gcc nor clang writes a report, so the script refuses |
| `-Wall -Wextra -Werror` | stops at any warning; a future compiler with a new one gives NOT COMPILED |

## 4. Frames

SOURCE: [frames.txt](results/frames.txt), [stack-deep.txt](results/stack-deep.txt).

- **Against the machine code,** 759 programs for each compiler and level: gcc's number is right for every function reported. clang's is always 8 less: it leaves out the return address.
- **Against the running program:** gdb saw the same sizes, with 522 calls open.
- **Does the total hold?** A run with that depth needs 984 to 1,016 KiB of stack; the bundle reckons with 1,018 to 1,020 and keeps 1 MiB more. clang's missing bytes would add up to about 27 KB in the deepest case of the set.
- tcc's and chibicc's frames were read from the code by my tool.

## 5. Warnings

Strict options, gcc and clang, three programs ([warnings.txt](results/warnings.txt)). `-Wall -Wextra -Wpedantic` says nothing.

| Warning | Verdict |
|---|---|
| `-Wconversion`, a count of faults from `size_t` to `unsigned` | harmless below four thousand million faults |
| `-Wsign-conversion`, `int` to an enumeration | harmless, small numbers |
| `-Wcast-qual`, one `const` taken away | allowed, the object isn't constant |
| `-Wlogical-op`, two equal sides of an "or" | from a macro that is 0 in later editions |
| `-Wshadow`, `-Wcomma` | names and style |
| `-Wunreachable-code`, `-Wunreachable-code-return` | macros and stand-in headers |
| `-Wswitch-default`, `-Wmissing-variable-declarations`, `-Wunused-macros` | style |
| `-Wdeclaration-after-statement`, `-Wdisabled-macro-expansion`, `-Wused-but-marked-unused` | noise |

## 6. Where something differs

1. **pcc: the text is right, pcc is wrong.** `a4_event.h:212` and `:213` read a member of an assigned structure, `(e->shift=f(..)).width`. pcc gives a wrong number, so `shl` and `shr` go wrong. Smallest program: [pcc-struct.c](smallest/pcc-struct.c), which must print `7 7`. With each line split in two, all 136 and all 54 differences are gone ([optional patch](patches/optional/3-no-assignment-member.patch)). I wouldn't take it: the script refuses pcc anyway. pcc also puts a stray byte into some files before compiling them, so 10 and 15 starts didn't compile.
2. **gcc and clang: both are right.** [One start](smallest/deep-70-533.json) needs 535 open calls. gcc has room for 536 and gives the result; clang has room for 531 and stops with `stack guard`. The edition calls such a run incomplete. The script used to say DIFFERENT; it now says `BROKEN OFF: no room for more, stack guard`.

## 7. Time

Processor seconds for a run, the least of three; the record goes to a reader. SOURCE: [times.jsonl](results/times.jsonl).

| Run | evaluator | gcc 13 `-O0` | `-O1` | `-O2` | `-O3` | clang 18 `-O0` | `-O2` | tcc |
|---|---|---|---|---|---|---|---|---|
| sum-2000 | 2.44 | 0.82 | 0.76 | 0.75 | 0.72 | 0.85 | 0.72 | 0.90 |
| equal-2000 | 3.28 | 0.99 | 0.94 | 0.90 | 0.89 | 1.06 | 0.92 | 1.07 |
| 520 calls deep | 3.24 | 1.05 | 0.90 | 0.84 | 0.81 | 1.17 | 0.90 | 1.13 |
| 400 squarings, 600 bits | 35.25 | 0.23 | 0.19 | 0.18 | 0.18 | 0.23 | 0.20 | 0.27 |
| factorial of 900 | 5.14 | 0.56 | 0.42 | 0.42 | 0.44 | 0.62 | 0.46 | 0.66 |
| **compiling, seconds** | – | 0.7–1.0 | 1.5–1.9 | 2.2–2.9 | 2.5–3.1 | 0.5–0.6 | 1.7–2.2 | 0.05–0.09 |

**Keep `-O0`.** `-O2` saves at most 0.2 s on these runs and costs 1.5 to 2 s more to compile. It would pay from records of roughly a gigabyte on (INFERENCE). At risk would be the frame report: gcc renames functions there, and the script then refuses rather than guesses.

## The patches

In this order, on the base of the card:

1. [1-linux-compile.patch](patches/1-linux-compile.patch): `--cc`, clang's 8 bytes, functions left out, the stack limit, the words for `stack guard`, and a small header `compiler/linux/windows.h` that goes on after a short write. The header is new because the old one lies in edition 3's frozen test set.
2. `owner/g-compiling-for-visitors.patch` of the delivery `after-the-freeze`, which makes the page.
3. [2-page.patch](patches/2-page.patch): the sentence, and what `stack guard` means.

They apply cleanly, and all tests pass ([output](results/linux_compile_test.txt)). 12 planted faults: all seen ([faults.txt](results/faults.txt)). One wasn't at first, so I sharpened its test.

## Still open

1. **Somebody else must read patches 1 and 2.** They are my own lines.
2. **The owner:** the page needs the owner's yes, as patch g does.
3. **The short write is mended for `linux-compile.py` alone.** Edition 3's own runner still uses the frozen header, so Ctrl-Z can end a run there.
4. **5 starts of 883 (one stands in both groups) aren't compiled only because a frame has 4,000 bytes or more.** That limit is for the stack probe of Windows; whether Linux needs it is a question for whoever owns the bundle.
5. **`int` in `a4_nat.c:304`:** a `_Static_assert` would close it. PROPOSED, no patch.

## NOT RUN

Windows and the pinned compiler; ARM, 32 bits, macOS, another C library than glibc; gcc 10 to 12, clang 15 to 17 and 19 (offered by Ubuntu, not taken); CompCert and lcc (not found in the package source); programs built with link-time optimization; `check_pins.py`; pcc in the deep runs (its preprocessor failed on all of them).

Lessons: ask each compiler for the number and also read it from the machine code: only the second showed that clang leaves out the return address. And a harness should name "broken off" and "different" apart from the start, or limits of the build look like faults of a compiler.
New ideas: PROPOSED (1) tcc compiles a program in under 0.1 s: for many small starts, a test runner could use it if it read the frames from the code (kept tests on Linux); (2) run the three sanitizers over the small set after each change of the runtime, about 2.5 minutes (development tests); (3) let the script take the number of open calls as an option, so two compilers can be compared at any depth (linux-compile.py).
