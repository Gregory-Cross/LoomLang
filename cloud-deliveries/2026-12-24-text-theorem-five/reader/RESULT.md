# Ten texts against textcheck3

Tests only; no .lean file was opened. GCC, flags of the edition (`-std=c11 -O0 -Wall -Wextra -Werror`), Linux. Scripts: `make.py` (writes the ten), `run.py`, `ten.py` (runs, log `run.log`), `probe*.py` and `try1.py` (logs of the same names), `fuzz.py` (`fuzz.log`), `reports.py` (`reports.log`), `wrap.py`. Files: `wrong-N.c.txt`, `right-N.c.txt`. All ten compile. A run compares exit, standard output and message.

| file | of | what | run that shows it | textcheck3 |
|---|---|---|---|---|
| wrong-1 | sum | digest in `program` is that of the same program with literal one=2 (the emitter's own text for that start) | any start: exit 0 with 184273 bytes -> exit 2, 0 bytes, "image or offer"; 13 of 13 differ | **accepted** |
| wrong-2 | sum | ticket table 123 for 508, in both places | input 62, grant 10^7/10^6: result 1953 -> exit 2, "ticket table"; 11 smaller starts the same | read, but another program's |
| wrong-3 | turns | row odd.j3 reads cell 0 (n) instead of 1 (acc), only in the inner second branch | as it is: result (33,9) -> (17,9), exit 0 both; inputs 2 and 3 the same | read, but another program's |
| wrong-4 | shared | `first[6]` is 6 for 1, so the second copy of d.a counts by itself | as it is: visit 2 -> 1 in the record, same length, result and exit; stop at d.a 2 is never met | read, but another program's |
| wrong-5 | walk | `a1_step(r,&f,014)`: octal, so row 12, not 14 | input (4,7): result 11 -> exit 2, "empty read source walk.t6"; input () the same | not read |
| right-1 | turns | bodies in the other order, `written[]` permuted, all four tables larger | 11 starts, 0 differ | accepted |
| right-2 | sum | blanks, a comment, operand arrays renamed, profile as plain letters | 13 starts, 0 differ | not read |
| right-3 | walk | sweep loop counts up with `12u-i`, `pass` without the spare cell, `(cell){0}` | 11 starts, 0 differ | not read |
| right-4 | branch | releases of the last tuple's and the first sum's operands in the other order | 11 starts, 0 differ | read, but another program's |
| right-5 | loop | `while(true)`/`continue`/`break` for `goto body` | 11 starts, 0 differ | not read |

Starts of the right ones: several inputs, tight W and C, and at least two scheduled stops each.

## Task 3: reports on the unchanged text of sum (`reports.log`)

All start with `{"batch":"T","kind":"pre-entry","observer":...,"report":{"category":...,"cause":...`; the first 200 bytes are in the log.

| start | exit | bytes | cause |
|---|---|---|---|
| selection ["sum","nosuch",1], observer linked-exact | 0 | 291 | unknown-occurrence |
| grant without W (also without C, or empty) | 0 | 274 | missing-required-grant |
| offered ["zz"] | 0 | 284 | unadmitted-handle |

With observer ordinary the unknown selection isn't looked at: the full run, 184273 bytes. Two grounds at once: exit 2, no report.

## Found by the way

1. The digest isn't compared: any string of letters and digits that I tried passes, also `""`. The offer's digest is compared by the runtime, so such an image refuses every start.
2. Table numbers have no upper bound: 2^64+1 and 10^30 are accepted. With -Werror GCC refuses them. 40000000 tickets runs the same. Without -Werror 2^64+1 compiles and the unchanged start of sum ends with exit 2, "ticket table" (`wrap.log`).
3. `probe.py`, `fuzz.py`: 55092 changes at one place in sum, turns, shared, ways, entry (tokens, blanks, lines): 10 accepted, all in the digest. By hand accepted: larger tables (each with both numbers changed), order of bodies, order of `written[]`.
4. Documents (`probe2.py`, `probe3.py`), with sum's text: accepted though the emitter refuses the document: profile a2-pair; a site that nothing reaches. Also accepted: a pool without the literal "zero"; scope "other" with export "c" (the emitter NOT RUN on these two).

NOT RUN: clang; the development build; Windows; the fuzz on the other nine examples; whether an a2-pair or other unusual start could be run with sum's image.
