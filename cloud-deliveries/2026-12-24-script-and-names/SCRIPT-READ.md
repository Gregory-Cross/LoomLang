# The compile script, read

My ten cases, committed before I opened the patches: [before/TEN.md](before/TEN.md). Each has one or more trials with the answer due written beside it: [checks/attack.py](checks/attack.py), 31 trials. SOURCE unless marked.

## 1. The ten cases

| | Case | The patch as delivered | Now |
|---|---|---|---|
| 1 | an older program is run | never: the folder must be new. But a compiler that says "well" and makes nothing gave a Python traceback | `NOT COMPILED`, in words |
| 2 | no stack report | turned down, also `/bin/true` and tcc | same |
| 3 | a report of another shape | turned down (`dynamic`; functions renamed by `-O2`) | same |
| 4 | short writes | right, see 2 | same |
| 5 | both sides write nothing | `BROKEN OFF` | same |
| 6 | a right record, then exit 3, a crash, or a word on standard error | `BROKEN OFF` | same |
| 7 | the compiler's name: missing, empty, a folder, a text file, `gcc -O2`, blanks in every path | a plain sentence, or it works | same |
| | **`--cc ./my-gcc`** | **was found, and then not found**: it is called in the new folder | works |
| 8 | the stack limit | see 3 | same |
| 9 | 32 bits; `char` unsigned | doesn't compile; `SAME` | same |
| 10 | **another kind of processor** | **"gcc 13", as if it had been tried** | "never tried on this kind of machine, only on x86-64" |
| | the verdict's words | "SAME: 9187 bytes agree" | "…, for this one start and this one compiler" |

**No false `SAME`** was found, in the patch or after it. [checks/false_same.py](checks/false_same.py) gives the script's reader 1,500 drawn pairs of records, broken in seven ways, with drawn exits and errors, and judges the whole bytes itself: 0 differ. It noticed two of three planted faults. The third, taking a guard's name from a later line, only the script's own test sees.

## 2. The new header

Right in each case that was asked for: 411 played-out sequences of `write`, 0 wrong; the old header, 99 wrong ([short.txt](results/short.txt)).

| | What it does |
|---|---|
| interrupted before a byte | tries again |
| a part written | goes on behind it, no byte twice |
| full disk, closed pipe, also after a part | says no, with the count of what went out. The program ends with exit 3: `BROKEN OFF` |
| a write of 0 bytes that names no error | stops with a count that is too small, which the runtime takes for a broken stream: no endless loop |

With a real program, stopped and sent on 40 times while it waits for its reader ([ctrl-z.txt](results/ctrl-z.txt)): old header, 10 of 10 runs broken; new, 10 of 10 whole. Lines below 4,096 bytes never show the fault, since Linux writes them whole into a pipe.

## 3. The stack limit

It is raised, to 2 MiB, for the script and the programs that it starts. **The visitor's shell stays as it was** (SEEN: 512 before and after). It is raised only if it is lower, never lowered. If the system doesn't allow 2 MiB the script says so and stops before it compiles.

## 4. The rest, line by line

- `frames`: clang leaves out 8 bytes for the return address; on another kind of processor that number may be another (INFERENCE). There the script now says "never tried", and the room to spare is 1 MiB.
- A function that nothing calls counts as 1 byte. Right: the bundle counts only what `root` can reach.
- `guarded`: `DIFFERENT` becomes `BROKEN OFF: no room for more` only if the first line that differs carries the compiled program's own guard, and the evaluator's doesn't. It can't make a `SAME`. A wrong number in that same line would be called "broken off"; that is said nowhere, and harmless.
- Not taken: `optional/3-no-assignment-member.patch`. It helps only pcc, which the script turns down.

## 5. The sentence for the page

**Not true as it stood:** "the evaluator's record *or refusal, byte for byte*". When both refuse, nothing is compared, as the script itself says. It was also one sentence of more than 70 words. Now it is a short passage with numbers that add up: 843 starts = 124 not compiled + 650 the same + 66 refused + 3 broken off.

- I ran all 843 again with gcc 13 and clang 18, and every twelfth with gcc 9, 14, clang 14, 20; my own comparison beside the script's agreed each time ([whole-set.txt](results/whole-set.txt)). That was before my mends, which don't touch the comparison; after them every 24th start with all six ([final-24th.txt](results/final-24th.txt)). For the other four the whole numbers are the author's.
- A subagent that saw only the page answered right: what `SAME` says of the compiler, of the program and of another input; and an untried version. The numbers didn't add up for it; I mended them after that. It wasn't asked again.
