# Write a program as text

*PROPOSED. How do I write a program of my own, without JSON?*

You write a text. The tool `loomtext.py` turns it into the document that Loom reads. A whole program:

```text
# 1 + 2 + ... + n, carrying the sum along

main(n) = sum(n, 0)

sum(n, so_far) =
  if n = 0 then so_far
  else sum(n - 1, so_far + n)

input 10
grant 5000 500
```

`main` is where the program begins. It takes one input; several values come as one tuple, `input <12, 18>`, also with tuples inside. `grant` gives the two allowances, work and construction. If one runs out, the run stops and says where; then give more. A round of a small loop costs about 100 to 200 work. Any text editor will do.

```sh
python3 loomtext.py doc sum.loom > sum.json     # the document; run it like any start
python3 loomtext.py price sum.loom              # what a line costs when it is run through once
python3 loomtext.py paid sum.loom record.jsonl  # what each line did cost in a run
```

## What you can write

| Write | It means |
|---|---|
| `7` | a whole number from 0, any size. No negative numbers, no fractions |
| `a + b`, `a - b` | sum; difference, **or 0 if b is larger**. Beside each other they need parentheses: `(a - b) + c` |
| `a*b`, `divmod(a, b)`, `shl` `shr` `and` `or` `xor` `(a, b)` | only with a line `edition 4` at the top. `divmod` gives the pair `<quotient, remainder>` |
| `<a, b>`, `<>` | a tuple, the empty tuple |
| `t[i]`, `length(t)` | field i, counted from 0; how many fields |
| `truth.1`, `option.0` | a case of a choice without content; results show it as `truth.1(⟨⟩)`. Built in: `option` with 2 cases, `order` with 3, `truth` with 2. Yours: a line `choice leaf 3` |
| `option.1(a)` | a case with content |
| `f(a, b)` | a definition, called. It may call itself: that is how one writes a loop |
| `compare(a, b)` | `order.0` less, `order.1` equal, `order.2` greater |

**Several lines.** What belongs together begins in the same column.

```text
main(input) =
  let n = input[0]              # a name for a value, from here on
  let d = input[1]
  if d = 0 then truth.0         # a guard: if it holds, this is the answer ...
  if n >= d then truth.0        # ... if not, the next line goes on
  truth.1
```

Lines with `let` and guards may follow each other in any order. The last line is the answer; it may be a call.

- An `if` asks one question: `= != < <= > >=` between two numbers, or `x is option.1(v)`, which also names the content `v`, or `x is not truth.1`. There is no "and": write two guards.
- With `else` it gives one of two values, and may stand inside an expression: `f(if a = 0 then 1 else a)`. As an operand of `+`, `-`, `*`, `compare`, `length` or `[ ]` it can't stand. Give it a name with `let` first.
- For more than two cases:

```text
  case x
    leaf.0(v) -> v
    leaf.1    -> 0
    else      -> 1
```

**A definition by rules** has several lines with a case on the left. The first line that fits counts; if none fits, the run ends as a failure.

```text
last(option.0, old)    = old
last(option.1(v), old) = v
```

**A constant** is a name without parentheses, in column 1: `yes = truth.1`.

## Good to know

- **Brackets build, and building is paid.** `leaf.1(0)` and `<1, 2>` form a value each time. A number, `truth.1` and a constant are only looked up, for 1 work.
- If a value isn't of the kind that a question expects, no branch is taken, not even `else`: the answer is *none*, `option.0(⟨⟩)`. So it is with a sum of a tuple, or a position outside the tuple. No message warns you.
- A loop has to end: count down to 0, or go up while `i < length(t)`.
- A name stands for one thing in a definition. Each new definition begins in column 1, everything else further right. `#` begins a remark.
- If a text is refused, the message names the line.
