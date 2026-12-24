# The 0622 form, read

Read at `5ff9be80`, after my own three programs were pushed (`19455f8`). Runs: `checks/probe_0622.py`, results in [probe-0622.txt](results/probe-0622.txt), against the evaluator of edition 4 with the eight patches.

**What it is.** SOURCE: each line is one site under a name that the writer invents: `sum = add left right`. That is the document without its quotation marks. Added to it are `if a > b then yes else no`, whose four words are names of sites, and two lines that stand for a whole loop, `fold-range` and `fold-tuple`.

## One text, one document?

- **Text to document: yes.** The tool has no choice anywhere and reads nothing but the text. SOURCE (its code).
- **Document to text: no tool in general.** `write-shelf.py` makes texts for the first ten programs of the shelf. I ran its writer over all 15: programs 13 and 14 come back with other bytes, because their members stand in another order. It has no word for that.
- Several texts give one document: `if` and `guard`, `guard` and `match`, a fold and its lines written out. That is harmless, but nobody can get back the text he wrote.

## Texts that a person reads alike and that become different programs

| Two texts | What happens |
|---|---|
| `# the bound is 2`, then `pool two 2`; or the same remark with an invisible line separator (U+2028, U+0085 or a form feed) and `pool two 9` behind it | **The rest of the remark becomes a line of the program.** The question "is 5 > 2" then answers 0 in place of 1. An editor shows one line of remark. Cause: Python's `splitlines()` |
| `pool two 2` and `pool two 9`, with `literal two` far below | The program shows a word, not the number. Nothing is wrong by the rules, but a reader is misled |
| `match t order 0:a else none` and `guard t order.0 then a else none` | In the first, `none` means "no else". In the second it is a site called `none` |
| `fold-range f(n) sub zero one zero` for n = 5 | 3, since it is 5 − (4 − (3 − …)). Many expect the subtraction from the left, which gives 0 |

## Texts that the tool takes and shouldn't

Ten kinds, each refused only later by the evaluator, without a line: an `if` as operand of `add`; two labels with one value; a choice that isn't declared or is misspelt; a case number that is too large, in a guard or in the pool; two branches with one number; a choice declared twice; `option` declared anew; one variable twice in a rule; a `match` that doesn't cover each case. It also takes a definition without a parameter, which nobody can call. In the other direction it refuses a site called `rule`, which the edition allows. (SOURCE: the results file.)

## Its folds

They do what they say. But each leaves its additions waiting, the very kind of loop that `LONG-LOOPS.md` advises against. For the sum to 40, INFERENCE from [fold.txt](results/fold.txt), where I wrote both loops in my form: 5,329 work and a record of 4.0 million bytes, against 5,726 work and 1.2 million bytes for the loop that carries the sum. Neither fold can leave early or carry a second value. With `f(n) = if n = 0 then … else …` as two lines, I see no need for them.

## Compared with my three

Lines without remarks and blank lines ([length.md](results/length.md); "names" counts sites and pool entries):

| Program | JSON | 0622 | my form | names to invent in 0622 | in mine |
|---|---:|---:|---:|---:|---:|
| sum | 119 | 23 | 6 | 18 | 0 |
| three guards | 248 | 49 | 14 | 46 | 6 |
| table (shelf 14) | 1,242 | 196 | 24 | 168 | 0 |

(The 0622 column has the loop of `sum` written out: its fold can't carry the sum. With another program, the fold needs one line.)

**One expression in each line isn't what a mathematician wants.** `d*q + r != n` is one thought and takes eight sites. Four of them only read a variable. Nobody has anything to say with their names, and a reader has to put the formula together again.

## What nesting costs

- **Price: nothing.** All 30 runs of the shelf from nested texts have the same ending, the same price and the same number of steps as before ([shelf-runs.txt](results/shelf-runs.txt)).
- **Record: 1 to 10 % longer**, because the names made by rule are longer than `s14`. The longest record of the shelf grows from 55 to 61 million bytes, near the limit of 64.
- **Order.** Operands run from left to right, a `let` before what follows it, as in the document. The brackets decide on price: `x + 1 + 2` costs 69 work for x = 5, `x + (1 + 2)` costs 65. That is so in every form; nesting only makes it less visible.
- **Names.** The writer no longer gives them, so a rule has to: next section.
- **The price beside the line.** One line now holds several priced steps. So the tool adds them up: `price` for one pass, `paid` from a record.

## Names, and a program that has a proof

SOURCE: the name of a site is in the document and in each line of the record. So **every changed name makes another program**, with another record, though ending, price and steps stay.

- In 0622 all names but a few are the writer's, so nothing else is renamed. The few: a new site `r_guard` turns the made name `r_guard` into `r_guard_1`; a parameter `a` in a fold does the same to its site `a`.
- In my form a name is the way from the nearest name that a person gave: `body-then-left`, or `r-is-left` inside `let r = …`. A `let` line and the next line after a guard add nothing to the way.

How many names change that the edit didn't touch? I added one thing at each place of my three programs and ten of the shelf ([names.txt](results/names.txt), `checks/names.py`):

| Added | my rule | numbered from the top | the bare way from the top |
|---|---:|---:|---:|
| a `let` line | **0** of 25,925 | 2,083 | 1,090 |
| a guard | 136 | 2,083 | 1,090 |
| `… + 0` around something | 827 of 69,179 | 7,108 | 839 |

The 136 are later guards, which are counted. The 827 lie inside what was wrapped. Whoever must keep them writes the name: `small:if r >= d then no`.

**What follows for a program with a proof.** The document changes with *any* edit, so the theorem about the old document says nothing about the new one: with every form it has to be checked again. What matters is whether the proof can be used again.
- SOURCE: the rules in `LoomE3/Rules.lean` hold for a site of any name (`computes_loc {P env s i v}`, `computes_add {P env s l r …}`), and variables are numbers there.
- INFERENCE: so a proof about value and price goes through with other names, unless it writes them down. A claim about single lines of the record ("stopped at `main.sum`") has to be changed. Lean was NOT RUN here.
- PROPOSED: the document stays what is proved and archived. The text is a way to write it. When a proof is finished, keep the document's digest beside the text; with a newer tool compare the digest first.
