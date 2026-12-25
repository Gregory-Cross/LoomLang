# Fractions

*My program needs 2/3. What do I do?*

Loom has whole numbers from 0 up. But a program can carry a fraction as two of them. [fractions.json](fractions.json) holds nine small definitions that compute with fractions, after the [ten for negative numbers](NEGATIVE.md), which they use. You copy the file and change only its first definition, `main`. It needs [edition 4](SHEET.md#edition-4-seven-more-operations), and says so.

Run it on Linux, in the folder `LoomLang` ([how](RUN.md#the-reference-evaluator-on-linux)):

```sh
python3 reference/ocaml/linux-quickstart.py ../loom-linux run docs/start/fractions.json
```

```text
Result: ⟨signed.0(17),18⟩
Paid in all: 1671 work and 145 construction.
```

This is x · x + 1/2 for x = 2/3, so 17/18. **`⟨signed.0(17),18⟩` is 17/18, `⟨signed.1(17),18⟩` is −17/18, 3 is `⟨signed.0(3),1⟩`, and zero is `⟨signed.0(0),1⟩`.** The first number carries the sign, the second is plain and never 0. Every answer is in lowest terms, so two answers are equal exactly if they look the same.

## Your own

Copy the file to `my.json`. A fraction that you write yourself takes up to four entries of the pool, here 2/3. If the pool has a value already, use its name: no value may stand there twice.

```json
"two": 2, "three": 3, "plus two": ["case", "signed", 2, 0, "two"], "two thirds": ["tuple", ["plus two", "three"]]
```

With 1 in place of the 0 in `plus two` it is −2/3. `admissions` names the input: `{"input": "two thirds"}`. Several inputs go in as one tuple, and `get` [reads them](NEGATIVE.md#your-own). In `main`, call the definitions by name, with sites as arguments:

```json
"main": {"parameters": ["x"], "root": "answer", "sites": {
  "answer": ["call", "fracAdd", ["square", "half1"]], "half1": ["literal", "half"],
  "square": ["call", "fracMul", ["x1", "x2"]], "x1": ["local", "main.x"], "x2": ["local", "main.x"]}}
```

Leave the other nineteen definitions, the line `declarations` and the pool entries `zero`, `one`, `empty`, `less`, `greater` and `no fraction` as they are. The other pool entries belong to this `main`; change or remove them.

| Definition | Takes | Gives | Example |
|---|---|---|---|
| `fromTwo` | two signed whole numbers n, d | `option.1` of n/d, or `option.0` if d is 0 | `fromTwo(4, −6) = −2/3` |
| `fracAdd` | two fractions | the sum | `fracAdd(1/2, 1/3) = 5/6` |
| `fracSub` | two fractions | the difference | `fracSub(1/3, 1/2) = −1/6` |
| `fracMul` | two fractions | the product | `fracMul(2/3, 3/4) = 1/2` |
| `fracDiv` | two fractions | `option.1` of the quotient, or `option.0` if the second is 0 | `fracDiv(1/2, −1/3) = −3/2` |
| `fracCmp` | two fractions | `order.0` less, `order.1` equal, `order.2` greater | `fracCmp(1/3, 1/2) = order.0` |
| `wholeRest` | a fraction | the tuple ⟨whole part with a sign, rest⟩, the rest a fraction from 0 to below 1 | `wholeRest(−7/3) = ⟨−3, 2/3⟩` |

Two more do the work behind them. In words:

```text
gcdNat(a, b)        = if b = 0 then a else gcdNat(b, remainder of a by b)
normalizeFrac(n, d) = ⟨n / g, d / g⟩ with g = gcdNat(abs(n), d)
fracAdd(n/d, m/e)   = normalizeFrac(n · e + m · d, d · e)
fracSub(x, m/e)     = fracAdd(x, −m/e)
fracMul(n/d, m/e)   = normalizeFrac(n · m, d · e)
fracDiv(n/d, m/e)   = fromTwo(n · e, m · d)
fracCmp(n/d, m/e)   = compare(n · e, m · d)
```

- **`fracDiv` and `fromTwo` give an option.** Look at it with a site such as `"look": ["case_of", "quotient", "option", [[1, "found"]], "none"]`. In `found` and below it, `["local", "main.look.b0"]` is the fraction (`b0` means the first branch that is written). `none` is for a division by 0.
- **A long sum** can be cheaper if you reduce only at the end: carry numerator and denominator along yourself, then call `fromTwo`.

## Where it goes wrong

- **`option.0(⟨⟩)` has a second meaning.** Loom gives it too when an operation gets the wrong kind of value. So `fracDiv(1/2, 3)` with a plain 3 looks like a division by 0. Write 3 as `⟨signed.0(3),1⟩`, or make it with `fromTwo(3, 1)`.
- **Never write a denominator 0.** Nothing checks it, and the answers mean nothing. `fromTwo` does check.
- `2/4` is taken for 1/2 everywhere, but isn't the same value as 1/2: compare with `fracCmp`.
- Numerators and denominators grow quickly in a long computation, and the price with them.

## Is it right?

For each of the nine definitions it is [proved](../../reference/lean/E4-shelf/README.md) with the proof checker Lean that it gives what the table says, for all fractions, in every program that has the nineteen definitions unchanged, wherever they stand in it. The theorems are about the written rules of edition 4; that the evaluator follows them is tested. What a call costs isn't proved.

`python3 docs/start/fractions_check.py` compares the definitions with Python's fractions on drawn questions, and tries the examples of this page.
