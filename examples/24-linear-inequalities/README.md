# Linear inequalities: a solution, a proof that there is none, or a best value

You want at least 2000 kcal, 60 g of protein and 1000 mg of calcium from bread, lentils and milk, as cheaply as possible. Somebody, or some program, says: *no bread, 476 g of lentils, 595 g of milk, for 2.56*. Is it right, and is nothing cheaper? You needn't ask how the answer was found. A few numbers show it, and this program checks them, in exact fractions.

[input-1.json](input-1.json) has that question, with invented prices and rounded values. The unknowns are hundreds of grams of bread, lentils and milk:

```text
250 b + 340 l +  64 m >= 2000    kcal
8.5 b +  25 l + 3.4 m >=   60    protein
 25 b +  60 l + 120 m >= 1000    calcium
   b >= 0,   l >= 0,   m >= 0
smallest value of 0.30 b + 0.40 l + 0.11 m:  215/84
```

The evidence has two parts.

- `point`: 0, 100/21, 125/21. Put it in: every row holds, and the cost is 215/84, about 2.56.
- `multipliers`, one number for each row: 69/61600, 0, 59/184800, 443/36960, 0, 0. Take each row that often and add. On the left comes out just 0.30 b + 0.40 l + 0.11 m, on the right 215/84. So whoever meets the rows pays at least that.

## The three kinds of yes

| `claim` | Answer | It means | Evidence |
|---|---|---|---|
| `"solution"` | `system.0(⟨⟩)` | the point solves every row | `point` |
| `"no solution"` | `system.1(⟨⟩)` | no numbers solve all rows | `multipliers`: the rows add up to something impossible |
| `"largest"` or `"smallest"` | `system.2(⟨⟩)` | the point solves every row, there `of` has the `value`, and no solution does better | both |

`run.py` prints the answer and `shown`. `truth.0(⟨⟩)` and `not shown` mean that this evidence shows nothing. The claim may still be true. The program doesn't say which check failed; put the point into the rows, or add the rows up, to find out.

**What is impossible?** A sum in which every unknown disappears and that says 0 ≤ −1, or any other number below 0. Or 0 < 0; for that a row with `<` or `>` has to be in the sum, with a multiplier that isn't 0. 0 ≤ 0 shows nothing.

**Signs of the multipliers.** A number below 0 turns the sign of a row round, so:

| Claim | row with `<=` or `<` | row with `>=` or `>` | row with `=` |
|---|---|---|---|
| `"no solution"`, `"largest"` | 0 or more | 0 or less | any number |
| `"smallest"` | 0 or less | 0 or more | any number |

If your equations add up to 0 = 5, change the signs of all multipliers: 0 = −5 is what the program looks for.

[input-2.json](input-2.json) is a question about votes. A committee has two groups of three, and a motion passes if two of each group are for it. Can each member get a number of votes, and the committee a number q, so that a motion passes exactly if it gets q votes or more? Two rows say that a certain four win, two rows that another four lose. Take the first two rows −1/2 times and the others 1/2 times: 0 < 0. So no numbers of votes will do. You can see it without algebra: two winning groups swap one member each, and both lose.

[input-3.json](input-3.json) asks the same for a council with five permanent members, who can each stop a motion, and ten others, of whom four are needed. The unknowns are the votes of a permanent member, those of another one, and q. The point 7, 1, 39 is a solution.

[input-4.json](input-4.json) has equations only. Is there a parabola y = a + bx + cx² through the points (0, 1), (1, 2), (2, 5) and (3, 11)? Each point gives a row for a, b and c, for the last one a + 3b + 9c = 11. Take the rows 1, −3, 3 and −1 times and add them up: a, b and c disappear, and 0 = 1 − 6 + 15 − 11 = −1. So there is none. If the last point is (3, 10) instead, there is one, y = 1 + x²; the evidence is then `"point": [1, 0, 1]`, with the claim `"solution"`.

## What a yes doesn't say

- **It is about the rows in the file**, not about what you meant. A row that you forgot, or x ≥ 0, is missing for the program too. Write 0.1 as `"0.1"`, in quotes, then it is exactly one tenth.
- **Fractions, not whole numbers.** 2x = 1 has a solution here. "No solution" holds for whole numbers too, and for all real numbers.
- **There may be other solutions**, also other best ones.
- **No best value** has no yes here: the value may grow for ever, or x < 1 may leave no largest x. You can still show `"no solution"` for the rows and one more, x ≥ 1. `find.py` tells you which of the two it is, but that isn't checked.

## Your own question

The program doesn't search. [find.py](find.py) does, with a small simplex method in exact fractions, for some tens of rows. You needn't trust it: what it finds gets checked. Copy an input to `my-question.json`, change `unknowns`, `rows` and, for a best value, `claim` and `of`. For the other two claims leave `claim`, `of` and `value` out. The evidence isn't looked at.

```sh
cp examples/24-linear-inequalities/input-1.json my-question.json
python3 examples/24-linear-inequalities/find.py my-question.json > my-input.json
python3 examples/run.py 24-linear-inequalities --input my-input.json
```

A row is `[numbers, sign, right side]` with one number for each unknown, 0 too. A number is `3`, `"-3/2"` or `"0.35"`. If you have evidence from another program, write it in yourself; rounded numbers such as `"0.333333"` are fine for a solution with room to spare, but in multipliers they leave a rest, and the answer is `not shown`. Write `"1/3"`, or let `find.py` find them.

`grant` is the allowance of the run, W for work (effort) and C for construction (new values). If it is too small, the line says `Stopped`, and nothing is shown or refuted. 10000000 of each is more than `run.py` can use up here before the record gets too long.

`run.py` multiplies each row by a number above 0 until all its numbers are whole, and turns rows with `>=` and `>` round. The program then needs only products, sums and comparisons.

## What it costs

Is a check cheaper than solving? n products from n materials, largest gain, 2n rows, one example drawn by chance for each n:

| n | This check, work | Solving, work for the arithmetic alone |
|---:|---:|---:|
| 2 | 7485 | 799 |
| 3 | 13639 | 10783 |
| 6 | 45403 | 78021 |
| 12 | 156891 | 305891 |

The last column counts only the products, differences and quotients of a simplex method in whole numbers, at the prices of edition 4; a Loom program that solves this way would pay for its steps too. So for two or three unknowns you may as well solve, and in these examples checking was cheaper with six and twelve. The last row's record has 57 MiB, near the 64 MiB at which `run.py` stops.

## What is proved

With the proof checker Lean ([reference/lean/E4-shelf](../../reference/lean/E4-shelf/README.md)), if the program is run by the rules of edition 4 as they are written down there: each of the three yeses is right, for every input, every allowance and any number of rows and unknowns. Every system has evidence for the first or the second. If a largest value is reached, there is evidence for the third. Right evidence gets its yes, if the allowance is large enough. That the evaluator follows the rules, and that `run.py` turns your file into the same question, have been tested, not proved. How large an allowance must be isn't proved.

The mathematics is old: J. Farkas (1902) for ≤, T. S. Motzkin (1936) with <.

| Input | Ending | Paid |
|---|---|---|
| [input-1.json](input-1.json), the cheapest meal | `Result: system.2(⟨⟩)` | 18185 work and 1412 construction |
| [input-2.json](input-2.json), two groups | `Result: system.1(⟨⟩)` | 7018 work and 379 construction |
| [input-3.json](input-3.json), the council | `Result: system.0(⟨⟩)` | 3058 work and 215 construction |
| [input-4.json](input-4.json), four points and no parabola | `Result: system.1(⟨⟩)` | 4260 work and 274 construction |

```sh
python3 examples/run.py 24-linear-inequalities
```

Back to [the shelf](../README.md).
