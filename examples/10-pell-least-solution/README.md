# A certificate for the least solution of x² − d·y² = 1

`pell.0(⟨⟩)` means: the x and y of the question are the least positive whole numbers with x² − d·y² = 1. d isn't a square. The word `plus` in the question stands for the + in front of the 1; there is no other choice here.

The certificate has the whole part of √d (`a0`) and one full period of the continued fraction of √d (`period`). A row [m, q, a] of the period stands for (m + √d)/q, and a is the whole part of that number. For d = 13, `a0` is 3 and the period is [3, 4, 1], [1, 3, 1], [2, 3, 1], [1, 4, 1], [3, 1, 6]. Give the period once, also when it has an odd number of rows. The program checks the period and computes from it a pair p, q. If the number of rows is even, this pair is the solution. If it is odd, p² − d·q² is −1, and the program takes 2p² + 1 and 2pq instead: for d = 13 it gets 18 and 5, and from them 649 and 180. By a theorem on continued fractions, which the program doesn't check, this is the least solution. So it checks more than whether x and y solve the equation.

For d = 2 the least solution is (3, 2), since 9 − 8 = 1. The second input claims (17, 12). That solves the equation too, 289 − 288 = 1, but it isn't the least, so it is rejected.

Try x = 4 with y = 2: not shown, since 16 − 8 isn't 1.

| Input | Ending | Paid |
|---|---|---|
| [input-1.json](input-1.json) | `Result: pell.0(⟨⟩)` | 5445 work and 433 construction |
| [input-2.json](input-2.json) | `Result: truth.0(⟨⟩)` | 5401 work and 429 construction |

```sh
python3 examples/run.py 10-pell-least-solution
```

Back to [the shelf](../README.md).
