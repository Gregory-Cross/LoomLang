# 3. The seven operations: the page beside the Lean text

**How.** `tools/page.py` holds table E4-b as I read it off the page (EDITION.md of the page's delivery): row, work, construction, least and greatest of S, value, ranges of digits. `tools/events.lean` prints the same from the Lean text for all pairs below 68 and for numbers around powers of two up to 2^129: 37,588 events in nine rows. **0 differ.** With faults 3 and 4 planted it shows 68 and 4,726. `tools/sets.py` counts S over all numbers of at most 6 digits: the page's sets are exact, but for `divmod.funded`, where the sharper one is. Not blind: the page and the Lean text were on my screen in the same minute.

## In my own words

| Question | Page and Lean text alike |
|---|---|
| Value | and, or, xor digit by digit; x·2^y; ⌊x/2^y⌋; xy; ⟨q, r⟩ with x = yq + r, r < y. `computes_*`, `divmod_right` |
| Work | a + b + R + T + γ, all from the widths, the zero mark deciding only the row of a division |
| Construction | the width of the number formed; for a division 3 and both widths. Proved for all operands |
| Wrong kind | headers and 1, construction 0, the admitted none, nothing formed; before any look at a zero divisor |
| Zero | 0·y, 0 shl y and x shr much are 0 and pay 1 for it. A divisor 0 gives ⟨0, x⟩ for 3: the 0 is the standing one, x keeps its name |
| Equal widths | `and` keeps the leading digit, so its width is known. `xor` loses it, so 1 to max(1, a−1). A division always takes the funded row |
| One digit | a product with it is 1 or m wide; a shift of it may leave 0, so 1 is possible; a division by it has remainder 0 and construction a + 4 |
| Shift by zero | x again, but as a new value with its own number, paid in full: `shl` at R = a + 1, `shr` at R = a (fault 6) |

## Where the Lean text says less, more or something else

**Less**
1. Sets with a gap (`shl` with a = 1, `mul` by one digit) are given by their two ends. Said in OPERATIONS.md.
2. The page infers that *each* number of S occurs. Lean proves it of the two ends, and for `divmod.funded` of neither. For the division `sharper/Sharper.lean` now has all of it.
3. The phases of an event are not modelled. `e4run` names only the phase of a refusal, and that is compared, not proved.
4. No step schedule, so nothing says that γ counts steps. The page's DIVISION file has no counterpart.
5. The certified stop: Lean gives each left shift its price and proves that it is refused all the same (`shl_certified`). `e4run` writes `null`; the unwritten ends 2^p + i − j of S and D have no counterpart.
6. Limits of a build, incomplete runs, no room for the buffer: nothing.
7. `division_event` says that *some* q and r have the three names. The reviewer found this. The value is proved right.

**More**
8. A division by a positive divisor has exactly one such q and r; the ranges of digits are enough to settle an event (`digits_enough`).

**Something else**
9. Four quotations marked PROPOSED no longer stand in the page: two in `Digits.lean` ("It says that this sweep reads …", "A digit above an operand's width is never read"), two in `Names/Run.lean` (the three values of a division, the first slot of ⟨0, x⟩). The sense is the same. Check 1 reads only quotations marked SOURCE. When the page is in the repository, make them SOURCE with today's words.
10. "The page of dot/0430" in eight places: the page has a new home. `Program.lean` names a file `EXTENSION.md`, which is now OPERATIONS.md.
11. **`bitSteps` promises too much**: "With the decision only this line changes here." For 2(m+1) that isn't so, since `andQuote` hands it R = min(a,b) and not m. See [5-CHOICES.md](5-CHOICES.md). Corrected in `patch/nits.patch`.

# 4. The changed wording of the page

No theorem and no definition depends on it. I applied both patches and looked at each changed sentence.

| Sentence | In the Lean text |
|---|---|
| **must**: exit and judgement of an incomplete run | nothing; Lean has no limits |
| ⟨0, x⟩: x isn't formed either | already so: `primEffect`, and an example in `Checks4.lean` with the name of x |
| γ isn't the count of steps in two rows | nothing claims it |
| "both profiles", "Neither E3 name" | already so: the reader gives a4-pair analyses and rules |
| the written order of members | the record isn't modelled |
| how to get the frozen input page | two quotations in `Decode.lean` come from today's file; check 1 finds them |
| forms of `builtin_pool`, W and C; the entry; each site in one place | already so in `Decode.lean`: labels may repeat, W and C are numbers, the entry has a root and one parameter, a site under two rules stops |

SOURCE for the last row: reading `document`, `definition` and `expr`. I ran no document for it. NOT RUN: `3-may.patch` and `all-yes.patch`.
