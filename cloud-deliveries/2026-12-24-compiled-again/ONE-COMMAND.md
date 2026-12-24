# One command for a visitor on Linux

PROPOSED, a plan. Nothing here is built.

```sh
python3 compiler/linux-compile.py START.json ../my-program          # makes the program and says how to run it
python3 compiler/linux-compile.py START.json ../my-program --run    # and runs it: result, price, where the record is
```

Everything that it needs is in the tree and worked here at the first try: `a1_bundle.py`, `a1_emit.prepare`, the stand-ins for `windows.h` and `io.h`. What is missing is the order in which to call them.

| File | What | Size |
|---|---|---:|
| `compiler/linux-compile.py`, new | 1. emit for sizing; 2. compile `program.c` with `-fstack-usage` and read the frames; 3. `a1_bundle.finish` with them, so that the program gets its own number of open calls in place of 64; 4. gcc with the flags of `c_forms.py` and `-isystem` on the stand-ins; 5. with `--run`: write the offer, give the program its ready pipe and its live channel, keep the record, check that the blocks close, and print the words of `linux-quickstart.py run` | 90 lines |
| `docs/start/RUN.md` | a section "Compile it": the two lines above, what comes out, how much faster (the sentence of the report), and that this isn't the pinned build | 15 lines |
| `README.md`, the row *Compiler* | "It can't be built from a clone" becomes: the Windows build can't; on Linux one start at a time can be compiled as a trial | 2 lines |
| `compiler/m2/development/a4_real.json` and `.py`, new | the three starts of [kept/](kept), run through the new command, so that the command has a test | 25 lines and 60 KB |

**Price:** about 130 lines, one reviewer, no change to the runtime, the emitter or anything sealed. The stand-ins stay where they are: edition 3's set is sealed with them, and the command points there. A second place for them would need a test that both are equal.

**One build, many inputs.** SOURCE, tried: the image built for the 50-digit prime certifies the 100-digit one, and the image for "primes below 1000" counts those below 30, each with the evaluator's record. The image binds the program, its literals and the labels of the admissions, not the input. So an option `--input OTHER-START.json` costs five lines, and the second of compiling is paid once. If the labels differ, the image refuses ("image or offer", exit 2); the shelf's `run.py` puts a digest of the input into the program's name, so its starts need a build each.

**What it must not say:** "conformant", or that the compiled program is accepted. It is a trial build with whatever gcc the visitor has.

**Without it, for no price:** the five shell lines in [FROM-THE-PAGES.md](FROM-THE-PAGES.md) work today and could stand on a page. They lack step 3, so a program with more than 64 open calls stops for its stack.

**A decision for the owner:** whether visitors should be able to compile at all before edition 4 is frozen. The command works for edition 3 in the same way, so the page could begin with that.
