# 10 · The strongest case against `put`

I would refuse it with these reasons, in this order.

1. **It isn't what stops large certificates.** SOURCE (runs): the reader refuses an input whose values, counted at every place, are more than 100,000 (contract 36). `work/bound.py`: a tuple of 99,990 numbers goes in, one of 100,010 is refused; a list of cases holds at most about 33,000. And adding up the numbers 1 to 256 writes 16.5 MB of record, about 64 KB for each number. At 100,000 that is over 6 GB. `put` changes neither. INFERENCE: whoever has one free month should spend it on the record.
2. **Edition 3 can do it already, with the same growth.** The tree on the shelf costs n log n, like `put`. What `put` buys is a factor: 5.7 in work for the whole table program at n = 256, about 28 for one change and one read alone. If the ways to all places stand in the program as constants, the factor for the whole program is 2, and the construction is even less than with `put` (14,371 against 18,531).
3. **Nobody has asked for it.** The design's own two sketches "showed no need" for a table that changes (DESIGN 2102). The pages of the shelf's checkers, 08 to 13, speak of none. A certificate is read, and tuples are read at any place already.
4. **The price writes a data structure into the language.** 1 + 3·bits(i+1) is the size of a path in a Braun tree. DESIGN 1865 says that an array is a representation and no concern of the evaluator. A build that knows better pays for a tree that it doesn't have: 46 cells for one at 65,536 places. And if a later, better structure is found, the price is frozen.
5. **It makes `get` harder.** Today every build keeps a tuple flat, and a read is one access. With `put` a tuple may be flat, a tree, or a tree over a flat one, and each `get` has to ask which. All programs pay for that in speed, also those without `put`.
6. **It builds badly.** To build a list and add it up with `put` costs 1.8 times the work and twice the construction of the pairs. To reverse costs nearly 5 times the work. For building, a loop that forms a tuple (design E) or `gather` (design C) is right, at 1 + n cells. Whoever adds `put` will be asked for one of these next.
7. **The changing sequence is designed.** It has decided rules (DESIGN 17) and one step for a write. With both, the language has two ways to change a table.

## What I answer

- To 1: true, and it decides the order of the work. It doesn't decide what is right for tables.
- To 2: true for the growth. A factor of 28 for each change is what decides between a run that ends and one that doesn't, and the record shrinks by 13. The constants need a program for each size and end below 4,096 places at the bound of 100,000.
- To 3: true today. Tables of partial results, which the question names, are of this kind. That's why I advise to keep the page and wait for the first program that needs it.
- To 4: the price is honest for one structure and an upper bound for every better one. No price that asks only for the operands can do better for both kinds of program (DESIGNS.md, 5). Rows can change with an edition.
- To 5: a build may keep flat tuples flat and mark the others in the header. The cost of that mark in a compiled program is NOT RUN.
- To 6: true.
- To 7: a sequence is a state. The rule proposed in DESIGN 17.3 keeps it out of everything that a checker of certificates may use. `put` is a value and needs none of that.

**Where this leaves it.** Reasons 1 and 3 win for now: no edition should take `put` before a program needs it. If one does, B is the design to take.
