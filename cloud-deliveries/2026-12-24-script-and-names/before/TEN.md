# Ten ways to a wrong belief, written before the patches were opened

PROPOSED, a list to try. Known then: the script of series patch 10, the file names of the delivery, the task's own words. Not known: the two patches.

| | Between program, compiler and visitor | What the script must do |
|---|---|---|
| 1 | The compiler fails, or fails only the second time, and an **older program** is still in the folder: that one is run | never run what this command didn't make |
| 2 | The compiler takes a flag it doesn't know with a warning and exit 0 (`-fstack-usage`): **no stack report, or an old one**, or one for another function | say so, compile nothing further |
| 3 | Its stack report is of **another shape**, or says `dynamic`: a frame counted too small, so too many calls let in, and the program runs over its stack | end as broken off; never a verdict on the program |
| 4 | **A short write** (interrupted, disk full, pipe closed, 0 bytes) is taken for a whole one: bytes lost or written twice, exit 0 | the record can't be whole; not SAME |
| 5 | **Both sides write nothing**, or both write the same wrong thing: a compiler that does nothing, `/bin/true` as compiler, an evaluator given twice | not SAME |
| 6 | The compiler makes a program that **writes a right record and then fails** (exit 3, signal, words on standard error) | not SAME |
| 7 | The compiler's **name**: missing, a folder, a file that can't run, with a blank, beginning with `-`, relative to a folder that the script leaves | a plain sentence before anything is made, or it works |
| 8 | **The stack limit**: raised for the child only? If the hard limit is lower, does the start go on with less, and does the visitor's shell stay as it was? | child only; a limit that can't be had is said |
| 9 | A compiler for **another machine or width** (32 bits, `long` of 4 bytes, other order of bytes, `char` unsigned) | the C text refuses, or the record differs and it says DIFFERENT |
| 10 | The visitor reads **SAME as "this compiler is right"** or "my program is right"; or reads the exit of `script \| tail` | the words beside the verdict say one start, one input, one compiler |
