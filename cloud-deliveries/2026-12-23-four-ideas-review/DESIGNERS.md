# For the designers: how the four fit together

INFERENCE unless marked. Prices are work/construction. The evidence is in the folders of the studies and in `record/RECORD.md`.

## In one paragraph
Only 0391 changes what every run writes, so only it belongs to the next edition. 0392 and 0396 are one question asked twice: a counted loop whose result is its last value or the row of all its values. 0395 needs nothing from the others and no new rule. It is a library on the draft with multiplication.

## Order

| | What | Why here | Before it can start |
|---|---|---|---|
| 1 | 0391: the table, **with** the list of accesses once for each body | explosive growth stands only in the last line; every later idea makes larger shared answers easier to write | the owner's three decisions; text with the additions of `0391/*.patch`; the memory term of `record/design-15-13.patch` |
| 2 | 0395 as a library | nothing to adopt but the draft's `mul` and `divmod`; its answers are right | those operations frozen; the clause on a/0 |
| 3 | names once at the head of a record, numbers in the lines | takes a factor out of nearly every line, changes no meaning | new wire form, so best together with 1 if there is time |
| 4 | the counted loop with a choice "last" or "row" | the row says something that edition 3 can't say | the points below; the owner's rule on what is alive (scope or last read) |
| 5 | a built-in sign | saves half to three quarters for 3 digits, but 2 to 5 % for products and quotients at 128 | real programs that need it |

## One loop instead of two forms
SOURCE: DESIGN §15.4 already has the counted loop with a carried value. PROPOSED, from the reading of 0396, simpler than the author's join: `for i < n [from y = seed] do body`, with one value per turn and the result *last* or *row*.
- *row* without a seed is 0392. *last* with a seed is 0396. *row* with a seed gives running sums: 100/12 for three, where the author's join costs 109/15 and a table alone must begin each sum anew (64 entries: 249,313/22,758 against 9,701/985 carried in plain edition 3).
- *last* without a seed is refused. Nothing else needs a rule against bad mixes.
- What it costs: if the entry isn't the next value, a second pass is needed. A row of five Fibonacci numbers: 362/60 against 315/48.
- Neither says an early stop, a filter in one pass or a search without a bound. The self call of edition 3 says the last, and all that a loop with a condition says. That loop saves nothing: without an unused argument in the study's self calls, both cost the same on all six programs. **Leave it out.**

**Three rules to settle first**
1. **When is the row paid?** 0392 reserves n+1 cells at once. That quote needs the *value* of n, and no event pays for reading it (against the decided rule in DESIGN §15.12: n = 2 and n = 3 have the same size and different quotes). Either one event (h(n)+1, 0) comes first, or each turn pays its own slot. The second fits the loop better: P-For never quotes from n, a stopped run has paid only for slots it reached, and a later form of unknown length can use the same turn. What is lost: a huge n is then refused only after many turns.
2. **What does a count cost that is no natural?** Both studies charge h(n)+1. DESIGN §16.6 and LOOP.md L02 charge nothing. One loop needs one answer; PROPOSED: LOOP.md's, as it is the older text at trial standing.
3. **When does the count let go?** Under the live limit this moves the peak (5 or 7 cells for a row of two). DESIGN §15.13 proposes the end of the loop. The studies are silent.

Also: a body that fails after some slots leaves construction paid for a row that never exists. So "exactly the sum of their construction debits" in §15.13 becomes "at most".

## What would close a door
- **Reserving the row at once** (0392 as written) closes the way to a row of unknown length and to the joined loop with one kind of turn. The price of a turn can't be changed later without another edition.
- **A loop with a condition** (0396, candidate C) opens a hole in the proof that definitions end: §15.5 counts only `for`, so an endless `while` would pass as total.
- **The table without the accesses** (0391 alone) closes nothing but wins nothing: over 98 % of the line stays.
- **A built-in sign beside the library** (0395) would give −7 two written forms in answers, `zrow.1(6)` and a new kind of row. The table has kinds and a version, so a new kind is possible, but only one of the two should then be the integer. Decide this before programs with kept records use the library widely.
- The other pairs don't touch. 0391's bound survives rows made in a run, since each slot is still paid or given. If slots are paid ahead, construction paid is only larger than what is there.

## What can be relied on
- **0391:** the one form, both directions of its proof, the bound. A sharper one: L ≤ 73 + (10 + D)·S bytes, S = start + construction + 4, D the digits of S. Not price alone, and not "never longer than start + price".
- **0392:** results, order, stops and all prices but the count's. **0396:** the numbers and the upper bound, not the claim that a condition saves work. **0395:** all answers and prices; not its proposed quotes for a built-in division, which are safe but far too high (100,452 where 1,890 is needed; the reading gives 1,900).
- **The record:** after the table and the accesses, no explosive growth is left, but it still isn't "as long as the price": a start of 1.5 KB with a price of 200 writes 61 MB, because each line repeats all waiting frames.

## NOT RUN by anyone
A changed evaluator, a compiled program or a full record of any of the four; stops from outside in the new forms. All prices of new forms come from models: the author's and one written apart from it.
