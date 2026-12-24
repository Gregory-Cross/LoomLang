# The 11 sentences about C

SOURCE for the clauses: ISO/IEC 9899:2011 (the recipe compiles with `-std=c11`), cited from memory by number; I had no copy of the standard here to look them up. What stands behind a sentence is INFERENCE.

| Sentence | The clauses | What it rests on besides |
|---|---|---|
| `c_body` | 6.5.2.2 p4, p10 (a call, its arguments first); 6.9.1 p10 f. (the body runs); 6.8 p3 (statements in sequence); 6.7.9 p10, p19, p21 (`{0}` and `{.cells=frame}` empty every other member; a null pointer needs no particular bits); 6.2.4 p6 (frame and `f` live until the block ends) | `a1_root` is called once |
| `c_orStop` | 6.8.4.1 p2 (`if` compares with 0); 6.5.3.3 p5 (`!`); 6.5.2.2 p7 (the number is converted to `size_t`, by the prototype); 6.8.6.1 p2 (`goto`); 6.8.1 (a label changes nothing) | the function gives 0 or 1: its type is `_Bool`, 6.3.1.2 |
| `c_orInvalid` | the same, and 6.8.6.4 p2 f. (`return` ends the function with the value) | |
| `c_projectOrStop` | the same, and 6.5.14 p4 (`\|\|` looks at the right side only if the left is 0); 6.5.2.3 p4 (`->`); 6.3.2.3 p3 f. (a set pointer is unequal to 0) | `resource` is set only to addresses of texts |
| `c_return` | 6.8.6.4 | |
| `c_ifFault` | 6.8.4.1 p2, 6.3.2.3 | |
| `c_sweep_end`, `c_sweep` | 6.8.5 p4, 6.8.5.3 p1 (`for`); 6.5.2.4 p2 f. (`i--` gives the old value, and has counted down before the body reads i: the condition is a full expression, 6.8 p4); 6.2.5 p9 (after the last round i goes from 0 to SIZE_MAX, which is defined for unsigned numbers) | the number fits `size_t` |
| `c_abandon` | 6.8.3 p2 (an expression as a statement) | |
| `c_ifShort` | as `c_projectOrStop`; 7.20.3 (`SIZE_MAX`) | |
| `c_returnProject` | 6.5.15 p4 (`?:` evaluates one side) | |

## Does our way of compiling keep it?

SOURCE: the recipe is `-std=c11 -O0 -fno-inline -fno-lto -Wall -Wextra -Werror` (`development/c_forms.py`). No flag in it relaxes the standard. INFERENCE: with `-O0` the compiler makes no use of undefined behaviour in these lines, and I found none in them.

**Run:** [lines.c](tools/lines.c) stands in the place of the runtime and gives scripted answers, so that every way through a body can be gone, also those that no run takes: each call can be true, false, or false with a fault, a transport stop or a resource. The order of the calls, their arguments, the empty frame at the start and the status are compared with what the 11 sentences say.

| | `sum` | `nested` | `deep` | different |
|---|---:|---:|---:|---:|
| gcc 13.3 `-O0`, gcc 13.3 `-O2`, clang 18.1 `-O0`, clang 18.1 `-O2`, each | 381 ways | 1,117 | 2,941 | 0 |

With a loop that stops before 0 (`--i>0`), 153 of the 381 ways of `sum` differ ([log](logs/lines.txt)). So for these three texts the 11 sentences hold on every way for any runtime that gives the same answers. NOT RUN: the pinned GCC 16.2 for Windows.

## Three things beside the 11

1. `__attribute__((noinline))` is an extension that the standard allows (4 p6). `A1_GUARD` leaves nothing behind in production.
2. When `root` has returned, its frame is gone. A ticket that is still full then holds an address into it, whose value is indeterminate (6.2.4 p2). SOURCE: `close_run` doesn't read `holder`, so nothing goes wrong; whoever adds a check of holders to `close_run` makes it wrong. This also means that what the theorem's `Memory` says of the cells ends with `root`.
3. The runtime takes blocks from `calloc` and reads pointers in them as null. The standard doesn't promise that (the footnote to 7.22.3.2); every machine that we name does it.
