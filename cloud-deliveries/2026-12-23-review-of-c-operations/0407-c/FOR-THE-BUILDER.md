# For whoever builds the seven operations into compiler/m2/runtime

PROPOSED throughout. Edition text: E4-b of the draft on claude/cloud-2026-12-22-bitwise-in-the-evaluator (not adopted).

**Which file.** Take `a4_nat.c` from that branch as the runtime's file, not nat7. It is some thousand times faster at 4,096 digits and already gives prices and ranges. Before that, add to `nat_shl` and `nat_shr` the comparison of the shift with the operand (finding 1 in C-REVIEW.md of claude/cloud-2026-12-22-last-review-of-multiplication). Use nat7 with `nat7.patch` as the second computation in the tests. If the owner prefers nat7, everything below holds for the patched nat7 as it stands.

**The order of one event**, as `arith` in `a1_runtime.c` does it for `add`:

| Phase | What is called | If it doesn't go on |
|---|---|---|
| Quote | widths and zero mark from the two blocks; the price. No function of nat7 | a price beyond `size_t`: `fail(r,"quote capacity")`, a limit of the build, no cut |
| WorkCheck | w ≤ W left | state WORK |
| WorkHold | division with a ≥ b only: `a1_reserve(&scratch,b+1)` | no memory: a host stop. See "scratch" |
| SizePass | `n7_size_*` gives the exact width c | – |
| ConstructionCheck | c ≤ C left | state CONSTRUCTION; clear the scratch |
| FullHold | `prepare_stop`, then `allocate_block(0)` and `a1_reserve(&b->n,c)` | no memory: state HOST |
| Stage | `n7_mul`, `n7_bits`, `n7_shl`, `n7_shr`, `n7_divmod`, `n7_short` | *false*: `fail(r,"digit fill")`, a fault of the program |
| Commit | set the block's width to c, names, payment | – |

**Refusals.** *false* from an emission always means a fault of the caller, never too little money or memory. *false* from `n7_size_shl` means a width that is no `size_t`; after a quote it can't happen. *false* from `n7_size_divmod` means a wrong row or scratch.

**Long shifts to the left.** Ask first: is b ≥ bits(W)+2, with W the work left? Then stop for work and form no 2^b. Else form the price. Only then call `n7_size_shl`. This also holds for x = 0: the price speaks before the result 0 is known.

**Scratch.**
- Its b+1 digits are B in T = B + 8p. So they are paid as work and are no construction.
- The rest of T, 8p or 4p, stands for the counters. In C these are a few machine words on the stack.
- The machine takes ⌈(b+1)/32⌉ words. Don't put that number into a record.
- `prepare_stop` writes the emergency line only before the full hold. The scratch is needed earlier. So a missing scratch needs a line that is ready under the work hold. That path doesn't exist in `arith` today; it must be written.
- One scratch serves both passes. Clear it on every way out: refusal of construction, host stop, fault, commit.

**Division by 0.** Call nothing. The pair is ⟨standing zero, the operand itself⟩: one more owner of x, no copy, no name for it. Price: 1 step, 3 cells.

**Division with 0 < y, a < b.** No size pass and no scratch. Widths 1 and a are known; PairCheck, then `n7_short`.

**Division with a ≥ b.** Three new names in one event: q, r, the pair. Reserve all three before the first digit is written. If the third has no room, free the first two.

**Prices.** Product 2(ab+a+b). Division a ≥ b: 2B+2K(3B+1)+2b+3; the 3 are the cells of the pair, which the caller forms. And, or, xor: the draft pays 2(max+1), the review of prices proposes s+1. Both cover the steps here; s+1 is exact. This choice is the owner's and should be made before records are frozen.

**Ranges for the record.** The patched nat7 reports none. The caller can write them from a, b, c, the amount and "is q > 0", by the table "digits read" of E4-b. With a4_nat.c they come through `a4_reads`.

**Manner.** As in `a1_nat.c`: `bool` and `size_t`, room only through `a1_reserve`, planted faults behind `A1_PLANT_…`. Build it only under the flag of the new edition, so images of editions 1 to 3 keep their bytes. The checks of an image list its units (BUILD-ORDER.md, "Units"); including the file in an existing unit touches least.

**Tests to take along.** 1·1 with C = 0; 2^40 / 0; 0 shifted by 2^64; 1 shifted by 2^62; 5 / 5; 8 / 7 (a borrow over two places); one number as both operands; a refusal of construction in a division, then the count of live blocks.

**Not run by me.** 32-digit `size_t`, the pinned Windows compiler, any of these phases inside the runtime.
