# What has to change, and where a mistake would hide longest

Written 2026-12-24T16:19:47Z, after reading `playground/` at 8ba9ad8 and the page of edition 4 (series of 86e5a53b), and **before** opening the patches of 77bf57eb. Everything here is INFERENCE from those two readings unless it says SOURCE.

## What has to change

1. **Profile.** `a4-pair` beside the two of E3, with analysis and rules. The seven operations stay document errors under a3a/a3b. Words such as "edition 3 has no member" are then wrong for a start of edition 4.
2. **Prices.** 17 rows. Work comes from headers alone; construction of the sized rows only after the work is covered.
3. **S, the possible constructions.** `add` and `sub` have `range(low, high)` today, and app.js says "between low and high". The page now has *sets* too: {1, m} for `mul` with a factor of width 1 is not "between 1 and m". Also `event.price[1]` is filled when low = high: right for the member `requested` of the event.
4. **The certified stop of `shl`.** requested is [null, null]. Nothing in the old page can show a step whose *work* is not known: `drawOutcome` writes "needs ${event.price[i]}", `drawPrice` writes the work in bold, the log writes both.
5. **Three values per division,** quotient, remainder, tuple in this order; one per `divmod.zero`, whose first slot is the standing zero, even if the pool has no zero.
6. **The standing zero as a value.** Today a zero exists only if the pool has one. `names` is keyed by object, so the zero of ⟨0, x⟩ has to be the pool's object if there is one, else a new one that carries the canonical name.
7. **checkOperands:** the seven join `PRIMITIVES` there and in checkTree (a shared operand is one site, evaluated twice).
8. **Page:** operators or function names for the seven, brackets (today only + and −), BUILDS texts, the edition in sight, examples, "This step needs".

## Where a mistake would hide longest

Ordered by how long I think it would stay unseen.

| # | Place | Why it would stay |
|---|---|---|
| 1 | Which row a division takes when the divisor is a **computed** zero, or a pool zero under another spelling | all easy tests divide by a literal 0 |
| 2 | `shl.zero` before the certified stop: 0 shifted by a huge amount with little W | needs both at once |
| 3 | The certificate goes by what is **left** at the event (W), not by the grant, and by bits(W)+2 ≤ b | differs only at the border; 1<<4 at W = 1 and W = 2 |
| 4 | Far shift right, b > bits(a), against near with y ≥ a: same answer 0, same construction 1, other price | answer is right, only work is off |
| 5 | `divmod.short`: a < b by **width**; x < y with a = b is `funded` with q = 0 | answer is right |
| 6 | Construction of `divmod.funded` is 3 + bits(q) + bits(r) with bits(0) = 1 | exact division |
| 7 | S of a refused row for work: shown as interval though it is a set; and one-element S has to give a number, not null | only on refusals, only on the page |
| 8 | Numbers of values after a division (k, k+1, k+2), and none for a refused or wrong-kind one | the names show only in later steps |
| 9 | `bits` through `toString(2)` is quadratic-free but makes a string: with shifts and products the numbers can grow to millions of digits in few steps, so **one step** may freeze the page. The two-second pause is only looked at between steps | nobody tries it |
| 10 | `shl` with much W: `x << y` past the engine's BigInt limit (2^30 digits in V8, other in Firefox) throws RangeError in the middle of a run: the event is in the list without an end | needs a grant of over 10^9 |
| 11 | `p` for shifts: bits(2(R+2)) and bits(2(a+2)), not bits(2(a+b+2)) | copy and paste; p often equal |
| 12 | Last-place calls: the pending `call` frames stay in the list (E3 note 14), so a long loop takes memory per turn, while the page of E4 allows a hand-over. No price, no answer. But "Waiting for it" shows a growing list | only long loops |
| 13 | Wrong kind with a zero divisor: ⟨⟩ ÷ 0 is the admitted none, not ⟨0, ⟨⟩⟩ | needs both |
| 14 | Interruptions `hold` and `commit` at a division: names taken at `commit`, not at `hold` | rare |

## Shortcuts I expect, and what each would need

- Computing the answer before the work is covered (cheap to write, wrong for a certified shift, and a freeze).
- Using x·2^y for a far or certified shift: must be decided by widths first.
- Dropping `call` frames, or not keeping old steps, for long runs: must leave activation numbers, what is shown under "Waiting for it", and stepping back as they were for edition 3.
