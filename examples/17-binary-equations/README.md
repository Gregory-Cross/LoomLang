# Equations in 0 and 1: a solution, or a proof that there is none

Here 1 + 1 is 0. `110=1` is the equation x + y = 1 for the unknowns x, y, z: one digit for each unknown, and the right side after the sign. The second input has three equations:

```text
x + y     = 1      110=1
    y + z = 1      011=1
x     + z = 1      101=1
```

Add all three. Each unknown occurs twice and disappears, and on the right 1 + 1 + 1 is 1. So 0 = 1, and there is no solution. The certificate `111` says which equations to add, one digit for each. In the first input the equation in the middle is y + z = 0. Now there is a solution, x = 1, y = 0, z = 0, and the certificate is `100`, one digit for each unknown.

The question says which of the two is claimed: `"claim": "solution"` or `"claim": "no solution"`. There are two kinds of yes, and they say opposite things:

- `linear.0(⟨⟩)`: there is a solution, and the digits of the certificate are one. (The 0 is only the number of the answer; it doesn't mean no.)
- `linear.1(⟨⟩)`: there is no solution. The marked equations add up to 0 = 1.
- `truth.0(⟨⟩)`: this certificate shows nothing. There may be a solution or none.

The program doesn't solve the equations. It checks what somebody found. `find.py` finds it, by elimination, for any equations:

```sh
python3 examples/17-binary-equations/find.py 1100=1 0110=0 0011=1 1001=1 > my-input.json
python3 examples/run.py 17-binary-equations --input my-input.json
```

Try `110` as the certificate of the second input: not shown, although there is no solution.

**How it works.** `run.py` turns each equation into one number, whose lowest binary digit is the first unknown and whose highest is the right side. The certificate becomes a number in the same way. To show "no solution", the program adds the marked equations, each by one `xor` of edition 4, however many unknowns there are. To show "solution", it takes for each equation the digits that it shares with the solution, by one `and`, and finds out whether their number is odd: v `xor` (v shifted right by 1), then by 2, 4, …, until the lowest digit has the answer.

**What that gains, and what not.** *Work* is the price of the effort; the *record* is the file that a run writes, with about one line for each step. [one-by-one.json](one-by-one.json) is a program for edition 3 by another author. It takes the same digits one at a time, and in nearly all our runs it paid **less** work:

| Equations and unknowns | Claim | This program | One by one, edition 3 |
|---|---|---|---|
| 64, 64 ([equations-64.json](equations-64.json)) | no solution | 49724 work, 4644 lines | 20702 work, 20342 lines |
| 64, 64 ([solution-64.json](solution-64.json)) | solution | 279070 work, 13827 lines | 17744 work, 21841 lines |

So for "no solution" with 64 unknowns the record is about 4 times shorter, for 2.4 times the work. With few unknowns it is longer: 372 lines against 152 for the second input of this folder. With as many equations as unknowns it was shorter from 12 on in our runs. Only with very many unknowns and few equations, 1000 and 4, did both pay about the same work. For "solution" this program is a poor choice: 16 times the work for a record not much shorter. To count the first row's longer record yourself:

```sh
python3 examples/17-binary-equations/one-by-one.py examples/17-binary-equations/equations-64.json my-one-by-one.json
python3 docs/start/stream-loop.py ../loom-linux my-one-by-one.json
```

**What is proved.** With the proof checker Lean ([reference/lean/E4-shelf](../../reference/lean/E4-shelf/README.md)), for any number of equations and unknowns, if the program is run by the rules of edition 4 as they are written down there: both kinds of yes are right; every right certificate gets its yes, if the allowance is large enough; and where there is no solution, there always is a certificate for that. An allowance that is always enough, for work and for construction alike, is 128 · (n + m + 10) · (4 + (m + 1)(b + 6)) for m equations with n unknowns and a b with n ≤ 2^b. It is generous: for the 64 equations above it says 13848576, and 49724 were paid. `run.py` takes no grant above 1000000000; `find.py` writes 10000000, and that was enough for every system here. That the evaluator follows the rules, that `run.py` writes the numbers as described, and `one-by-one`, have been tested, not proved.

| Input | Ending | Paid |
|---|---|---|
| [input-1.json](input-1.json) | `Result: linear.0(⟨⟩)` | 2029 work and 124 construction |
| [input-2.json](input-2.json) | `Result: linear.1(⟨⟩)` | 1379 work and 93 construction |

```sh
python3 examples/run.py 17-binary-equations
```

Back to [the shelf](../README.md).
