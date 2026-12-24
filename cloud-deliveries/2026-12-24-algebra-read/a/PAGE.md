# Linear equations: a solution, or a proof that there is none

Is there a parabola y = a + bx + cx² through the points (0, 1), (1, 2), (2, 5) and (3, 11)? Each point gives an equation for a, b and c. An equation is written as its numbers, first those of the unknowns, last the right side:

```text
a           =  1      [1, 0, 0, 1]
a +  b +  c =  2      [1, 1, 1, 2]
a + 2b + 4c =  5      [1, 2, 4, 5]
a + 3b + 9c = 11      [1, 3, 9, 11]
```

Take the equations −1, 3, −3 and 1 times and add them up. Then a, b and c disappear, and on the right −1 + 6 − 15 + 11 is 1. So 0 = 1, and no parabola goes through these points. The evidence is `"times": [-1, 3, -3, 1]`. That is the second input. In the first input the last point is (3, 10). Now there is a parabola, y = 1 + x², and the evidence is `"numbers": [1, 0, 1], "over": 1`: a = 1/1, b = 0/1, c = 1/1.

So whoever doubts your computer can check the "no" with four products and a sum. That is the point of this program: it needn't trust whoever solved the equations.

This is the whole second input:

```json
 {"data": {"question": {"unknowns": 3,
                        "equations": [[1, 0, 0, 1], [1, 1, 1, 2], [1, 2, 4, 5], [1, 3, 9, 11]],
                        "claim": "no solution"},
           "evidence": {"times": [-1, 3, -3, 1]}},
  "grant": {"W": 10000000, "C": 1000000}}
```

`times` may lead to any number but 0 on the right, not only to 1. `over` must be above 0. `W` and `C` say how much the run may pay.

The question says which of the two is claimed: `"claim": "solution"` or `"claim": "no solution"`. There are two kinds of yes, and they say opposite things:

- `linear.0(⟨⟩)`: there is a solution, and the evidence is one. (The 0 is only the number of the answer; it doesn't mean no.) There may be more, and the program doesn't look for one in whole numbers.
- `linear.1(⟨⟩)`: there is no solution, not in fractions and not in real or complex numbers either, since the same sum gives 0 = 1 there. If you count modulo a prime, there may be one: this program doesn't look at that.
- `truth.0(⟨⟩)`: this evidence shows nothing. There may be a solution or none.

**Your own equations.** The program doesn't solve them. It checks what somebody found. `find.py` finds it, for any equations. For x + y = 3, x − y = 1/2 and 2x + y = 4:

```sh
python3 examples/23-linear-equations/find.py '1 1 = 3' '1 -1 = 1/2' '2 1 = 4' > my-input.json
python3 examples/run.py 23-linear-equations --input my-input.json
```

In the input all numbers are whole. `find.py` multiplies an equation that has fractions by their common denominator, here x − y = 1/2 by 2. That changes no solution, but `times` speaks of the equations as they stand in the input.

Try `[1, 3, -3, 1]` as the evidence of the second input: not shown, although there is no solution.

**A larger one.** What is 1¹⁰ + 2¹⁰ + … + n¹⁰? If a polynomial S has S(0) = 0 and S(x) − S(x − 1) = x¹⁰, it gives this sum for every n. Comparing coefficients makes that 11 equations for the 11 numbers in S. [tenth-powers.json](tenth-powers.json) has them, with the solution S(x) = (5x − 33x³ + 66x⁵ − 66x⁷ + 55x⁹ + 33x¹⁰ + 6x¹¹)/66:

```sh
python3 examples/run.py 23-linear-equations --input examples/23-linear-equations/tenth-powers.json
```

It is shown, for 33592 work. That these equations say what the sentence before says is for you to check: the program sees only numbers.

**How large.** `run.py` stops at a record of 64 MiB. That was enough for 28 equations with 28 unknowns, not for 30.

The [page on running](../../docs/start/RUN.md#a-program-worth-running) has an older program for the same question, in edition 3 and without a proof. For the three equations on that page it pays 6682 work and this one 3015.

**How it works.** Inside, a whole number is a sign and a size, `signed.0(3)` for 3 and `signed.1(3)` for −3; `run.py` writes them so. For a solution the program multiplies each equation out, with one sum for the products above 0 and one for those below, and compares. All stays whole: instead of the fractions it takes the numbers above the line, and the right side times `over`. For "no solution" it does the same down each column.

**What is proved.** With the proof checker Lean ([reference/lean/E4-shelf](../../reference/lean/E4-shelf/README.md)), for any number of equations and unknowns, if the program is run by the rules of edition 4 as they are written down there: both kinds of yes are right, whatever the input; right evidence gets its yes, if the allowance is large enough; and for every system there is evidence of one kind or the other. How large an allowance must be isn't proved. That the evaluator follows the rules and that `run.py` writes the numbers as described has been tested, not proved.

| Input | Ending | Paid |
|---|---|---|
| [input-1.json](input-1.json) | `Result: linear.0(⟨⟩)` | 3213 work and 198 construction |
| [input-2.json](input-2.json) | `Result: linear.1(⟨⟩)` | 3773 work and 238 construction |

```sh
python3 examples/run.py 23-linear-equations
```

Back to [the shelf](../README.md).
