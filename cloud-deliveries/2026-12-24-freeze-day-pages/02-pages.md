# The pages: patch 01, the visitors, `bring.py`

SOURCE unless marked. Tree: main `8ba9ad83` with the eight patches of `last-lines-four`.

## 1. The base on the day after the freeze, against patch 01

[01-base-walk.md](01-base-walk.md) was written by a fresh reader who saw neither A's patch nor any other branch. I had already opened A's patch when I sent for it, so the independence is that reader's and not mine.

| | Found on the base | What 01 does |
|---|---|---|
| False | 8 places | cures 7. **Missed:** `examples/README.md` says of any program of the shelf that the browser can open its start. It refuses program 15 |
| Misleading | 9 | cures README 7, 36, 50 and MESSAGES 40, 79. RECORD 55 becomes true, since the price list now has the seven. **Missed:** `docs/spec/README.md` leads whoever looks for the rule of a product to trial pages that don't hold for edition 4 |
| Silent | 15 | cures WRITE, SHEET 92, RUN, MODEL, the page of program 15, README 55. **Missed:** MESSAGES 62, CHECK-A-RECORD, the link at "edition 4" on the shelf, the evaluator's README |

*Changed without need:* only the new sentence in LONG-LOOPS on the bytes of a line has nothing to do with the freeze. Its numbers were a little off: "2,500 bytes or more" (that page's own second loop has 2,430) and "10 to 30" steps a round (its two loops have 16 and 21). The date of edition 3's freeze goes; its FREEZE.md has it.

My patch 03 mends the missed places that a visitor meets. Left open: `playground/README.md` (an outside contribution; "Profiles of earlier editions are refused" is true of `a4-pair` too), `reference/lean/E4/README.md:131` ("mended in the newest edition"), WHERE-TO-PICK-UP, DESIGN-EXPLAINED.

## 2. Patch 01 against edition 4's page

- **Formulas.** I worked each one out by hand from table E4-b (w = a + b + R + T + γ): all are the table's, only gathered. Then the numbers: ten pairs for each operation, twelve for the shifts, with 0, 255/256, 2^40 and 2^64: **74 of 74 prices and results agree** ([results/prices.txt](results/prices.txt)). With a planted 6 for the 5 in the product all ten products differ.
- **Edition 3.** `add`, `sub` and `compare` on the same ten pairs, `tuple`, `case`, `length`, `get` once or twice each: the same price under `a3b-pair` and `a4-pair`, and the sheet's. So "nothing above gets another price" holds where I tried it, and E4-a says it for all 25 rows.
- **Examples.** 6 · 7 costs 79 / 6, 17 by 5 costs 95 / 7: right. A `divmod` may stand in a `get`: it runs.
- **Messages.** 15 small starts ([results/pages.txt](results/pages.txt)): what the page says of each comes out, also "with E3 in it, under edition 4 too".
- **Links.** 162, two dead: both lead to edition 4's FREEZE.md, which the freeze brings. With a stand-in there, none.
- **Slips:** a blank before a comma in README; the two numbers in LONG-LOOPS.

## 3. A's lean, tried on two visitors

Both got only the front page with 01 and 02, and tasks that name no edition. Models, not people.

| Task | What the visitor did |
|---|---|
| a · b mod n with 40 digits, at most 40,000 work: needs edition 4 | noticed both editions at README line 7, took `a4-pair` in spite of "Begin with that one", foretold some 38,800 work from the sheet, paid 38,764. First version right |
| largest and second largest of a list: needs nothing | noticed them at the same line, took edition 3 because of "Begin with that one", first version right, and could say that a friend without Linux can open the file in the browser |

**The lean holds.** The recommendation holds nobody back who needs the other edition. Two visitors are a trial, no measurement.

## 4. `bring.py` for somebody who wants a false yes

Eight careless files ([tools/eight.py](tools/eight.py), [results/eight.txt](results/eight.txt)). In seven, the checker says **`shown` to a claim that is false for the owner**. That is right by its own page: it judges the file.

| File | Would a tired reader notice in "Read as"? |
|---|---|
| 1. two roads typed one way only | **yes**: "2 lead ONE way only" names them |
| 2. a road forgotten | no: 7 roads, all tidy. Only a count would tell |
| 3. 20 typed for 2 | no |
| 4. start and end exchanged | perhaps: "Start: 4. End: 1" |
| 5. one road in hours, the rest in minutes | no |
| 6. a name on the wrong point | no; the names make it look right |
| 7. one slip among 79 edges | **yes**, only because the slip parts the two ways. Then the run itself gives `No answer: stdout-cap` |
| 8. a minus sign forgotten | no |

INFERENCE: the reading back catches slips that break the symmetry of a road, two of eight here.

**Allowances.** 34 problems at the edges of what is allowed: no edge, loops, 3,000 points, 2,000 edges, numbers of 300 digits, minus signs, certificates that fail only at the last edge ([results/allow.txt](results/allow.txt)). None needs more than 47 % of what it gets. So `Stopped` doesn't happen; it isn't proved. **What does stop is the record:** 30 points and 59 edges already write 68 MB, more than `run.py` keeps. So `bring.py` takes 5,000 lines, and the normal command ends at about 60.

**Tests.** I took out each of its 52 one-line statements, one at a time ([results/lines.txt](results/lines.txt)): 46 noticed. Unseen: that a point of `path` must be a whole number (`2.0` goes through, with no wrong answer), and the whole command itself (five statements; its test calls `convert` only). `check_pages.py` does run the command. My patch 02b tests both: 52 of 52.

## 5. Is 02 worth its lines? No: a page does nearly as much

| | 02 | 04, my page alone |
|---|---|---|
| Lines | some 300, of them 81 script and 101 test | some 100, no code |
| The owner writes | two files | one file |
| What it does for the owner | turns points into the places of edges, sets the marks and the allowance, reads the map back | nothing; the page says how |
| False yes | 7 of 8 files | the same 7: neither knows the owner's map |
| Size | takes 5,000 lines, but above about 60 edges the normal command gives no answer | the same limit, at which a list by hand is still possible |

A fresh visitor of a small kind got only my page, a map of seven towns in words with one-way roads, and a colleague's claim: right at the first try, `shown` for 18, `nothing shown` for 17. It listed sentences that were unclear; four are mended, and nobody has read them since.

*For 02 speaks:* solutions that come out of another program in the DIMACS form, and patches `03-equations` and `04-network` of `first-hour`, which build on it. If they are taken, take 02 with 02b. Take 02 or 04, never both.
