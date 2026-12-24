# The form on one page

PROPOSED. Edition, document and record stay as they are. The text is a way to write a document; the document counts. How one writes: [WRITE-TEXT.md](WRITE-TEXT.md). The tool: [tool/loomtext.py](tool/loomtext.py).

**What it can say.** All expressions of editions 3 and 4, nested: `+ - *`, the other operations as calls, `t[i]`, `<a, b>`, `option.1(v)`. `let`, `if` with six comparisons or `is`, guards, `case`, definitions by rules as equations, constants, choices, input, grant, edition. And everything that an old document holds: `name:expression` gives a site its name, `'any name'` spells an odd one, `order of f(): …` keeps an old order of members. So all 15 programs of the shelf and 1,000 drawn ones come back byte for byte.

**What it leaves out.** Remarks and the names of branch contents aren't in the document, so they don't come back from it. A start with a planned interruption, with other labels in `context`, or a definition without a parameter can't be written; the tool says which member it can't say. No loops with a word of their own, no "and" in a question, no types, no import. No sign is defined by the writer.

**One text, one document.** Every text has exactly one. Each document has one official text, which gives it back, or a refusal. Two texts can give the same document only by remarks, blanks, spare brackets, or the name of a branch content.

**Reading alike.** These look alike and differ:

| | |
|---|---|
| `truth.1` and `truth.1(<>)` | looked up for 1 work, or built for 4 work and 3 construction. Rule: *brackets build* |
| `x + 1 + 2` and `x + (1 + 2)` | other order, other price |
| `if … else …` and a guard | same steps and price, other names of sites |
| `x < 3` and `3 > x` | same price, operands in the other order |

What could mislead in earnest is refused: hidden characters everywhere, also in remarks; an `else` or a next line in the wrong column; `+` beside `-`, because 3 − 5 is 0; one name for two things.

**Names.** A site gets its way from the nearest name that a person wrote ([why](DELIVERY.md#names-and-a-program-that-has-a-proof)). `sites` lists each name with its line, so that "work ran out at `main.body-then-left`" leads to a line. A name of more than 400 signs is refused: such an expression needs a `let`.

**The price** stands beside the line. `price` says what a line costs when it is run through once and each value that isn't written out has 8 digits (or `--digits`): an estimate, no bound for a run. `paid` adds up a record: this is exact.

```text
     work  constr.    steps  |
       27        2        3  |   if r >= d     then no       # guard 2: the remainder is small enough
      152       11        7  |   if d*q + r != n then no     # guard 3: the numbers fit
```

**How it is refused.** With exit 2 and one sentence that names the line and, if there is one, the way out: "line 2: this if has no else, and no line below it says what holds otherwise"; "line 1: \* came with edition 4; write a line edition 4". 33 examples are in [refusals.txt](results/refusals.txt). Only the first fault is named. The evaluator still judges the document.

**The notation of the playground.** The same signs for calls, tuples, cases, `+`, `−` and `let`. Different there: `⟨ ⟩` and `−` in place of `<` `>` and `-`; `look at …, a case of order:` where the text has `if` or `case`; `get(t, i)` for `t[i]`; rules as `(…) → …` under one head. PROPOSED, later and apart: let the playground and the pages show the official text, so that there is one way to write and to read. NOT DONE.
