# Compile a program on Linux

**What this doesn't show.** The program is built by your own gcc or clang as a trial. For the Windows build, its machine code, its stack and the way it is started must be checked. Here nobody has done that. Equal records speak of one start on one machine. They don't show that the compiler is correct, and nothing is accepted by them.

You need the evaluator from [page 1](RUN.md#the-reference-evaluator-on-linux) and the start document of a program that you trust. In the folder `LoomLang`:

```sh
python3 compiler/linux-compile.py docs/start/sum-4.json ../sum-4 --evaluator ../loom-linux/evaluator
```

**Which compiler?** gcc, if you say nothing; clang with `--cc clang`, a certain version with `--cc clang-18`. Six were tried on the 895 starts of edition 4's test set: gcc 9, 13 and 14, clang 14, 18 and 20, all on Ubuntu 24.04 with an x86-64 processor. Each turned down the same 127 of them (`NOT COMPILED`) and compiled the other 768. Of these, 699 gave the evaluator's record, byte for byte; 66 were refused before the run, by the evaluator too (one of them only for the longer report `linked-exact`); 3 broke off at a limit of the build. None gave another answer. That speaks of these starts, not of yours. With another version, or on another kind of processor, the script says that nobody has tried it, and goes on. A compiler that doesn't report how much stack a function takes, such as tcc, is turned down.

It writes the C text and the program into the new folder `sum-4`, runs the program beside the evaluator and compares the two [records](RECORD.md) as they are written. It keeps neither. Each side may use up to 4 GB of memory, and the comparison may run for ten minutes.

| It says | It means |
|---|---|
| `SAME` | both ran to an end that the record names, and all bytes are equal. The end can be a result, a failure, a stop because the allowance ran out or because the start orders one, or a refusal before the run |
| `DIFFERENT` | a byte differs, or one side ended early as if all were well, or only one side refused the document |
| `BROKEN OFF` | one side gave no answer, for example at a limit of the build. But for a guard, what it wrote agrees so far, and that is all. `no room for more, stack guard`: too many calls were open at once, and how many fit depends on your compiler. Then the last line differs, and the lines before it agree |
| `CUT OFF` | your `--seconds` are over (600 if you say nothing) |
| `BOTH REFUSED` | neither ran, so nothing was compared |
| `NOT COMPILED` | the compiler doesn't take this start. The start may still be right: rules that may not fit are an example |

Only `SAME` ends with exit code 0.

For a program of [the shelf](../../examples/README.md), let `python3 examples/run.py NAME --prepare --records ../starts` write the start documents.

Compiling takes one to two seconds. It pays for long runs: a record of 6.5 GB took the evaluator about 150 seconds and the compiled program about 35.
