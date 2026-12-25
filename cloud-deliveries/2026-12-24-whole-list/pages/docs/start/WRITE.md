# 2. Write a program

*How do I write a program of my own?*

Loom has no written syntax yet. A program is written as JSON, in a file called a **start**: the program, its input and the two allowances. You can run a start [in the browser or on Linux](RUN.md).

If JSON is new to you: `{ }` holds pairs of a name and a value, in any order, with a colon between the two; `[ ]` holds a list, where the order counts. Commas stand between entries, never after the last. Names and texts are in double quotes, numbers are not. It is easiest to change a file that works.

## The parts of a start

Copy [first.json](first.json) to `my.json`; don't begin with an empty file, because every member is needed. It computes x + 2. These are the parts that you change:

| Member | What it holds |
|---|---|
| `pool` | the values that the program needs, each under a name you choose: `"five": 5` |
| `admissions` | which pool entry is the input: `{"input": "five"}` |
| `grant` | the two allowances: `W` for work, `C` for construction |
| `program` | the definitions, and in `entry` the one to begin with; it takes one input. Several values go in as one tuple, and `get` reads them |

To run your copy in the browser, open it with **Open a file**. On Linux, put it into the folder `LoomLang` and type there: `python3 reference/ocaml/linux-quickstart.py ../loom-linux run my.json`.

Leave the rest as it is, also `selection`: it may name a site that your program doesn't have. The [sheet](SHEET.md#the-other-members) says what it is for.

A definition has parameters, a `root` and `sites`. Each **site** is one expression under a name you choose. An expression names its parts by their sites:

```json
"root": "sum",
"sites": {
  "sum": ["prim", "add", ["left", "right"]],
  "left": ["local", "main.x"],
  "right": ["literal", "two"]
}
```

Read it from the root: `sum` adds `left` and `right`; `left` is the parameter `x` of `main`; `right` is the pool entry `two`. A value never stands in a site, only its name in the pool.

## Change it

Let x be 12. At the top of the pool, add the line `"twelve": 12,` and let `admissions` say `{"input": "twelve"}`. Run it.

```text
Stopped: work ran out at main.sum
```

(The browser says the same in words of its own.) That is a proper ending, not a mistake in your file: the addition of longer numbers costs more than what was left. The [price list](SHEET.md#expressions-and-prices) gives 41 work for this addition, and 1 each for entering `main` and for the two reads. Set `W` to 44 and run it again: 14. (The 4 construction for it are covered by the 5 in `C`.)

## A choice and a loop

⟦!1⟧Loom can add, subtract and compare, but not multiply. ⟦/⟧⟦1&!2⟧The files of these pages are written for edition 3, which can add, subtract and compare, but not multiply. Edition 4 also has a product, a division with remainder, shifts and operations on binary digits. To use them, change `profile`, under `descriptors` in `context`, from `a3b-pair` to `a4-pair`, and run the file on Linux: ⟦/⟧⟦2⟧For a program of your own take edition 4: it has a product, a division with remainder, shifts and operations on binary digits. The files of these pages are written for edition 3, which can add, subtract and compare, but not multiply; what they show holds in both. To go over, change `profile`, under `descriptors` in `context`, from `a3b-pair` to `a4-pair`: ⟦/⟧⟦1⟧[the seven operations](SHEET.md#edition-4-seven-more-operations). Loops are the same in both. ⟦/⟧[times.json](times.json) multiplies by adding again and again. In words:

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

Run it with its input 6. It gives 42 and costs 639 work and 55 construction. For a loop through a list, or one of more than a few dozen rounds, see [write a long loop](LONG-LOOPS.md).

To give back two values, end with a tuple: `["tuple", ["q1", "n2"]]`, where `q1` and `n2` are sites. The result is then written like `⟨3,2⟩`. To carry a second value through a loop, give the definition one more parameter, and pass the new value in each call.

Four rules explain most first errors:

- Each site is used in one place. To read `n` twice, write two sites, like `n1` and `n2`; they may name the same parameter or pool entry. (Only the two operands of one `prim` may be the same site.)
- Every site must be used.
- A site and a parameter of the same definition can't have the same name.
- A `case_of` can't be an operand of `prim`, `length` or `get`, and neither can a `let` that ends in one. Put it into a definition of its own and call that. It may be an argument of a `call`, or a part of a `tuple` or a `case`.

⟦5⟧## Two comparisons to copy

By the last rule a comparison often needs a definition of its own. These two stand beside `main` in `definitions`:

```json
"larger": {
  "parameters": ["a", "b"],
  "root": "look",
  "sites": {
    "look": ["case_of", "test", "order", [[0, "b2"]], "a2"],
    "test": ["prim", "compare", ["a1", "b1"]],
    "a1": ["local", "larger.a"], "b1": ["local", "larger.b"],
    "a2": ["local", "larger.a"], "b2": ["local", "larger.b"]
  }
},
"less": {
  "parameters": ["a", "b"],
  "root": "look",
  "sites": {
    "look": ["case_of", "test", "order", [[0, "yes"]], "no"],
    "test": ["prim", "compare", ["a1", "b1"]],
    "a1": ["local", "less.a"], "b1": ["local", "less.b"],
    "yes": ["literal", "true"], "no": ["literal", "false"]
  }
}
```

- `["call", "larger", ["m", "n"]]` gives the larger of `m` and `n`; if they are equal, that number.
- `["call", "less", ["m", "n"]]` answers `truth.1(⟨⟩)` or `truth.0(⟨⟩)`, and `case_of` over `truth` goes on from there. In the pool it needs `"empty": ["tuple", []]`, `"false": ["case", "truth", 2, 0, "empty"]` and `"true": ["case", "truth", 2, 1, "empty"]`. If one of these values is in your pool already, use its name there. `eq` and `le` in [program 13](../../examples/13-code-distance/program.json) are written in the same way.
- **Don't test first whether `m` and `n` are numbers, and don't put the answer into a case of `option`.** If one of them is no number, `compare` gives none; that is no case of `order`, so the answer is none too. Making such a case and opening it again only costs more.
- Under another name, change the name in every `local` too.

⟦/⟧## Now your own

⟦5⟧[Ten patterns to copy](PATTERNS.md) show the shapes you will need: several inputs, a value used twice, a loop, a walk through a list, a clear yes or no.

⟦/⟧Say the result before you run it. Some ideas, from easy to harder:

- the larger of x and 10;
- 1 + 2 + … + x (for 4 it is 10);
- x to the power 3, with `times`;
- the pair of quotient and remainder of x by 3.

Programs to compare with, some of these among them, are on [the shelf](../../examples/README.md).

You have whole numbers from 0 up, of any size, ordered groups of values (tuples) and labelled values (cases). Subtraction stops at 0: 3 − 5 is 0. ⟦!5⟧There are no negative numbers, fractions, texts, input during a run or imports.⟦/⟧⟦5⟧There are no texts, input during a run or imports. Negative numbers and fractions aren't built in, but small definitions that you copy compute with them: [ten](NEGATIVE.md), and [nine more](FRACTIONS.md) for fractions.⟦/⟧

⟦9⟧If your program checks something, mind values of the wrong kind: an operation on them gives none, `option.0(⟨⟩)`, which is no clear no. Hand the answer to a definition by [rules](SHEET.md#choosing) that passes on your yes and turns everything else into no.

⟦/⟧If a start is refused, see [what the messages say](MESSAGES.md). [How a run can end](ENDINGS.md) shows each ending with an example. To see each step that was paid, [read the record](RECORD.md). All forms and prices are on the [sheet](SHEET.md).

When you want to know that every returned answer is right, [prove your program](PROVE.md).
