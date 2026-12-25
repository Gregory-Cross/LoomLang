# 8. A page for a language model

*How do I get a language model to write a Loom program for me?*

Give the model everything below the line, then your task. Save its answer as `my.json` in the folder `LoomLang`, and run it [as on page 1](RUN.md). ⟦!1⟧This page says again what pages [2](WRITE.md) and [6](SHEET.md) say, because the model gets nothing else.⟦/⟧⟦1⟧This page says again what pages [2](WRITE.md) and [6](SHEET.md) say, because the model gets nothing else. ⟦/⟧⟦1&!2⟧If the answer has `a4-pair` in it, it is a program for edition 4: run it on Linux, since the browser refuses it.⟦/⟧⟦2⟧If the answer has `a4-pair` in it, it is a program for edition 4, which the browser and the evaluator on Linux both run.⟦/⟧

Test what you get with inputs whose answer you know. A model can get this wrong, and a program that runs isn't yet a right one.

---

⟦!1⟧Write a program in Loom, edition 3. ⟦/⟧⟦1⟧Write a program in Loom. ⟦/⟧Answer with one complete JSON document like this one, and nothing else. It counts x down to 0 and gives the pair of 0 and the old x. For x = 3 the result is `⟨0,3⟩`.

```json
{
  "batch": "mine", "start": "example",
  "context": {
    "admission": "A0", "admission_map": "M0", "build": "B0",
    "descriptors": {"canonical": "K0", "hash": "H0", "profile": "a3b-pair"},
    "export": "b", "program": "P0", "schedule": "no-external-interruption", "scope": "serial-root"
  },
  "pool": {"zero": 0, "one": 1, "three": 3},
  "admissions": {"input": "three"}, "offered": ["input"],
  "grant": {"W": 1000000, "C": 100000},
  "declarations": [],
  "program": {
    "entry": "main",
    "definitions": {
      "main": {
        "parameters": ["x"], "root": "low",
        "sites": {
          "low": ["let", "down", "pair"],
          "down": ["call", "count", ["x1"]],
          "x1": ["local", "main.x"],
          "pair": ["tuple", ["got", "x2"]],
          "got": ["local", "main.low"],
          "x2": ["local", "main.x"]
        }
      },
      "count": {
        "parameters": ["n"], "root": "look",
        "sites": {
          "look": ["case_of", "test", "order", [[1, "done"]], "next"],
          "test": ["prim", "compare", ["n1", "z1"]],
          "n1": ["local", "count.n"],
          "z1": ["literal", "zero"],
          "done": ["literal", "zero"],
          "next": ["call", "count", ["less"]],
          "less": ["prim", "sub", ["n2", "o1"]],
          "n2": ["local", "count.n"],
          "o1": ["literal", "one"]
        }
      }
    }
  },
  "selection": ["main", "low", 1], "builtin_pool": []
}
```

⟦!1⟧**Change only** `pool`, `admissions`, `grant`, `declarations` and `program`. ⟦/⟧⟦1⟧**Change only** `pool`, `admissions`, `grant`, `declarations` and `program`, and `profile` in one case: it is `a4-pair` if your program uses `mul`, `divmod`, `shl`, `shr`, `and`, `or` or `xor`, otherwise `a3b-pair`. ⟦/⟧`main` takes one input; several values come as one tuple. `W` and `C` are allowances for work and for newly built values; those above are enough for most small tasks. Leave `selection` as it is, even if your program has no site `low`.

**Values.** Whole numbers from 0, of any size; tuples; cases of a choice. There are no negative numbers, fractions, texts or truth values. In the pool: `5`, `["tuple", ["five", "two"]]`, `["case", "option", 2, 1, "five"]` (choice, how many cases it has, which one, content). Tuples and cases name other pool entries. No two entries may have the same value. Built-in choices: `option` with 2 cases, `order` with 3, `truth` with 2. Declare your own: `"declarations": [["colour", 3]]`.

**A site** is one expression under a name. It isn't a variable. Each site is used in exactly one place, and every site is used. To read a value twice, write two sites. In the table, a, b, i, p, q, r and t stand for names of sites. No site has the name of a parameter of its definition.

| Expression | Gives |
|---|---|
| `["local", "main.x"]` | a parameter, written with its definition |
| `["literal", "one"]` | a pool entry; never a number itself |
| `["prim", "add", ["a", "b"]]` | the sum |
| `["prim", "sub", ["a", "b"]]` | the difference, or 0 if b is larger |
| `["prim", "compare", ["a", "b"]]` | `order.0` less, `order.1` equal, `order.2` greater |
⟦1⟧| `["prim", "mul", ["a", "b"]]` | the product (`a4-pair` only, like the next three rows) |
| `["prim", "divmod", ["a", "b"]]` | the tuple ⟨quotient, remainder⟩; for b = 0 it is ⟨0, a⟩ |
| `["prim", "shl", ["a", "b"]]`, `["prim", "shr", ["a", "b"]]` | a · 2^b; a without its b lowest binary digits |
| `["prim", "and", ["a", "b"]]`, also `"or"`, `"xor"` | digit by digit on the binary digits. Not for `truth` |
⟦/⟧| `["tuple", ["a", "b"]]`, `["tuple", []]` | a tuple |
| `["length", "t"]` | how many fields, as a number |
| `["get", "t", "i"]` | field i, counted from 0 |
| `["case", "option", 1, "a"]` | the case `option.1` with content a |
| `["let", "a", "b"]` | b. In b, `["local", "main.s"]` reads the value of a, where s is the name of this `let` site |
| `["call", "count", ["a", "b"]]` | another definition, or the same one, with exactly its number of arguments, at least one |
| `["case_of", "a", "option", [[0, "p"], [1, "q"]], "r"]` | p for `option.0`, q for `option.1`, otherwise r. Only the chosen one is run |

**Rules that are easy to miss**

- In `case_of`, r may be `null` if every case has a branch. r is taken only for the other cases of the *named choice*. If a is a number, a tuple or a case of another choice, no branch is run, not even r, and the result is *none*, `option.0(⟨⟩)`.
- Inside the first branch written in the `case_of` at site s, `["local", "main.s.b0"]` is the content of the case; `b1` in the second. The number is the place in the list, not the number of the case.
- *None* is also what you get from an operation on the wrong kind of value, and from `get` with a wrong position. So `length` tells a tuple from other values.
- A `case_of`, or a `let` that ends in one, can't be an operand of `prim`, `length` or `get`. Put it into a definition of its own and call that, or bind it with `let` first. A `call` may stand anywhere.
⟦!1⟧- There is no multiplication and no division, and no expression that repeats something. ⟦/⟧⟦1⟧- No expression repeats something. ⟦/⟧Let a definition call itself with something smaller, and stop at 0 or at the end of the tuple.

Before you answer, check: every site is used once; every literal is in the pool; every call has the right number of arguments; the smallest inputs, 0 and `⟨⟩`, end.
