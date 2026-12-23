# Four examples where the limit matters

INFERENCE: every number was measured with the patched evaluator (`examples/examples.py`) or with the third evaluator, which has no limits (`examples/definitions.py`). For each row the program was also run with exactly the W, C and L shown, where it gives the same answer, and with L one smaller, where L refuses it at the event in the last column. Largest V and largest R need not fall on the same instant.

1. **A long loop with little alive.** `sum(n, s)` jumps to itself; each turn forms an answer of compare, a tuple that isn't read again, and two numbers. For n = 1000 it forms 32,399 digits and never has more than 73 alive, 12 of them the rooms. L = 73 says what this program needs; C = 32,399 doesn't.
2. **A deep recursion.** `sum(n) = n + sum(n − 1)` has the same answer and about n calls waiting. For n = 200 L must be 2,557, and nearly half of it is rooms. `down` forms nothing at all: C = 0, and still L must be 207 for 50 calls. Without rooms it would pay nothing.
3. **A shared tree.** t := (t, t), 300 times: 2³⁰⁰ leaves, 904 digits. Counted for each path it would be about 2³⁰². `copied tree` forms both halves anew: of depth 8 it has 1,024 digits alive, as many as the tree is large.
4. **A search.** All numbers of 8 digits, depth first. The search forms 4,959 digits and keeps only its path: L = 132, whether it finds the number or not.

The last program, `dead binding`, is the one that speaks against the chosen definition: each waiting call holds a tuple of 20 fields that is not needed again.

## What each program needs

| Program | Arguments | W | C | Largest V | Largest R | Smallest L | Result | One less is refused at |
|---|---|---:|---:|---:|---:|---:|---|---|
| loop | 10 | 1286 | 134 | 21 | 12 | 33 | 55 | sum.n12, visit 5 |
| loop | 100 | 19042 | 2279 | 41 | 12 | 53 | 5050 | sum.n12, visit 25 |
| loop | 1000 | 245850 | 32399 | 61 | 12 | 73 | 500500 | sum.n12, visit 312 |
| recursion | 10 | 1035 | 90 | 28 | 69 | 97 | 55 | sum.n1, visit 11 |
| recursion | 100 | 15371 | 1783 | 576 | 609 | 1185 | 5050 | sum.n1, visit 101 |
| recursion | 200 | 33673 | 4148 | 1348 | 1209 | 2557 | 20100 | sum.n1, visit 201 |
| recursion that forms nothing | 10 | 55 | 0 | 0 | 47 | 47 | 7 | down.n3, visit 10 |
| recursion that forms nothing | 50 | 255 | 0 | 0 | 207 | 207 | 7 | down.n3, visit 50 |
| shared tree | 10 | 701 | 81 | 34 | 11 | 45 | 2 | grow.n1, visit 11 |
| shared tree | 100 | 8816 | 1079 | 304 | 11 | 315 | 2 | grow.n1, visit 101 |
| shared tree | 300 | 28906 | 3695 | 904 | 11 | 915 | 2 | grow.n1, visit 301 |
| copied tree | 4 | 1364 | 143 | 63 | 33 | 89 | 2 | grow.n1, visit 31 |
| copied tree | 8 | 22759 | 2378 | 1024 | 57 | 1073 | 2 | grow.n1, visit 511 |
| search | 4, 11 | 2149 | 143 | 20 | 49 | 61 | option.1(11) | try.n1, visit 5 |
| search | 8, 200 | 47198 | 3838 | 62 | 85 | 132 | option.1(200) | try.n1, visit 264 |
| search | 8, 999 | 59383 | 4959 | 62 | 85 | 132 | option.0(⟨⟩) | try.n1, visit 264 |
| dead binding | 10 | 2241 | 378 | 291 | 256 | 544 | 200 | f.n1, visit 11 |
| dead binding | 100 | 31740 | 4378 | 3179 | 2326 | 5502 | 2000 | f.n1, visit 101 |

## The largest V under other definitions

The columns are S, R, A and E of DEFINITIONS.md, and S with shared parts counted each time.

| Program | Arguments | held to the end of the scope | held to the last read | until the activation ends | ever formed (C) | scope, counted per path |
|---|---|---:|---:|---:|---:|---:|
| loop | 10 | 21 | 18 | 23 | 134 | 39 |
| loop | 100 | 41 | 38 | 43 | 2279 | 79 |
| loop | 1000 | 61 | 58 | 63 | 32399 | 119 |
| recursion | 10 | 28 | 28 | 48 | 90 | 54 |
| recursion | 100 | 576 | 576 | 776 | 1783 | 1150 |
| recursion | 200 | 1348 | 1348 | 1748 | 4148 | 2694 |
| recursion that forms nothing | 10 | 0 | 0 | 0 | 0 | 0 |
| recursion that forms nothing | 50 | 0 | 0 | 0 | 0 | 0 |
| shared tree | 10 | 34 | 34 | 36 | 81 | 8189 |
| shared tree | 100 | 304 | 304 | 306 | 1079 | about 2^102 |
| shared tree | 300 | 904 | 904 | 906 | 3695 | about 2^302 |
| copied tree | 4 | 63 | 63 | 66 | 143 | 64 |
| copied tree | 8 | 1024 | 1023 | 1034 | 2378 | 1036 |
| search | 4, 11 | 20 | 17 | 26 | 143 | 35 |
| search | 8, 200 | 62 | 58 | 76 | 3838 | 114 |
| search | 8, 999 | 62 | 58 | 76 | 4959 | 114 |
| dead binding | 10 | 291 | 73 | 311 | 378 | 852 |
| dead binding | 100 | 3179 | 523 | 3379 | 4378 | 15248 |
