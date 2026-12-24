# For the owner: how much is held at one time

PROPOSED. This takes the place of `next-editions/owner/MEMORY.md`. Every number is measured on programs of the shelf. Nothing is decided.

**You can see it now, without a new edition.** A tool reads a program and the record of its run and draws how much was held at each step ([four pictures](../pictures/)). A limit would be a later edition.

**What is counted.** Digits and list places that the run has made and still holds, 1 for each call that isn't finished, 1 for each name that a waiting call keeps, and what the next step asks for. It isn't bytes, and the input is free.

| The most held at one time | as in the draft | 1: handing over lets go | 2: unread names dropped | 3: names free |
|---|---|---|---|---|
| 03, the sum 3+2+1+0 | 18 | 16 | 14 | 11 |
| 08, proof that a number is prime | 113 | 113 | 45 | 39 |
| 10, Pell equation | 101 | 57 | 37 | 24 |
| 14, table with changes | 71 | 71 | 65 | 65 |
| 15, divisible by three, 96 digits | **780** | **17** | 90 | 491 |

## Yours to choose

**1. A definition whose last act is to call another one. Does it still wait?**
The draft says yes. Then program 15 needs 74 for 12 digits and 1514 for 192. If it lets go, 11 and 19. A compiled program of edition 4 really does let go: it holds the same 280 bytes for both lengths.
*My lean: it lets go.* If wrong: the numbers of such programs change later, with a new edition.
*A part that nobody had asked:* does this hold for the very first call too? With an exception for it, as in today's compiled programs, 17 becomes 19 and 57 becomes 78. *Lean: no exception*, one rule is easier to explain.

**2. A name that nobody will read any more. Does it still count?**
The old page said that dropping saves a third at most. **That was too little**: it had only looked at names that are never read at all. If a name goes after its last reading, programs 08 to 13 need only 37 to 63 of every 100 (113 becomes 45).
*My lean: it still counts*, less firmly than before. One sees from the text at once how long a name lives. For the other answer one must look for the last reading in every branch. If wrong: a kinder rule can come later, but the numbers change.

**3. Do the names of waiting calls count at all?**
In program 08 they are 95 of the 113. A compiled program needs room for them too.
*My lean: they count*, else a program can hide a thousand things in waiting calls. The display must show the parts. If wrong: as in 2.

**4. If work or building runs out at the same step, is the third lack noted too?** The shelf says nothing about it. *Lean: no.* If wrong: one more entry in a later edition.

**5. Is a repeated part of an answer written once, with pointers?** No program of the shelf has an answer long enough to matter. *Lean: once.* It can be left out here, since it has nothing to do with the limit.

**Before you decide:** choices 1 to 3 change numbers, never answers or prices.
