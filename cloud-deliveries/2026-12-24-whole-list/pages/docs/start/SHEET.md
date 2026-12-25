# 6. ⟦!1⟧Edition 3 on one page⟦/⟧⟦1⟧Everything on one page⟦/⟧

*Which expressions are there, and what do they cost?*

A sheet to look things up in. An **edition** is one fixed set of rules and prices. ⟦!1⟧Edition 3 is the newest, and it is [frozen](../../compiler/m2/editions/E3/FREEZE.md): any change to its rules or prices makes a new edition. The rules stand in full on the [edition's own page](../../compiler/m2/editions/E3/EDITION.md), which is written for implementers. If this sheet differs from it, the sheet is wrong.⟦/⟧⟦1⟧Editions 3 and 4 are frozen: any change to their rules or prices makes a new edition. All of this sheet holds for both, but for [one section on edition 4](#edition-4-seven-more-operations). The rules stand in full on the editions' own pages, [3](../../compiler/m2/editions/E3/EDITION.md) and [4](../../compiler/m2/editions/E4/EDITION.md), which are written for implementers. If this sheet differs from them, the sheet is wrong.⟦/⟧

## Values, and how the pool writes them

| Value | In the pool |
|---|---|
| whole number from 0, any size | `7` |
| tuple: values in order, perhaps none | `["tuple", ["five", "two"]]`, with names of pool entries |
| case: a label with one value in it | `["case", "option", 2, 1, "five"]`: choice, how many cases it has, which one (from 0), content |

A number may also be written in binary, lowest digit first: `["natural", 3, "011"]` is 6. Two entries can't hold the same value. Three choices are built in: `option` with 2 cases, `order` with 3, `truth` with 2. You declare others in `declarations`: `[["colour", 3]]`. Results are written `⟨5,2⟩` for a tuple and `option.1(5)` for a case.

**None** is `option.0(⟨⟩)`. You get it where an operation makes no sense, such as adding a tuple.

## Expressions and prices

Capitals stand for names of sites. A price is work / construction, on top of the prices of the parts, which are paid first.

| Expression | Gives | Price |
|---|---|---|
| *(entering the program)* | | 1 / 0 |
| `["local", "d.x"]` | the value of a name | 1 / 0 |
| `["literal", "five"]` | a pool entry | 1 / 0 |
| `["let", A, B]` | B, in which this site's name stands for A | 0 / 0 |
| `["call", "d", [A, …]]` | a definition with its arguments, at least one | 1 / 0 |
| `["tuple", [A, …]]` | a tuple | s + j + 1 / j + 1 |
| `["length", T]` | how many fields | 1 + bits(j) / bits(j) |
| `["get", T, I]` | field I, from 0 | 2 + bits(i) / 0 |
| `["case", "option", 1, A]` | a case (without the count that the pool has) | h(A) + 2 / 2 |
| `["case_of", S, "option", [[1, B]], E]` | B if S is `option.1`, E if it is another case of `option`, otherwise none | 0 / 0 |
| `["prim", "add", [A, B]]` | the sum | a + b + 3(m + 1) + 4p / bits of the result |
| `["prim", "sub", [A, B]]` | the difference, or 0 if B is larger | 2a + b + 2(m + 1) + 4p / bits of the result |
| `["prim", "compare", [A, B]]` | `order.0` less, `order.1` equal, `order.2` greater | a + b + 4 + 4p, and 2m more if both have the same number of bits / 2 |

- **bits(n)** is the number of binary digits; bits(0) = 1.
- **a, b** are the bits of the two numbers, not the numbers. a belongs to the first operand. m is the larger of a and b, and p = bits(2(a + b + 2)).
- **h** is the bits of a number, and 1 for a tuple or a case. **j** is the number of fields, **s** the sum of their h. **i** is the position that `get` is given.
- **`case_of`** has no price of its own: you pay for the subject S and for the one branch that is chosen.
- **A call** costs 1 on top of its arguments. Entering the called definition isn't charged again.
- **None instead of an answer** has its own price and costs no construction: add, sub or compare with something that is no number, and get with a wrong position or kind, h + h + 1; length of something that is no tuple, h + 1.

Example, 5 + 2: a = 3, b = 2, m = 3, p = bits(14) = 4. Work 3 + 2 + 12 + 16 = 33. The result 7 has three bits, so construction is 3. The tuple `⟨3,2⟩`: s = 2 + 2 and j = 2, so 7 work and 3 construction. To compare 5 with 6: a = b = m = 3 and p = bits(16) = 5, so 3 + 3 + 4 + 20 + 6 = 36 work, and 2 construction.

⟦1⟧## Edition 4: seven more operations

Write `a4-pair` in place of `a3b-pair` as `profile`, under `descriptors` in `context`. Nothing else in the file changes, and nothing above gets another price. ⟦/⟧⟦1&!2⟧The browser doesn't run edition 4; [the evaluator on Linux](RUN.md#the-reference-evaluator-on-linux) does.⟦/⟧⟦2⟧[The browser and the evaluator on Linux](RUN.md) both run it.⟦/⟧⟦1⟧

| Expression | Gives | Price |
|---|---|---|
| `["prim", "mul", [A, B]]` | the product | ab + 5(a + b) + 8p / bits of the result |
| `["prim", "divmod", [A, B]]` | the tuple ⟨quotient, remainder⟩ | 3a + 4b + 10 + (a − b + 1)(b + 3) + 8p / 3 + bits of the two results |
| the same, if B has more bits than A | ⟨0, A⟩ | 3a + b + 8 + 8p / a + 4 |
| the same, if B is 0 | ⟨0, A⟩ | a + b + 4 / 3 |
| `["prim", "shl", [A, B]]` | A · 2^B: B zeros at the low end | a + 2b + 2r + 4·bits(2(r + 2)) / a + B, with r = a + 2^b − 1 |
| the same, if A is 0 | 0 | b + 15 / 1 |
| `["prim", "shr", [A, B]]` | A without its B lowest digits | a + 2b + 2r + 4·bits(2(a + 2)) / a − B, at least 1, with r = a − 2^(b−1), at least 1 (for B below 2: r = a) |
| the same, if b is more than bits(a) | 0 | a + b + 2 + 4·bits(2(a + 2)) / 1 |
| `["prim", "and", [A, B]]` | the digits that are 1 in both | a + b + 2k + 4p + 1 / bits of the result, k being the smaller of a and b |
| `["prim", "or", [A, B]]`, `"xor"` | the digits that are 1 in at least one; in just one | a + b + 2m + 4p + 1 / bits of the result |

a, b, m and p are those of the table before. Take the two results of `divmod` with `get`, at 0 and at 1; the `divmod` may stand in the `get` itself. A tuple or a case as operand gives none, for h + h + 1. Examples: 6 · 7 costs 79 / 6, and 17 by 5 gives `⟨3,2⟩` for 95 / 7. More of them: [what edition 4 adds](../../compiler/m2/editions/E4/WORDS.md).

⟦/⟧## Names in `local`

| Name | Stands for |
|---|---|
| `d.x` | parameter `x` of definition `d` |
| `d.s` | the value of the `let` at site `s` of `d` |
| `d.s.b0` | the content of the case, in the first branch written in the `case_of` at site `s`; `b1` in the second |
| `d.r0.v` | variable `v` of the first rule of `d` |

## Choosing

In `case_of`, the last part is taken when no branch fits. It may be `null` if every case has a branch. If the subject isn't a case of the named choice, the answer is none.

A definition can have `rules` in place of `root`, but not the one that `entry` names. They are tried in order at each call, and matching costs nothing:

```json
"f": {
  "parameters": ["p"],
  "rules": [
    {"patterns": [["con", "option", 1, [["var", "v"]]]], "body": "found"},
    {"patterns": [["var", "other"]], "body": "nothing"}
  ],
  "sites": {
    "found": ["local", "f.r0.v"],
    "nothing": ["local", "f.r1.other"]
  }
}
```

This one gives the content of `option.1(…)`, and anything else unchanged. There is one pattern for each parameter: `var` takes anything, `con` one case of a choice, with a pattern for its content or an empty list if that is `⟨⟩`. In a definition with rules, `local` reaches only these variables, not the parameters. If no rule fits, the run ends with a `failure`.

## How a run ends

- **A result.**
- **Stopped.** An allowance doesn't cover the next step. A price that uses up exactly what is left is still paid. Nothing is paid for the step that isn't covered. If both fall short, work is named.
- **No rule fits.** The call was paid.

A start that breaks a rule is refused before the run and pays nothing: [what the messages say](MESSAGES.md). Examples of each: [how a run can end](ENDINGS.md).

## The other members

| Member | What to write |
|---|---|
| `batch`, `start` | any two names; together they name the run |
| `context` | Copy it. `admission`, `admission_map`, `build` and `program` are labels of your choice. `canonical` must be `K0` and `hash` must be `H0`. ⟦!1⟧`profile` is the set of prices: `a3b-pair` has everything on this sheet, `a3a-pair` lacks `case_of` and rules. ⟦/⟧⟦1⟧`profile` chooses the edition: `a3b-pair` is edition 3, `a4-pair` is edition 4, and `a3a-pair` is edition 3 without `case_of` and rules. ⟦/⟧Leave `export`, `schedule` and `scope` as they are. |
| `offered` | the one name that `admissions` defines |
| `selection` | a definition, a site and a count: the one step on which the longer report `linked-exact` gives price and balance. The ordinary report ignores it. To get the longer one, add `linked-exact` at the end of the [`run` command](RUN.md#the-reference-evaluator-on-linux) and read the last line of the record. |
| `builtin_pool` | an empty list will do |

Next: [a shelf of small programs](../../examples/README.md).
