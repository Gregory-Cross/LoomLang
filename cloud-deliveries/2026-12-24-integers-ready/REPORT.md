# Integers, ready to be decided

**Verdict: ready for the owner's five choices.** Start with [OWNER.md](OWNER.md), one page. **Not ready to freeze:** an evaluator can be written from [PAGE.md](PAGE.md) and [STEPS.md](STEPS.md) together with edition 4's pages, but the file of rows with its digest and a set of whole records are still to be made. Everything here is PROPOSED; nothing is decided.

## The four faults of the draft

| Fault | Now |
|---|---|
| Two 100-digit numbers divided: 42,498 in place of 885 | **885, 885, 886 or 890**, by the marks. For numbers from 0 on every old operation costs exactly what it costs today ([PRICES.md](PRICES.md)) |
| One kind of number or two, settled in passing | both worked out, with two small programs run in both ([CHOICES.md](CHOICES.md), 1). Lean: one |
| "Undefined" for x/0 not worked out | three answers and a fourth form, with the five programs run under each (CHOICES, 2). Lean: ⟨0, x⟩ |
| Silent on the old operations below 0 | a table without a gap, digits and shifts included (PAGE, 1), and what each line of a record shows (PAGE, 4) |

The one idea: turning over all digits of n gives −1−n, and a step can do that while it reads. So a mark costs nothing in a sum, and only a divisor below 0, a factor below 0 or a remainder as long as its divisor costs more.

## The parts

| | Part | Result |
|---|---|---|
| 1 | [BEFORE.md](BEFORE.md) | pushed before I opened the draft or its reading. The task's text had already told me four findings of that reading |
| 2, 3 | CHOICES.md | each program and price in it was run |
| 4 | PAGE.md, 1 | done |
| 5 | PRICES.md, STEPS.md | the steps carried out for 137,840 pairs of numbers, both signs: result, count, digits read and room as priced, 0 wrong |
| 6 | [answers.tsv](questions/answers.tsv) | 180 questions: the draft's 120, the reader's 30, 30 of mine for what they don't ask. With other choices these change: two kinds 16, undefined 7, stop 7, `sub` below 0 3, sign and size 58, no digits below 0 44. A subagent that was told to read only the page answered 40, **40 right** (one, a refused document, in other words) |
| 7 | [ops.py](model/ops.py), [run.py](model/run.py) | 12 changes planted one at a time, **each noticed** by 1 to 58 questions ([faults.txt](model/faults.txt)). Two of them, `sub` below 0 and `get` from the end, only by my own 30 |
| 8 | OWNER.md | five choices |

**Old programs** (SOURCE, [replay.txt](model/replay.txt)): the model gives the frozen records of edition 4's set in 631 of 631 runs that reach their entry, 5,740 events: payments, refusals, digits read, possible widths. The other 212 of the 843 documents end before their entry and were not run. The comparison notices a planted change.

A second subagent read PAGE and STEPS against edition 4 with its own scripts and without mine: no wrong price or result. It found ten gaps, most in the section on records. All are mended, and so are the first reader's remarks. **Nobody has read the page since those mends**, and the 40 answers were given before them ([the page as read](questions/reader/PAGE-AS-READ.txt), by Git's name).

## Still open

1. **The five choices.** Two touch decided lines: ⟨0, x⟩ needs "for a divisor other than 0" in the sentence on remainders; a stop would go against "No primitive fails". Shifts below 0 need "for numbers from 0 on" in the sentence on long right shifts.
2. **The task says that "an integer's price is two rows of numbers".** DECISIONS says that integers are *written* as two rows. I followed DECISIONS. If a decision on the price was meant, I haven't found it.
3. **The rows as data,** 13 new ones beside edition 4's 42, with their digest; and whole records made by a second evaluator. The rules for the records in PAGE, 4, have been read by one reviewer and carried out by nobody.
4. **Possible constructions:** some intervals have an end or a number inside that never occurs. Harmless, but looser than they could be.
5. **The other answers** have rules and prices, not whole pages. If the owner chooses one, PAGE has to be changed for it; CHOICES says where. The dearer division under "sign and size" is INFERENCE.
6. The reading of the draft leaned to sign and 8, and to leaving digits out for now. I lean otherwise in both; the reasons stand in CHOICES, 4 and 5.

## NOT RUN

Lean, not on this machine: what CHOICES says of its library is from memory. The OCaml evaluator, any compiled program, Windows. No patch is delivered, since there is nothing to install before the choices are made.

Lessons: a set kept as one document a line must be split at LF alone; Python also split at a carriage return inside a document and one run was silently left out, seen only because the counts didn't add up to the README's 843.
New ideas: replay a proposed edition's model over the frozen records of the last one before anybody reads its page, which took a second and proves the old prices kept; and give each choice put to the owner the count of old runs that it would change.
