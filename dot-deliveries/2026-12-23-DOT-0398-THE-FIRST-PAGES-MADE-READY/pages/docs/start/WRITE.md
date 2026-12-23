# 2. Write a program

*How do I write a program of my own?*

Loom has no conventional source syntax chosen yet. A program is written as JSON, in a file called a **start**: the program, its input and the two allowances. You can run a start [in the browser or on Linux](RUN.md).

## The parts of a start

Copy [first.json](first.json) to `my.json`; keep the complete template rather than starting empty. The required selection triple is read as syntax even when its semantic faults are ignored by the ordinary observer. It computes x + 2. These are the parts that you change:

| Member | What it holds |
|---|---|
| `pool` | the values that the program needs, each under a name you choose: `"five": 5` |
| `admissions` | which pool entry is the input: `{"input": "five"}` |
| `grant` | the two allowances: `W` for work, `C` for construction |
| `program` | the definitions, and in `entry` the one to begin with; it takes one input |

For the ordinary observer leave the rest as it is, including `selection`; its semantic faults are ignored. For linked-exact, choose a known priced site and positive visit. The [sheet](SHEET.md#the-other-members) says what it is for.

A definition has parameters, a `root` and `sites`. Each **site** is one expression under a name you choose. An expression names its parts by their sites:

```json
"root": "sum",
"sites": {
  "sum": ["prim", "add", ["left", "right"]],
  "left": ["local", "main.x"],
  "right": ["literal", "two"]
}
```

Read it from the root: `sum` adds `left` and `right`; `left` is the parameter `x` of `main`; `right` is the pool entry `two`. A literal site names a pool entry, not a raw value. A local site names a resolved binding.

## Change it

Let x be 12. In the pool, add the line `"twelve": 12,` and let `admissions` say `{"input": "twelve"}`. Run it.

```text
Stopped: work ran out at main.sum
```

That is the expected ending under the edition’s tariff, not a mistake in your file: the addition of longer numbers costs more than what was left. The [price list](SHEET.md#expressions-and-prices) gives 41 work for this addition, and 1 each for entering `main` and for the two reads. Set `W` to 44 and run it again: 14.

## A choice and a loop

Loom can add, subtract and compare, but not multiply. [times.json](times.json) multiplies by adding again and again. In words:

```text
times(a, n) = if n = 0 then 0 else a + times(a, n − 1)
main(x)     = times(7, x)
```

The loop is a definition that calls itself. Its choice is this site:

```json
"look": ["case_of", "test", "order", [[1, "done"]], "step"],
"test": ["prim", "compare", ["n1", "z1"]],
```

`compare` answers `order.0` for less, `order.1` for equal and `order.2` for greater. `case_of` looks at that answer: for number 1 it goes on with the site `done`, for every other with `step`. Only the chosen one is run and paid.

Run it with input 6. The earlier evaluator returned 42 at 639 work and 55 construction. The edition’s price rules are unchanged by the names change; the current implementation has not been rerun.

Four rules explain most first errors:

- Each site is used in one place. To read `n` twice, write two sites, like `n1` and `n2`. (Only the two operands of one `prim` may be the same site.)
- Every site must be used.
- A site and a parameter of the same definition can't have the same name.
- A live case_of cannot be an operand of prim, length or get, even through let bodies; an ordinary call is not peeled by this check. Put it into a definition of its own and call that.

## Now your own

Say the result before you run it. Some ideas, from easy to harder:

- the larger of x and 10;
- 1 + 2 + … + x (for 4 it is 10);
- x to the power 3, with `times`;
- the pair of quotient and remainder of x by 3.

You have whole numbers from 0 up, with no fixed mathematical width; the tool still has finite document, time and storage limits. You also have ordered groups of values (tuples) and labelled values (cases). Subtraction stops at 0: 3 − 5 is 0. Edition 3 has no negative number, fraction or text-valued expression, interactive input during a run or imports.

For all endings see [How a run can end](ENDINGS.md). If a start is refused, see [what the messages say](MESSAGES.md). To see each step that was paid, [read the record](RECORD.md). All forms and prices are on the [sheet](SHEET.md).
