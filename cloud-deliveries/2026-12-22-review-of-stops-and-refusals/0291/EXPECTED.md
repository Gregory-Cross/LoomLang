# Card 0291: what I expect, before I open the author's delivery

Read so far: `compiler/m2/runtime/a1_runtime.c` 168-215, 259-345, 366-577, 1779-1820, `m1_nat.c`, `integration/child.c`, and `editions/E3/EDITION.md` lines that speak of the catalogue. Not read: anything of the author's delivery.

## What today's check does, in order (`check_catalogue`, a1_runtime.c:534-577)

1. storage; 2. every natural is parsed (only a storage failure can come from here, resource `memory guard`);
3. labels in written order: `a label occurs twice`; 4. handles in written order: `a handle occurs twice`;
5. for each entry in written order, a walk below it, slots from left to right. In this walk three faults are met in the order of the walk:
   `a slot names no entry` (when the slot is reached), `an entry contains itself` (the child is open), `two entries hold one value` (when an entry is finished);
6. `a handle names no entry`; 7. the offered handle is looked up (absent is not a refusal here, it is a ground); 8. `a literal names no entry`; 9. `a reserved label names no entry`.

So the first fault is a fact of the order of the walk, not of the kind: a duplicate under an earlier root is named before a cycle under a later root, and the reverse. A replacement that sorts first and then looks for faults must reproduce this order or it changes the cause.

## Equality of contents

Naturals by value, with both spellings (decimal, binary); a natural is never equal to a tuple or a case. A tuple is equal to a tuple of the same arity with the same entries in order. A case is equal by the three texts choice, count and number, and by its payload. The number and the count have no leading zeros (`natural` in child.c), so equal text is equal number. The comparison of entry numbers in place of contents is right because the children are finished and pairwise different.

## Where I expect errors

- the order of the faults inside the walk (missing slot against cycle against duplicate);
- the kind left out of the order (empty tuple against natural zero, case against a tuple of one slot with the same payload);
- the limb order of naturals (limbs are little-endian) and the count of limbs;
- the balance after an insertion, and the depth of any recursion (one offer may be about 10^6 entries deep, so nothing may recurse);
- a balanced tree needs more storage per entry than the table (the table has 2 to 4 words per entry);
- a claim of `n log n` that forgets the bytes: one comparison reads up to the shorter text. The sum of (length x comparisons) is still at most bytes x (height), so near-linear.
- a claim that the catalogue is then linear in the offer. It will not be: `m1_nat_parse` is quadratic in the digits (m1_nat.c:28-49), and `name_numerals` parses each natural once more. One entry can hold about 8,000,000 digits.
- the other uses of the same hash: `r->contents` (`find_content`, chains) and `r->names` (a plain list, `lookup`). A change of the catalogue alone doesn't touch them.

## Savings expected

Ordinary offers: the hash table is faster than a tree (about one probe and one confirming comparison against log2 n comparisons). At 100,000 entries I expect the tree to be 2 to 4 times slower in the part it replaces.
Colliding offers: today's probe count is n(n-1)/2 when all positions agree. It passes 10^9 near n = 45,000, which fits in 8,000,000 bytes many times over. So today's code has a quadratic case that an offer can reach, and the tree doesn't.

## The reference evaluator

It should refuse the same set (repeated label, repeated handle, missing slot, cycle, two equal contents, missing target, missing literal, missing reserved label), perhaps with another order of the first fault, since the edition gives no order that I have seen.
