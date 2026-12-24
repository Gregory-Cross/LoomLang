# 4 · What change 2 costs elsewhere

**Verdict: it breaks no promise of DESIGN.md. It changes two proposed sentences, and it brings one new way for a product to end.** INFERENCE from the texts named.

| Question | Draft | With change 2 |
|---|---|---|
| Workspace of a product before its construction check | 8p | a+b+8p. For two numbers of 1,000 digits: 2,096 in place of 96 |
| Workspace of a funded division before it | b+1+8p. **The whole remainder already stands there when the size pass ends** | a+2+8p, so a−b+1 more: the quotient stands there too |
| Steps done before a refusal for construction, for which nothing is paid | the whole size pass: ab+R, or B+K(3B+1)+b | the same number or fewer |
| Live storage at the peak, operands apart | result + 8p | twice the digits of the result + 8p |

**Is anything formed before it is paid for?** The decided order is "work first, then measure the exact size, then commit". It stays. *Formed* means: cells of a value, counted by c. The kept digits have no header, no name and no slot, and are paid by T out of the work that is held. DESIGN 15.6 says so in words: "Slack in a primitive's result bound and reusable private scratch do not consume cumulative construction credit." DESIGN 15.12 asks that the counting pass "uses the obtained operands and bounded scratch, creates no result node and publishes nothing": a+b digits are bounded, and nothing is published. The next sentence of 15.6 is the strongest one against: "A logical intermediate explicitly built by the reference event does consume it, even if discarded". Whether a complete row of digits in the workspace is such an intermediate is a question of words. The draft answers it already, since a refused division leaves the whole remainder in its buffer. But it is the owner's word, so I put it to them.

**The bound on all storage** (DESIGN 15.13, claim 1) counts R+T ≤ w ≤ W₀ for the one operation under way. T grows, but it stands in w, so the bound holds as it is written.

**A run that ends for lack of storage.** Today only a division asks for storage before the construction check, and the page has a paragraph for it: no room, so incomplete. With change 2 it speaks of products too. So a product that would be refused for construction, even at C = 0, can end incomplete instead, if a build keeps the digits and has no room. That is the one real loss. It is small: the digits are no more than those of the two operands, which are there. **A build need not keep them:** it may compute twice, as the runtime does today, and then nothing changes for it.

**A later limit on live memory.** The proposed limit L counts blocks alive, frames, and the request of a formation. Workspace isn't in it, today as after change 2. 15.13 names what must hold so that the rest stays small, among it "if the space of a result is taken after its size is known". A machine that keeps the digits takes a+b places before it knows whether a+b or a+b−1 (or 1) are needed. The conclusion of that sentence stays true, with twice the widest operand in place of once. The case for which it was written, a shift by a huge amount, isn't touched: change 2 leaves the shifts alone.

**What a refused product may show.** Nothing new, and the page must say so: its line has the construction, the ranges and, for a division, the two widths, and **no digit of the result**. The patch adds that sentence. In the evaluator the digits go when the hold is released.

**What gets simpler.** All seven operations would then follow one rule: *no pass is made twice*. In the draft `and`, `or`, `xor`, `shl`, `shr` and the short division already follow it (`and`, `or`, `xor` work out just one digit twice, the highest); `mul` and the long division are the only ones of edition 4 that don't. `add` and `sub` don't either, and are frozen. That is the price of change 2 in simplicity: two old rows pay twice, all new ones once.

**What DESIGN must change:** the row "Multiply" of the table in 15.12, and "Reuse that workspace between passes" gets an exception. Both are proposed text.

**One small loss in price.** If a factor has width 1, a product costs 1 more than in the draft (T grows by R, γ falls by ab); if both have width 2 it costs the same; else less.
