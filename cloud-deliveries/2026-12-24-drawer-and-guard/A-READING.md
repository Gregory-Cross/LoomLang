# A, the ten small definitions

SOURCE, read and run here, unless marked. Lean 4.34.0, the evaluator of edition 4 built with OCaml 4.14.1.

## The statements: right

- **Any program, any place, any name:** yes. `P`, `f` and `name` are free; the only condition is that place `f` holds this definition. No other definition, choice or admission is asked for. Arguments are any values.
- All ten, with every definition of A written out and the ones for division as x = y·q + r, r < y, follow from A's theorems in a few lines: [Unfolded.lean](use/Unfolded.lean). Only Lean's three axioms.
- The definitions that `drawer.py` writes are those of the theorems: all ten, each put in twice, at places 1 to 20, read by the reader of `E4-shelf` ([SameText.lean](use/SameText.lean); two exchanged sites are seen).
- **Compared with [what I wanted](BEFORE.md) for `le`, `quotient` and `max`:** the answer is said for both outcomes, equal numbers, b = 0 and wrong kinds. Missing: the price, and that a *call* in the middle of a run ends so. The statement is about `P.value`, which speaks only of runs that return.
- **The price:** the ten theorems say nothing. For `bit` and `mask` four more theorems give it exactly, inside any run, without the call. For the other eight there is only a formula on a page. It is right as far as I tried: written anew, it agrees with the evaluator on 400 of 400 random calls, 73 of them with none ([prices.py](drawer/prices.py)). Not proved.
- A copy with other names for its *sites* isn't covered. The shelf's own lemma `ev_ask` is freer: any sites.

## Use: the drawer saves nothing

On ⟨a, b, c⟩: the least multiple of b that isn't below a, or c if that is larger; none if b = 0 or one is no number. With `quotient`, `mul` and `max` of the drawer; with the operations written out; and with one plain `larger` ([make.py](use/make.py), [Use.lean](use/Use.lean)). One theorem for each, on any input and any run, with the same words.

| | With the drawer | Written out | With a plain `larger` |
|---|---|---|---|
| sites | 98 | 37 | 38 |
| ⟨10, 4, 3⟩: work, construction | 393, 30 | 306, 20 | 308, 20 |
| ⟨1000003, 1021, 5⟩ | 1059, 86 | 858, 76 | 860, 76 |
| proof, lines | 14 | 14 | 20, of them 6 for `larger` |
| lines of the drawer under it | 180 for all ten | 0 | 0 |

The meaning of the result, "least multiple", takes the same 10 lines each time. The price can't be had from the drawer's theorems at all.

## The option

**It carries nothing.** In Loom an operation on a wrong value gives none already, and so does a `case_of` whose subject is none. So a plain `mul(x, y)` gives the product or none, and needs no guard, no case and no condition in its theorem. Only b = 0 is different: `divmod` gives ⟨0, a⟩.

- `mul`, `bit`, `mask`, `quotient` and `remainder` are one to three operations. Written in place they need no definition.
- `eq`, `lt`, `le`, `min` and `max` need one, since a `case_of` can't be an operand. The shelf has `eq`, `lt` and `le` in 09, 11 and 13 already, with `truth`, the same text three times, and each has its value in **one line** from `ev_ask`.

**No program on the shelf would get shorter or cheaper.** With the drawer's `eq`, `lt` and `le` behind their own, 09, 11 and 13 give the same answers for 39 to 62 % more work ([shelf.txt](drawer/shelf.txt)). The programs 08, 10 and 13 of edition 4 have their products as a bare `mul` of three sites; the drawer's has 17.

**A drawer of plain ones** would be the better one, and needs no condition. But it would hold three definitions that are there and two that take six lines. Not worth a folder.

## The script

| Case | What it does | Same meaning? |
|---|---|---|
| a name that is taken | takes `bit_1`, and says so | yes, also the record |
| a definition put in twice | `bit`, then `bit_1` | yes, also the record |
| edition 3, the five comparisons | puts them in; its theorems are of edition 4 | yes |
| **edition 3, the five others** | writes the file, says all is well, exit 0 | **no: the evaluator refuses the whole program** ("unknown E3 primitive") |
| missing or wrong parts, a pool that goes in a circle | stops with a Python error, writes nothing | yes |
| a number twice in the pool, a wrong width, a missing site | goes through | the same refusal as before |

On the shelf ([insert.py](drawer/insert.py)), 06, 07, 09, 11, 13 and 14 on both editions, 120 insertions: 90 end the same at the same price; the 30 others are the five on edition 3. **The record isn't always the same:** in program 07 the name `["builtin", "empty-tuple"]` becomes `drawer_0`, because the script adds ⟨⟩ to the pool. A's page doesn't claim it; it should have said that it happens.

## What goes in

**Nothing of the drawer**: no definitions, no theorems, no script. Instead one passage for the page [Write a program](patches/3-page.patch), for either edition: `larger` and `less` to copy, and why neither a test nor an option is needed. The check of the pages runs both on eight pairs: 115 as printed. Two faults planted, the branches exchanged in each: two lines wrong each time.

Keep on its branch: the price formula and the four theorems on `bit` and `mask`. Look again when a second program of edition 4 needs the price of one of the ten.
