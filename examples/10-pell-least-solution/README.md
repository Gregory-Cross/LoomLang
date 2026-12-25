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

## How much to allow

This is for the program of edition 4 only. The script works it out before the run:

```sh
python3 examples/run.py 10-pell-least-solution/edition-4 --cap
```

By hand: *digits* are always binary digits, and 0 has one. Let B be the digits of the largest of 4, d, a0, the number of rows and all numbers in the rows. Let M₁ = a0 + 1, M₂ = M₁ · (a + 1) with a the last number of row 1, M₃ = M₂ · (a + 1) with a that of row 2, and so on, one M for each row; the last number of the last row isn't used. Without any row, take 1 for the last M. Each line of the table has two widths, s and w, and q is the digits of 4w + 4:

| | s | w | Work | Construction |
|---|---|---|---|---|
| the start, once | B + 1 | the larger of 2B + 2 and the digits of the larger of x and y | 2sw + 10s + 105w + 100q + 195 | 2s + 6w + 42 |
| each row, with its own M | B | the larger of 2B + 2 and the digits of M | 7sw + 35s + 167w + 172q + 227 | 7s + 18w + 50 |
| the end, once | the digits of the last M | the larger of 2s + 2, with the s of this line, and the w of the start | 4sw + 20s + 64w + 72q + 79 | 4s + 7w + 19 |

Add the lines up, and 1 work for entering. That much is always enough, and no run pays more.

It holds for right evidence and for wrong, if every row has three numbers. That is [proved](../../reference/lean/E4-shelf/README.md) (`PellCap.capped`), for runs that nobody interrupts, by the written rules of edition 4. It says that the run ends with an answer, not that the answer is yes. It says nothing about seconds, memory or the length of the record, nor whether the evaluator follows the rules. If a row has more or fewer than three numbers, nothing is proved about the price.

For d = 2 there is one row, B = 3 and M₁ = 2. The start has the widths 4 and 8, the row 3 and 8, the end 2 and 8, and q = 6 each time. The three lines give 1739, 2868 and 1127 work, with the 1 for entering 5735, and 98, 215 and 83 construction, 396 in all. The run pays 2355 and 140. For d = 109 the cap is 107563 and 7678, about three times what the run pays.

Back to [the shelf](../README.md).
