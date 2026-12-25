# Ten patterns to copy

*I know what I want to compute. How is that written in Loom?*

Ten small shapes that programs are made of, in the order in which you will want them. Each is a whole file that runs. Open it in the [playground](../../playground/README.md) with **Open a file** and press **Forward**, or run it on Linux from the folder `LoomLang`; [Run it](RUN.md) says how to get there. You need [Write a program](WRITE.md) first: it explains the parts of a file.

```sh
python3 reference/ocaml/linux-quickstart.py ../loom-linux run docs/start/patterns/01-compute.json
```

```text
Result: 13
Paid in all: 78 work and 8 construction.
```

To make one your own, copy it and change the pool and the sites. **One value, one name:** if 0 is in the pool as `zero` and you want 0 as the input, write `{"input": "zero"}` in `admissions`. A second name for 0 is refused (`two pool references hold one natural`). The first line of each pattern says in words what it computes. These words are no Loom, only the JSON is. Of the JSON you see the lines that are new; look at the whole file before you copy. The files allow 10,000 work and 1,000 construction, far more than they need. They are written for edition 3, and give and cost the same in edition 4.

## 1. Compute from the input

`main(x) = x + x + 1`, [01-compute.json](patterns/01-compute.json)

```json
"more": ["prim", "add", ["twice", "o"]],
"twice": ["prim", "add", ["x1", "x2"]]
```

An operation names two sites, and each of them may be an operation again. `x1` and `x2` both read x: each site is used in one place, so reading x twice takes two sites.

## 2. Choose

`main(x) = if x < 10 then 10 else x`, [02-choose.json](patterns/02-choose.json)

```json
"look": ["case_of", "test", "order", [[0, "t2"]], "x2"],
"test": ["prim", "compare", ["x1", "t1"]]
```

There is no `if`. `compare` answers 0 for less, 1 for equal, 2 for greater, and `case_of` goes on by the answer: here with `t2` for 0, and with `x2` for every other. For "equal" write `[[1, …]]`, for "greater" `[[2, …]]`, for "at most" two pairs, `[[0, "a"], [1, "b"]]`. Only the chosen branch is run and paid. If x is no number at all, no branch is taken: see [the trap](#the-trap-none-is-silent).

## 3. Take several inputs

`main(p) = p[0] − p[1]`, [03-two-inputs.json](patterns/03-two-inputs.json)

```json
"both": ["tuple", ["a", "b"]]
```

```json
"first": ["get", "p1", "i0"], "p1": ["local", "main.p"], "i0": ["literal", "zero"]
```

A program takes one input. Several go in as one tuple. It is made in the `pool` (first block, `a` and `b` are pool names) and taken apart in the sites (second block) with `get`, which counts from 0. A place that isn't there gives none, without a word: see [the trap](#the-trap-none-is-silent). Mind the subtraction, `["prim", "sub", …]`: it stops at 0. If the second number may be larger, compare first.

## 4. Compute once, use twice

`main(x) = let s = x + x in ⟨s, s + s⟩`, [04-once.json](patterns/04-once.json)

```json
"s": ["let", "twice", "pair"],
"s1": ["local", "main.s"]
```

`let` computes `twice` and goes on with `pair`. In all of `pair` the value goes by the name of the `let`'s own site, `main.s`. The `let` is free, and the addition is paid once. The result shows how to give back two values: as a tuple.

## 5. Write a definition of your own

`main(x) = larger(x, 10) + 1`, [05-definition.json](patterns/05-definition.json)

```json
"big": ["call", "larger", ["x1", "t"]]
```

`larger` is pattern 2 with two parameters. It must be a definition here: a `case_of` can't stand inside an addition, a comparison, a `length` or a `get`, but a call can.

## 6. Repeat, and carry the total

`main(x) = sum(x, 0)` and `sum(n, total) = if n = 0 then total else sum(n − 1, total + n)`, [06-repeat.json](patterns/06-repeat.json)

```json
"look": ["case_of", "test", "order", [[1, "done"]], "again"],
"again": ["call", "sum", ["less", "newtotal"]]
```

A loop is a definition that calls itself. What changes from round to round is a parameter. The call comes last, so nothing waits for it. `n + sum(n − 1)` gives the same, but there each round waits for all later ones: [what that does to a long loop](LONG-LOOPS.md#when-the-list-is-long).

## 7. Walk through a list

`walk(t, i, best) = if i < length(t) then walk(t, i + 1, larger(best, t[i])) else best`, [07-walk.json](patterns/07-walk.json)

```json
"look": ["case_of", "test", "order", [[0, "again"]], "done"],
"test": ["prim", "compare", ["i1", "count"]],
"count": ["length", "t1"]
```

The largest number of a list: patterns 3, 5 and 6 together. Ask first whether there is an entry at i, then read it. The empty list gives 0, the value that `best` begins with. To count entries instead, put a `case_of` where `newbest` stands that adds 1 or passes the old count on.

## 8. Stop at the first hit

`place(t, w, i)`: the first place, from i on, where w stands in the list t, [08-first-hit.json](patterns/08-first-hit.json)

```json
"look": ["case_of", "test", "order", [[0, "read"]], "none1"],
"read": ["case_of", "same", "order", [[1, "found"]], "again"],
"found": ["case", "option", 1, "i3"]
```

One choice inside another: is there an entry, and is it the one? The answer is `option.1(2)` for place 2 and `option.0(⟨⟩)` for nowhere. Don't answer 0 for nowhere, because 0 is a place.

## 9. Take a labelled answer apart

`main(p)`: the place counted from 1, and 0 for nowhere, [09-take-apart.json](patterns/09-take-apart.json)

```json
"look": ["case_of", "ask", "option", [[1, "count"]], "nowhere"],
"count": ["prim", "add", ["found", "o"]], "found": ["local", "main.look.b0"]
```

`case_of` opens an answer of pattern 8. In the branch for case 1, `main.look.b0` is what the case holds: the site of the `case_of`, then `b0` for the first branch written.

## 10. Check what somebody claims, and say yes or no

"In this list, 2 stands at place 2": `main(c) = sure(compare(list[place], wanted))`, [10-check.json](patterns/10-check.json)

```json
"rules": [
  {"patterns": [["con", "order", 1, []]], "body": "y"},
  {"patterns": [["var", "other"]], "body": "n"}]
```

Checking one place costs 51 work. The search of pattern 8 costs 269 for the same list, and more the further back the number stands. That is what much of [the shelf](../../examples/README.md) does: somebody else searches, the program checks.

`sure` is a definition with rules in place of a root; it has parameters and sites like any other. In a pattern, `con` takes one case of a choice, here `order.1`, and its last part `[]` says that the case holds nothing; `var` takes anything. So the first rule turns "equal" into yes, `truth.1`, and the second turns *everything* else into no, `truth.0`. You need that because of the trap below. Such a no also covers a claim of the wrong form.

## The trap: none is silent

Read past the end of a list, or add a tuple to a number, and nothing is reported. The run goes on with `option.0(⟨⟩)`, **none**. A comparison with it gives none again, and a `case_of` over `order` then takes no branch at all, not even the last one. So a mistake can look exactly like the honest "nowhere" of pattern 8. If you get `option.0(⟨⟩)` and didn't expect it, step through the run in the playground and look for the first step that gives it.

## What each file answers

The first input of each is the one in the file. The second is worth a try.

| File | Input | Answer | Paid |
|---|---|---|---|
| `01-compute.json` | `6` | `13` | 78 work, 8 construction |
| `01-compute.json` | `0` | `1` | 52 work, 2 construction |
| `02-choose.json` | `6` | `10` | 35 work, 2 construction |
| `02-choose.json` | `12` | `12` | 44 work, 2 construction |
| `03-two-inputs.json` | `⟨17,5⟩` | `12` | 56 work, 4 construction |
| `03-two-inputs.json` | `⟨5,17⟩` | `0` | 54 work, 1 construction |
| `04-once.json` | `6` | `⟨12,24⟩` | 99 work, 12 construction |
| `04-once.json` | `0` | `⟨0,0⟩` | 59 work, 5 construction |
| `05-definition.json` | `6` | `11` | 75 work, 6 construction |
| `05-definition.json` | `12` | `13` | 84 work, 6 construction |
| `06-repeat.json` | `4` | `10` | 395 work, 30 construction |
| `06-repeat.json` | `0` | `0` | 31 work, 2 construction |
| `07-walk.json` | `⟨5,8,2,7⟩` | `8` | 448 work, 41 construction |
| `07-walk.json` | `⟨⟩` | `0` | 34 work, 3 construction |
| `08-first-hit.json` | `⟨⟨5,8,2,7⟩,2⟩` | `option.1(2)` | 269 work, 26 construction |
| `08-first-hit.json` | `⟨⟨5,8,2,7⟩,9⟩` | `option.0(⟨⟩)` | 460 work, 41 construction |
| `09-take-apart.json` | `⟨⟨5,8,2,7⟩,2⟩` | `3` | 299 work, 28 construction |
| `09-take-apart.json` | `⟨⟨5,8,2,7⟩,9⟩` | `0` | 461 work, 41 construction |
| `10-check.json` | `⟨⟨5,8,2,7⟩,2,2⟩` | `truth.1(⟨⟩)` | 51 work, 2 construction |
| `10-check.json` | `⟨⟨5,8,2,7⟩,2,9⟩` | `truth.0(⟨⟩)` | 29 work, 0 construction |

The run doesn't check that your input has the right form: give `06-repeat.json` a list, and it answers none.

Next: [write a long loop](LONG-LOOPS.md), or [read the record](RECORD.md) of one of these runs.
