# What edition 4 adds

For somebody who knows edition 3. This page explains and states no rule; the rules are in [EDITION.md](EDITION.md). [QUESTIONS.md](QUESTIONS.md) answers what readers have asked about them.

**Seven more operations of `prim`:** `mul`, `divmod`, `shl`, `shr`, `and`, `or`, `xor`. You ask for them with the profile `a4-pair`. All of edition 3 is still there with the same prices. Programs under the old profiles don't change by a byte.

A price is [work, construction], as before. Work depends only on how many binary digits the operands have, and on whether a divisor or a number shifted left is 0. Construction is what the result takes.

**A product.** `["prim","mul",["a","b"]]` with 6 and 7 gives 42 and costs [79,6]. 42 has 6 digits, so construction is 6. The work grows with the product of the two lengths.

**A division.** `divmod` gives both answers at once, as a pair: 17 by 5 gives ⟨3,2⟩ and costs [95,7]. The 7 is the pair, 3, with the 2 digits of 3 and the 2 digits of 2. Take them out with `get` at 0 and at 1.
- It forms three values. They get their numbers in the order quotient, remainder, pair: here `["formed",1]`, `["formed",2]`, `["formed",3]`.
- Division by 0 isn't an error: 7 by 0 gives ⟨0,7⟩ and costs [8,3].
- Dividing by a longer number is cheap, since there is nothing to compute: 2 by 9 gives ⟨0,2⟩ and costs [58,6].

**A shift.** `shl` puts zeros at the low end: 5 shifted left by 3 is 40, for [39,6]. `shr` drops low digits: 40 shifted right by 3 is 5 again, for [38,3]. Take care with long amounts to the left. The work is fixed before the amount is read, so it is that of the greatest amount with as many digits. Only 0 is cheap to shift: 0 shifted left by 1000 is 0, for [25,1]. If the amount is so long that the work left can't be enough, the run stops with a short proof in place of a price.

**Digit by digit.** `and`, `or`, `xor` work on the binary digits, without a fixed length: 12 `xor` 5 is 9, for [36,4]. Their steps are the digits that the result can have, and one more.

**What stays as you know it**
- A tuple or a case as operand gives `none`, for all seven, and forms nothing.
- A refusal says what was asked and what was lacking. If the length of the result isn't known yet, the record shows which lengths are possible.
- The same program with the same grant always gives the same record.

**What looks different in a record**
- Digits that were read are shown as ranges, such as "digits 0 to 5 of operand 1", also for `add`, `sub` and `compare`. Edition 3 lists them one by one.
- One division takes three numbers, so the k-th value formed is no longer the k-th event that formed something.

**A limit isn't a refusal.** A program that runs Loom may be unable to form a very long number, or find no room for a division. Then the run is incomplete, and the program says so outside the record if it can. Two stops of a compiled program stand in the record too (E4-e). It never counts as an answer.
