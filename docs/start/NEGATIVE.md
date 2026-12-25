# Negative numbers

*My program needs −3. What do I do?*

Loom has whole numbers from 0 up, and 3 − 5 is 0. But a program can carry a sign along itself. [signed.json](signed.json) holds ten small definitions that do so; you copy the file and write your own `main`. It needs [edition 4](SHEET.md#edition-4-seven-more-operations), and says so.

Run it on Linux, in the folder `LoomLang` ([how](RUN.md#the-reference-evaluator-on-linux)):

```sh
python3 reference/ocaml/linux-quickstart.py ../loom-linux run docs/start/signed.json
```

```text
Result: signed.1(18)
Paid in all: 375 work and 32 construction.
```

This is x² − 10x + 3 for x = 3, so −18. **`signed.0(18)` is 18, `signed.1(18)` is −18, and zero is `signed.0(0)`.**

Do you need fractions too? [Fractions](FRACTIONS.md) has a file with these ten definitions and nine more.

## Your own

Copy the file to `my.json`. In `main`, call the definitions by name, with sites as arguments:

```json
"main": {"parameters": ["x"], "root": "answer", "sites": {
  "answer": ["call", "subtract", ["left", "right"]],
  "left": ["call", "fromNat", ["sum"]], "sum": ["prim", "add", ["square", "three1"]], "square": ["prim", "mul", ["x1", "x2"]],
```

Here `square` and `sum` are plain numbers, and `fromNat` gives their sum a sign. Leave the other ten definitions, the line `declarations` and the pool entries `zero`, `one`, `empty`, `less` and `greater` as they are. `three` and `ten` belong to this `main` only, and `three` is also the input, under `admissions`. Add your own numbers to the pool. A longer run needs a larger `grant`.

| Definition | Takes | Gives | Example |
|---|---|---|---|
| `fromNat` | a plain number | the same with a sign | `fromNat(5) = 5` |
| `negative` | a plain number n | −n | `negative(5) = −5` |
| `negate` | a signed number | the opposite one | `negate(−5) = 5` |
| `abs` | a signed number | a plain number: without its sign | `abs(−5) = 5` |
| `difference` | two plain numbers a, b | a − b, with a sign | `difference(3, 5) = −2` |
| `add` | two signed numbers | the sum | `add(−3, 5) = 2` |
| `subtract` | two signed numbers | the difference | `subtract(−3, 5) = −8` |
| `multiply` | two signed numbers | the product | `multiply(−3, 5) = −15` |
| `compare` | two signed numbers | `order.0` less, `order.1` equal, `order.2` greater | `compare(−3, 2) = order.0` |
| `dividePositive` | a signed number and a plain one above 0 | the tuple ⟨quotient with a sign, plain remainder⟩ | `dividePositive(−7, 3) = ⟨−3, 2⟩` |

The remainder is never negative: −7 = −3 · 3 + 2. Python's `//` and `%` do the same for a divisor above 0.

- **A negative input or constant** needs two pool entries, for −5 say `"five": 5` and `"minus five": ["case", "signed", 2, 1, "five"]`. With 0 in place of 1 it is +5.
- **Several inputs** go in as one tuple, `["tuple", ["minus five", "five"]]`, and `["get", "x1", "i0"]` reads the first, with `"i0": ["literal", "zero"]`. If it has a sign already, it needs no `fromNat`.
- **To ask for the sign**, use `case_of` over `signed`: branch 0 gets the number n of n ≥ 0, branch 1 the n of −n.

## Where it goes wrong

- **A plain number isn't a signed one.** `add` of 5 and −3 gives none, `option.0(⟨⟩)`, if the 5 is plain. Put it through `fromNat` first. The other way round, `prim` operations on a signed number give none as well. But `fromNat` of a number that has a sign already gives a wrong value, not none.
- **Don't write minus zero**, `["case", "signed", 2, 1, "zero"]`. The ten definitions never make it. If you do, those that take a signed number take it for 0, but `compare` says that it is less than 0.
- **Look at the divisor first.** If it is 0, `dividePositive` answers all the same, and the answer means nothing.
- It mostly costs more than plain numbers: an `add` up to about four times as much work, a `subtract` or a `dividePositive` up to about five times. Construction can grow more.

## Is it right?

For each of the ten definitions it is [proved](../../reference/lean/E4-shelf/README.md) with the proof checker Lean that it gives what the table says, for numbers of any size, in every program that has these ten definitions unchanged, with their pool entries and the line `declarations`, wherever they stand in it. That minus zero misleads only `compare` is proved too. The theorems are about the written rules of edition 4; that the evaluator follows them has been tested, not proved. What your own `main` does with the ten is yours to check. For the one in the file, Lean has checked that the answer is x² − 10x + 3 for every x.

`python3 docs/start/signed_check.py` compares the ten definitions with Python's whole numbers on drawn questions, and tries the examples of this page.
