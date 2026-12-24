# Visitors who got only the address of the front page

SOURCE: their diaries in `results/diary-*.md` and their programs, which I ran again. Tasks and data: `results/tasks.txt`, `tour.json`, `list.json`. The visitors are models, not people, and wrote small Python scripts that make the files. Visitor 1 is of a large kind, 2 and 4 of a small one.

## Before any patch: main and the eight patches of edition 4

| | Visitor 1 | Visitor 2 |
|---|---|---|
| T1, greatest common divisor, 40 digits | edition 4, 65,881 work | edition 3, by subtraction, 321,903 work |
| T2, a power modulo n | edition 4, 289,714 | edition 4, 291,413 |
| T3, a checker of their own: is this round trip short enough? | edition 4, first try | edition 3, third version right |
| T4, how many different numbers among 300 | edition 4, 498,978 work, 73,099 lines | edition 3, second version, 6,288,957 work, 782,491 lines, 1.9 GB |

All eight last answers are right. Both trip checkers agree with the definition on 300 drawn claims, 212 of them false or damaged (`tools/tours.py`). An older version of visitor 2's said yes to 3 false claims and no to 6 true ones; its first test, the trip 0, 1, 2, ..., couldn't show that.

**How they came to edition 4.** Neither by a page. Both listed the folder `compiler/m2/editions`; one hint sent them there, the words "in edition 4" in the last row of the shelf. Both name the same false lines: README.md:11, SHEET.md:5, WRITE.md:49, MESSAGES.md:39 and 64, MODEL.md:86. A's readers couldn't show this: they were told the profile.

**Where they went wrong:**
1. *The record* (visitor 2, T4). The page gives the limit of 64 MB, but not what a step costs of it. So the first version died at 60 numbers.
2. *What is no number* (visitor 2, T3; seen beforehand by visitor 1). An operation on it gives none, and none is no clear no. No page says what to do.
3. *Which edition* (visitor 2). Took edition 3 for T1 and T4 because the page of edition 4 doesn't say whether it is frozen. That is right today and answered on the day of the freeze.

**Read, in order.** 1: README, RUN, WRITE, SHEET, MODEL, the shelf, LONG-LOOPS, 15, MESSAGES, EDITION of E4 to its price table. 2: README, RUN, WRITE, MODEL, SHEET, the shelf, MESSAGES, 04, the scripts, the folders of the editions, LONG-LOOPS. Neither opened RECORD.md or ENDINGS.md.

## After my patches

**Visitor 4** (small kind, only the front page, T1 and T2): learned of both editions at README.md:7, took edition 4 for both, one version of each program, both right: 65,881 and 304,204 work. It foretold the price of one product and one division of the run from the new section of SHEET.md before the run, 2,064 and 2,191 work, and both came true. (Its first sum for the division was wrong; it noted the right one before the run.) Two visitors with two tasks don't measure how much better the pages are; they show that the way is there.

It found one of my sentences in MESSAGES.md unclear; mended since. Of the rest I took nothing up: that `examples/run.py` ends a run after 30 s and `linux-quickstart.py` after 60, and that `Refused before the run` leaves with exit 0.

**Visitor 3** (large kind, only the page YOUR-OWN.md, a map of its own with 11 places): right at the first try, `shown`. Then a claim too cheap and one too dear: `not shown` twice. Then a hurried slip, every road typed one way only: `shown`, for a cheapest walk of 19 where the map has 18. The line that said how the file was read helped only with the crudest form of this slip. So `bring.py` now prints every edge, two-way roads as such, with the names of the places.

**Visitor 5** (small kind, the page after that change) got a map in words and a file "typed by a colleague" with two planted slips: one road without its way back, one one-way road turned round. The colleague's walk costs 28 in the file and is the cheapest there; the map has one for 24. The visitor said no, found both slips, saw them also in the lines of `bring.py`, and got `shown` for 24 with a corrected file. It had already found them by a comparison of its own, so this doesn't show that the lines alone would do. Its equations: right one `shown`, wrong one `not shown`. Six sentences were unclear to it; five are mended, and nobody new has read them since.
