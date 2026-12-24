# The pages on the day of the freeze

## Edition 3 or 4 for a new visitor? Edition 3 first, and edition 4 named at once

PROPOSED. My lean, with reasons:

1. **It costs nothing to begin with 3.** Every program for it runs on edition 4 with the same result and price (SOURCE: E4-a; the six start documents of `docs/start` run so, `results/old-files-on-4.txt`). The way over is one word, `a3b-pair` to `a4-pair`.
2. **The first minute is in the browser,** and the playground refuses edition 4 (`results/playground.txt`). Whoever begins with 4 loses the only view that shows the steps, and everybody who has no Linux.
3. **What hurt the visitors wasn't edition 3 but silence.** Before the patches both found edition 4 by looking through folders. After them a visitor of the small kind took it from line 7 of the front page and used it for both tasks.

*Against it:* a new visitor writes loops where one word would do, and a language model does so without asking. So MODEL.md no longer names an edition: it lists all operations and lets the program decide. That is the one place where edition 4 is on equal terms.

*When to look again:* as soon as the playground runs `a4-pair`. Then reason 2 falls, and I would make 4 the one to begin with.

*Other answers that I looked at.* Edition 4 first: departs from "nothing to install", see 2. Asking the visitor to choose at the door: nobody can, before the first program. Two sets of pages: every later change twice.

## The patches

| Patch | On what | What |
|---|---|---|
| `01-two-editions` | main and the eight patches, **after row 16 of DAY.md**: it links to edition 4's FREEZE.md | README, RUN, WRITE, LONG-LOOPS, MESSAGES, SHEET, MODEL, the page of program 15: 46 lines more, 23 less |
| `02-your-own` | 01 | `examples/bring.py`, `test_bring.py`, the page `docs/start/YOUR-OWN.md` with an example, one paragraph each on the front page, on the shelf and in WRITE.md. **Works on the base**, with program 09 |
| `03-equations` | 02 and `good-for` 01, 02 | the form for program 17 |
| `04-network` | 03 and `honest-rivals` 03 to 05 | the form for program 18 |

Nothing on either edition's own page. The new section of SHEET.md has the prices of the seven operations as short formulas. They are mine, worked out from table E4-b; 1,050 prices and results agree with the evaluator, and a planted 6 for a 5 shows (`tools/sheet.py`). One was wrong at first, `shr` by 0 or 1, and the check found it.

**What waits for the branches:** 03 and 04 only. If `proth-and-parity`'s program 17 is taken instead of `good-for`'s, 03 needs another last line: that program takes the rows as numbers. If the numbers of the folders change, the names in `bring.py` and on the page change with them. 01 and 02 also stand under `proth-and-parity`'s two shelf patches and under `count-flow-shelf`'s `after-17/01` to `03` and `good-for`'s page: all apply (only that was tried there). If the page EDITION-4.md is taken, one link to it from SHEET.md's new section would be good.

## A's patches, one by one

| A's change | |
|---|---|
| WRITE: "Loom ... can't multiply" is true of edition 3 only | taken, in fewer words |
| SHEET: "newest" goes; `profile` also knows `a4-pair` | taken |
| MESSAGES: the third profile; `case_of` also under `a4-pair`; a missing profile isn't always `a3b-pair` | taken |
| "proposed Edition 4", "not frozen or installed yet" | false on the day: out |
| the seven prices are in WORDS.md | **wrong**: that page has worked examples and no formula, and a visitor lands in 46 KB for implementers. Hence my section in SHEET.md |
| R2, `missing-operation-row`: "E4-only primitives need `a4-pair`" | **wrong place**: `mul` under `a3b-pair` gives `unknown E3 primitive` |
| the row `unknown E3 primitive` still sends the reader to a loop | the cure is one word. And a misspelt word under `a4-pair` gives the same message, which A didn't see |
| MODEL: give the model both pages of edition 4 as well | not taken: five rows of a table do |
| MODEL, R2: "Neither edition has an expression that repeats something" | taken in meaning |
| nothing on README, RUN, LONG-LOOPS, the shelf | A wasn't given the front page |
