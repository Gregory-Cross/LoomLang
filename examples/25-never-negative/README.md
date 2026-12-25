# Never negative, shown by squares

`1` means: the polynomial is the sum of the given squares, so it is never negative.

Is a² + b² + c² always at least ab + bc + ca, also for negative numbers? Take the difference of the two sides, and double it:

2a² + 2b² + 2c² − 2ab − 2bc − 2ca = (a − b)² + (b − c)² + (c − a)²

A square is never negative, so the left side never is. To find such squares can be hard. To check them is easy: both sides must be the same polynomial. The program checks that, exactly and without rounding. It doesn't search for squares.

The question is a polynomial, a list of terms. A term is a whole number and the exponents of the variables in a fixed order: `[-2, [1, 1, 0]]` is −2·a·b. The evidence is a list of squares, each with a whole number in front, its *weight*: `[1, [[1, [1, 0, 0]], [-1, [0, 1, 0]]]]` is 1·(a − b)². Terms may stand in any order.

| Answer | What it means |
|---|---|
| `1` | the polynomial is the sum of the squares with their weights, and no weight is negative |
| `0` | the two sides aren't the same polynomial |
| `2` | a weight is below 0, whether the sides are the same or not |

**A no isn't a proof of the opposite.** `0` and `2` say that this evidence shows nothing.

**Why no weight below 0?** In the third input the sum is right: x² − 2x = (x − 1)² − 1·1². But x² − 2x is −1 where x is 1.

**A `1` doesn't say more than "never negative".** It may be 0 somewhere: the first one is, where a, b and c are equal.

## Where squares alone don't do

x⁴y² + x²y⁴ + 1 is always at least 3x²y². This is the rule on arithmetic and geometric means, for the three numbers x⁴y², x²y⁴ and 1. Yet Motzkin found that the difference, M = x⁴y² + x²y⁴ − 3x²y² + 1, isn't a sum of squares of polynomials, with any weights. So for M itself there is no evidence of this kind, although it is never negative.

A detour helps. Multiply M by something that is always above 0, here 4(x² + y² + 1):

4(x² + y² + 1)·M = 4(x²y − y)² + 4(xy² − x)² + 4(x²y² − 1)² + (xy³ − x³y)² + 3(xy³ + x³y − 2xy)²

The second input holds this. The program shows that the product on the left, multiplied out, is never negative. That M then isn't either is a step that you take yourself.

## What is proved

With the proof checker Lean ([reference/lean/E4-shelf](../../reference/lean/E4-shelf/README.md)), if the program is run by the rules of edition 4 as they are written down there: if a run answers `1`, the polynomial is the sum of the squares and never negative, whatever the input and the allowance. This holds for all real numbers, not only for whole numbers and fractions. If the sum is right and no weight is negative, the answer is `1` when the allowance is large enough. That the evaluator follows the rules has been tested, not proved; so has that `run.py` hands over your polynomial as it stands in the file. That Motzkin's polynomial isn't a sum of squares is neither proved nor checked here.

**How it compares the two sides.** It doesn't multiply them out. It puts one large number for each variable and compares the two results. If x² + 3x + 2 is 1003002 where x is 1000, one can read off 1, 3 and 2, if one knows that no coefficient is large. So it is here: each variable gets a power of 2 of its own, the next one a much higher power than the one before, so that no two terms run into each other. The program checks that these powers are high enough for the coefficients, with either sign, and for the exponents. For this `run.py` adds two numbers to your input: a bound for the exponents and one for the coefficients. If they were too small, the answer wouldn't be `1`.

| Input | Ending | Paid |
|---|---|---|
| [input-1.json](input-1.json), a² + b² + c² ≥ ab + bc + ca, twice | `Result: 1` | 34285 work and 3860 construction |
| [input-2.json](input-2.json), Motzkin's polynomial times 4(x² + y² + 1) | `Result: 1` | 252843 work and 18897 construction |
| [input-3.json](input-3.json), a weight below 0 | `Result: 2` | 1581 work and 119 construction |

```sh
python3 examples/run.py 25-never-negative
```

## Your own, with fractions

Is x² + x + 1 ever negative? No: it is (x + ½)² + ¾. The program takes whole numbers only, so multiply both sides by 4. **A factor inside a square counts twice:** 4·(x + ½)² is (2x + 1)². So 4x² + 4x + 4 = (2x + 1)² + 3·1². Write this into a file `my-input.json` in the folder `LoomLang`:

~~~json
{"data": {"question": {"polynomial": [[4, [2]], [4, [1]], [4, [0]]]},
          "evidence": {"squares": [[1, [[2, [1]], [1, [0]]]], [3, [[1, [0]]]]]}},
 "grant": {"W": 100000, "C": 10000}}
~~~

and run `python3 examples/run.py 25-never-negative --input my-input.json`. The answer is `1`. Don't round: with 0.33 for ⅓ the two sides aren't the same.

`grant` is the allowance, *W* for work and *C* for construction, the two things that a run pays with. The program is written for [edition 4](../../docs/start/EDITION-4.md); `run.py` sees to that. If work or construction runs out, raise `W` or `C`. The price grows with the number of terms, and much faster with the number of variables: in degree 2, five variables take a second and seven between 3 and 20.

Back to [the shelf](../README.md).
