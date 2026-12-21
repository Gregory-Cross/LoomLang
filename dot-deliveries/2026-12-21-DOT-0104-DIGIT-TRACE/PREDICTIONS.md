# PROPOSED: Card 0104 predictions (written before execution)

UTC: 2026-12-21T16:10:08Z

Expect 27 integers and 1,458 ordered Add/Sub cases; every healthy width,
value, callback count, order and digit agrees with the integer/word oracle.
The largest genuine scan has 194 callbacks (97 + 97), below 200. Finite order:
maximum operand width, numeric x, numeric y, then Add before Sub.

- A1: Add(1, 2^32-1) first; the scan still reports 33 bits but zero carry
  into limb 1 gives value 0.
- A2: Sub(2^64, 1) first; the middle word becomes zero instead of all
  ones, downstream borrow is still live, result 2^32-1 rather than
  2^64-1, scan still 64.
- A3: Sub(0, 1) first; the saturated-width scan reports one bit but the
  low word wraps to 2^32-1.
- A17_PAD: Add(2, 0) first; an extra right read at index 1 of the one-bit
  zero is rejected, not an observed wrong answer. Pure arithmetic
  and scan width are unaffected by the inserted callback.
- The equal-bit operand swap and equal-bit in-range index move should
  fail the ordinal guard despite unchanged callback count. Flipping
  a bit without changing count or tag should fail the value guard.
- A 64-bit borrow through a middle zero word, a negative clamped result,
  and operand-width boundaries in both directions should all remain
  valid on the healthy model. No executed/native claim is predicted.
