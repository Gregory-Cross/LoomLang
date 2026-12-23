# The table of an answer, defined before the study was opened

PROPOSED, all of it. Written from EDITION.md of edition 3 and DESIGN.md only. The branch of 0391 was checked out but not one of its files opened. The commit of this page is the evidence of the order.

**Words.** A *value* is a natural, a tuple of values, or a case (choice, ordinal, one payload). Values are finite trees. Two values are *equal* if they are the same tree. Names, tickets, pool labels and formation numbers don't count. The *parts* of v are v and the parts of its fields or payload. S(v) is the set of parts of v as trees, so each different part stands once.

**Rows.** One row for each member of S(v):
- natural: its digits;
- tuple: the list of the row numbers of its fields, in position order, repetitions kept;
- case: the choice, the ordinal and the row number of the payload.

What does "the same choice" mean? Within one run a choice is resolved to one declaration, and names are unique after admission, so the name does it. The count is not written. A reader who has the program can check it. PROPOSED: the row has the name, as the text form has today.

**Order.** Go through v from the top, fields from left to right, and write a part's row when all its own parts have rows and it has none yet (post-order, first finish). Row numbers start at 0. So
1. each reference points to an earlier row, and the table has no cycle by its form alone;
2. the answer itself is the last row;
3. each row but the last is used by a later one.

I prefer this to an order by size or content: it needs no comparison of rows, only the question "is this row here already", and one pass writes it. An order that starts at the root (pre-order) is as good for one form, but the check "points backward" is then lost.

**A small natural in place?** A natural could stand inside the row that uses it. Then there are two ways to say a thing, or a rule for when. PROPOSED: no, one way only. An answer that is one natural is one row.

**Why equal answers give equal bytes.** The list is a function of the tree alone: S(v) is, the walk is, and "has a row already" is asked about equal trees. By induction over the walk, two equal trees have the same row lists after each step. Then the bytes are fixed by one spelling of numbers, strings and brackets. What must *not* enter: the name `["formed",k]`, the pool label, or whether two equal parts share storage. An implementation that finds "the same part" by its name alone is wrong in E3, where two formations of equal contents have two names. It must compare row contents, after replacing the children by row numbers. That comparison is enough, since by induction equal children have equal numbers.

**The converse.** Two different answers give different tables, because the last row unfolds to v.

**One form for readers.** A reader refuses unless: there is at least one row; each reference is a number below the row's own; no two rows are equal; and walking from the last row in post-order meets the rows in exactly the order 0,1,2,…  The last condition includes "each row is used". Numbers without leading zeros, known kinds, closed members. With the program at hand: the choice is declared and the ordinal is below its count. The reader needn't unfold anything. The walk goes over edges, not over paths.

**Length.** Let I be the cells of the start (naturals by digits, one header for each tuple and case, one for each slot), and C' the construction paid. Each part of the answer was either in the start's closure (offered value or a literal of the program), is a natural 0, empty tuple or none that exists beside it, or was made by a committed formation. So
- number of rows ≤ (different parts in the start) + (number of formations) + (built-ins, at most 2 or 3);
- the sum of digits and slots over rows ≤ I + C' + a constant. Each formation pays for the digits or for header and slots of the one body that it makes.

The bytes are not that sum. A slot holds a row number of up to len(number of rows) decimal digits, and a case row holds the choice's *name*, whose length the case price (2) doesn't cover. So with N rows, E slots and n the longest name of a choice: bytes ≤ k·(I + C' + k') · (len(N) + n). **The bound is linear in cells, but in bytes it has a factor log, and a factor for the longest choice name.** The names could go into one list of their own; then n is added once instead of multiplied.

Both sizes are needed: the price alone is not enough. A program that costs 2 of work (entry and a read) hands on the whole start.

**What "start" must mean.** If the size of the start is that of the pool with labels, shared parts are given once, and I counts them once. The bound holds only for that size, never for the unfolded size as a favour, nor the other way round. A start with n rows can unfold to 2^n. Today such a start prints 2^n for a price of 2.

**Work of making it.** Edges of the *distinct bodies held*, each looked up once by contents: with a dictionary of rows expected linear, with sorting a log more. It must not walk the answer as a tree. Two different bodies with equal contents may both be alive, so the number of bodies, not of rows, is the measure. Comparing naturals reads digits; each body once for its key. All is at most I + C' cells, thus paid or given.

**Who pays?** Two honest ways: (a) nobody in the prices, as with today's text, which is in B of §15.13; then B needs the term I + C' for the row index and the lookups; or (b) a price at the end, which would change each run's pair and let a run stop after its answer is there. I lean to (a), with the bound stated.

**Where I expect trouble.** A failure without a matching rule prints a list of arguments: one table for all with several roots, or one table each? If each has its own, k arguments that share one big part give it k times. So one table with a list of roots, in argument order. The list of accesses in the projection today repeats each path; it must become one access for each row, or it stays exponential by itself.
