# The seven later operations

The reference beside [README.md](README.md), which explains the terms: the exact table, how the five decided questions stand here, what is only compared, and what this text leaves out.

## The table

x is the left operand, y the right one, a and b are their widths, m is the larger width. Work is a + b + R + T + γ: R is the room for the result, T the working space, γ the number of steps. A *row* is a line of this table: a name with a price.

| Row | Value | R | T | γ | Construction | Possible constructions, from the widths alone |
|---|---|---|---|---|---|---|
| `and.natural` | digit by digit | min(a,b) | 4·bits(2(a+b+2)) | R+1 | width of the value | a if a = b, else 1 to min(a,b) |
| `or.natural` | digit by digit | m | the same | R+1 | m | m |
| `xor.natural` | digit by digit | m | the same | R+1 | width of the value | m if a ≠ b, else 1 to max(1,a−1) |
| `shl.zero`, x = 0 | 0 | 1 | 4·bits(2(R+2)) = 12 | 1 | 1 | 1 |
| `shl.natural`, x > 0 | x·2^y | a+2^b−1 | 4·bits(2(R+2)) | b+R | a+y | a+L to R |
| `shr.natural`, b ≤ bits(a) | ⌊x/2^y⌋ | max(1,a−L) | 4·bits(2(a+2)) | b+R | max(1,a−y) | max(1,a−2^b+1) to R |
| `shr.natural`, b > bits(a) | 0 | 1 | the same | 1 | 1 | 1 |
| `mul.natural` | xy | a+b | R + 8·bits(2(a+b+2)) | ab+2R | width of the value | 1 or m if a = 1 or b = 1, else a+b−1 or a+b |
| `divmod.zero`, y = 0 | ⟨0, x⟩ | 3 | 0 | 1 | 3 | 3 |
| `divmod.short`, y > 0, a < b | ⟨0, x⟩ | a+4 | 8·bits(2(a+b+2)) | R | a+4 | a+4 |
| `divmod.funded`, y > 0, a ≥ b | ⟨⌊x/y⌋, x mod y⟩ | a+4 | B+K more than that | B+K(B+1)+b+R, with B = b+1, K = a−b+1 | 3 and the widths of both numbers | a+4 if b = 1, else max(5, a−b+4) to a+4 |

bits(n) is the width of n. L is the least number of width b: 0 for b = 1, else 2^(b−1). Since 0 has width 1, the work of `shl.zero` is b + 15. If an operand is no number, the row is `….wrong-kind`. The work is then h(x)+h(y)+1, where h is the width of a number and 1 for any other value, the construction is 0, and the value is the fixed value "none".

## The five decisions

The owner of Loom decided these on 2026-12-23. The page has them; this is how they stand here.

1. **`and`, `or`, `xor` cost R+1 steps,** R being the room for the result, as in the table. `bitSteps` in `LoomE4/Price.lean`. `bitwise_steps_enough` proves that R+1 are enough.
2. **A division forms quotient, remainder, tuple, in this order.** `Effect.commit` and `Act.made` in `LoomE4/Names/Run.lean`. `division_event`: if m values were formed before, the quotient is value m+1, the remainder m+2 and the tuple m+3.
3. **A division without room for its buffer ends the run as incomplete,** and so does a product or a division without room for the digits that it keeps. SOURCE compiler/m2/editions/E4/EDITION.md: "If there is no room, the hold is released and the run is incomplete, as at any lack of storage in E3-b."
   This text doesn't model it. A run here has no machine, so no run is incomplete, and each of the theorems is about runs that meet no limit of a machine. An incomplete run isn't an end of its own beside those listed in README.md: it is a run whose record breaks off.
4. **A division refused for work shows the constructions from max(5, a−b+4).** `divmodQuote`. `div_exact` proves that the constructions that occur are exactly the numbers from there to a+4, but 7 for the widths 3 and 2, which the page names too.
5. **The division of a shorter number by a longer one pays its steps once:** γ = R. `short_steps_enough` proves that R are enough.

## What this text says about steps

- For the short division and for `and`, `or`, `xor` the steps are written down as lists (`LoomE4/Steps.lean`). Proved, for all numbers: the list has γ entries, what it reads and writes gives the result, and it reads the digits that the page's table names (for the short division) or ends its first way at the leading digit of the result (for the other three).
- That one entry of a list counts as one step is the unit of the page. It is an assumption and no theorem. A step is not a time and not an instruction of a machine.
- For `divmod.funded` the steps are those of the page's own file `DIVISION-PRICE.md` (`LoomE4/LongDivision.lean`): a division without restoring, digit by digit, that computes no digit twice. The list is made from a and b alone. A machine carries it out. For each action it fetches at most one digit of x, at most one of y and the digit at one place of the buffer or of the store, and it writes that one place again. `Action.act` is given these three digits and never sees the numbers. Proved, for all x and all y > 0 with a ≥ b: the size pass leaves the digits of ⌊x/y⌋ in the store and those of x mod y in the buffer, notes their widths and forms nothing (`size_pass_keeps`); the emission only copies (`emission_copies`); what is formed are the digits of both numbers and the three cells of the pair; no action has a buffer place above b or a store place above K − 1, and between the rounds the buffer stands for a number from −y to below y; the list has γ entries; the digits read are those of the page's table.
- For `mul.natural` too (`LoomE4/LongProduct.lean`): ab products of one digit of x and one of y, added column by column to a sum; R steps that each split off one digit of a column, keep it and leave the carry; R copies. Proved, for all x and y: the store has the digits of xy after the size pass, the emission forms them, the list has γ entries, and the sum never reaches 2^p (`sum_small`). The page says which steps there are and how many. In which order the products of a column come, and that the copies go down, is a choice made here.
- Not proved about these steps: that all the numbers besides buffer and store, such as the place that was reached, have room in 8 fields of p digits. For the division the page proves it in words.
- For shifts, sums, differences and comparisons too γ is a number and nothing more.

## Two things that are said otherwise than in the page

- **A left shift that is refused without a price** (`shl_certified`). If x > 0 and b ≥ bits(W) + 2, W being the work that is left, the page lets the price go unsaid, since it would be too long to write. Here each shift has its price, and the theorem says that it is then above W. So the run ends at the same place for the same reason. `Refusal.certified` in `LoomE4/Refused.lean` says which refusals of a run these are, and `certified_stop` proves that the number shifted is then above 0. A shift of 0 always has its price.
- **Gaps.** For `mul` by a factor of one digit the possible constructions have a gap. Here only their two ends are given.

## What is only compared

That these definitions say what the page says is no theorem. It rests on the sentences of the page that stand beside them, which check 1 looks up, and on comparisons with answers that were not made here:

- check 5: 305 documents with these operations. They reach all seventeen rows and, for each operation, a refusal for each of the two kinds and an interruption at each of the three moments. The answers are those of the reference evaluator with the changes for edition 4;
- check 9: the 843 documents of edition 4's own test set, beside its frozen records;
- check 4: the 132 documents of edition 3.

The reader of documents and the printing are compared too and not proved.

## What is left out

- The record itself: its lines, their members, the phases of an event ([CHOICES.md](../E3/CHOICES.md) of edition 3, 16). Of the digits read it has the ranges, not the line in which they stand.
- All limits of a machine, so incomplete runs (decision 3).
- The steps of the other operations, as said above.
- That no smaller ranges of digits would do, and that a machine reads nothing else.
- `e4run` has no limit of its own. A paid shift by many millions takes it very long, and one whose result has no room in memory ends the program.
