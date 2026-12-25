# A certificate for the least solution of x² − d·y² = 1

`pell.0(⟨⟩)` means: the x and y of the question are the least positive whole numbers with x² − d·y² = 1. d isn't a square. The word `plus` in the question stands for the + in front of the 1; there is no other choice here.

The certificate has the whole part of √d (`a0`) and one full period of the continued fraction of √d (`period`). A row [m, q, a] of the period stands for (m + √d)/q, and a is the whole part of that number. For d = 13, `a0` is 3 and the period is [3, 4, 1], [1, 3, 1], [2, 3, 1], [1, 4, 1], [3, 1, 6]. Give the period once, also when it has an odd number of rows. The program checks the period and computes from it a pair p, q. If the number of rows is even, this pair is the solution. If it is odd, p² − d·q² is −1, and the program takes 2p² + 1 and 2pq instead: for d = 13 it gets 18 and 5, and from them 649 and 180. By a theorem on continued fractions, which the program doesn't check, this is the least solution. So it checks more than whether x and y solve the equation.

For d = 2 the least solution is (3, 2), since 9 − 8 = 1. The second input claims (17, 12). That solves the equation too, 289 − 288 = 1, but it isn't the least, so it is rejected: `truth.0(⟨⟩)` is the no. It only says that these numbers with this certificate didn't pass.

Try x = 4 with y = 2 in the first input: not shown, since 16 − 8 isn't 1.

**The same check on edition 4.** Edition 3 can't multiply, so this program builds each product out of additions. [edition-4](edition-4/program.json) is the same program with the product as a single step. A fair comparison needs a good program for edition 3 as well: [edition-3-faster](edition-3-faster/program.json), by another author, makes the same checks with a shorter way to multiply. All three give the same answers. *Work* pays for effort, *construction* for new values:

| Question | This program | Edition 3, faster | Edition 4 |
|---|---|---|---|
| d = 2, the first input | 5445 work, 433 construction | 4453 work, 303 construction | 2355 work, 140 construction |
| d = 109, where x has 15 digits ([d-109.json](d-109.json)) | 145305 work, 15316 construction | 104658 work, 9926 construction | 31877 work, 2520 construction |

A still better program for edition 3 may exist. For the row d = 109 add `--input examples/10-pell-least-solution/d-109.json` to the commands below. For the program of edition 4 it is [proved](../../reference/lean/E4-shelf/README.md) that a yes means what stands above, if it is run by the written rules. The faster one was tested against this one, not proved.

| Input | Ending | Paid |
|---|---|---|
| [input-1.json](input-1.json) | `Result: pell.0(⟨⟩)` | 5445 work and 433 construction |
| [input-2.json](input-2.json) | `Result: truth.0(⟨⟩)` | 5401 work and 429 construction |

```sh
python3 examples/run.py 10-pell-least-solution
python3 examples/run.py 10-pell-least-solution/edition-3-faster
python3 examples/run.py 10-pell-least-solution/edition-4
```

Back to [the shelf](../README.md).
