# 2. The five decisions in the Lean text

The page is `compiler/m2/editions/E4/EDITION.md` of claude/cloud-2026-12-23-edition-four at `1e2c98c`, SHA-256 `70538a71…9a1a9`. Its patches 1 to 9 on 4f07c55 give the tree `5840335…`, as its INSTALL.md says. I worked from there.

| Decision | In the text | Proved | Planted fault, and who notices it: [logs/twelve.txt](logs/twelve.txt) |
|---|---|---|---|
| 1. `and`, `or`, `xor`: R+1 steps | `bitSteps`, unchanged; no longer called open | `bitwise_steps_enough`: down to the leading digit and up again are R+1 places, for all numbers | 1 |
| 2. quotient, remainder, tuple | unchanged; no longer called open | `division_event`, as before | 2 |
| 3. no room for the buffer: incomplete | not modelled; named in OPERATIONS.md, README.md, THEOREMS.md and beside `divmodQuote`, with the sentence of the page | nothing | 3 |
| 4. range from max(5, a−b+4) | `divmodQuote`, by range.patch | `div_exact`: exactly these constructions occur, but 7 at widths 3 and 2; `divmod_attained` | 4 |
| 5. short division: R in place of 2R | `divmodQuote`, one factor | `short_steps_enough` | 5 |

## What the text claims about steps

`Steps.lean` writes the steps of the short division as a list, made from the width of the dividend alone, as section 1 of DIVISION-PRICE.md has them. For all x and y with fewer digits in x: the list has a+4 = R entries, none twice; the digits that it reads, put back at their places, are x mod y; x / y is 0; the places are those of the page's table; each entry forms one cell, and the cells are the construction that is paid; the work is a+b+R+T and the length of the list.

That one entry is one step is the page's unit. It can't be proved, and the text says so. For the long division γ stays a number: the page has its proof in words, Lean doesn't.

## The stored answers

Made anew with the evaluator of the tree above (OCaml 4.14.1, Linux). Before that the old answers were compared with it: 21 differences, 18 from decision 5 and 3 from decision 4, as `5-CHOICES.md` of the last delivery had foretold, and no other.

Twelve documents with a short division got a smaller grant (by a+4), so that they still show what they are named for: "one unit short", "paid to the last unit". The other 293 are the same bytes. [tools/regrant.py](tools/regrant.py)

| Compared with | Documents | Differences |
|---|---|---|
| stored answers, and the evaluator asked again | 305 | 0 |
| edition 3's documents, stored and asked again | 132 | 0 |
| **new:** the frozen records of edition 4's own test set (check 9) | 552 | 0 |

The records of that set come from a writer that was made from the page alone, so check 9 is the more independent one.

## What must be compared again

Nothing, if the page is installed with the digest above. Check 2 says so by itself. If its bytes change before the freeze: checks 1, 2 and 9, and read what changed; if the evaluator changes too, `checks/later.py --evaluator`.
