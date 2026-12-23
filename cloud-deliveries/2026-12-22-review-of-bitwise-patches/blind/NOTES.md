# Notes of a blind reader of E4

Read: only the six files of `blind/`. `blind.py` is the evaluator, `check.py` my checks.
Inputs below are {"op",x,y,W,C}; `stop` is null unless given.

## (a) Places that leave a choice

Marked **OPEN** if the text does not settle it, *settled* if a second passage does (then the first alone misleads).

1. **OPEN · The `phase` of a stop before the quote.** EDITION E4-e: "the event has no phase: `fragments` is `[]`, and `requested`, `deficits` and `attempted_debit` are `null`." MEMBERS: "`phase` | | text | the phase that ended the event: `Commit`, `WorkCheck`, `PairCheck`, `ConstructionCheck` or `HostStop`."
   Readings: `"HostStop"` (always there, a text; `stop.phase` is `HostStop` on every interruption); or `null` (no phase was reached). Taken: `"HostStop"`.
   {mul,0,0,0,0, stop before-quote}.
2. **OPEN · The price of `add`, `sub`, `compare`.** "all 25 old rows keep their price." No formula of p (all three) or of γ and w (`add`, `sub`) is in these files. Shown as `"unknown"`: p, T, w and what depends on them. To choose the branch I need w; I use p = bits(2(a+b+2)), and γ = 2(m+1) for `add` and `sub`. This is a guess by analogy with the bitwise rows, used only for passed or refused. It may choose the wrong branch for W near w: {add,0,0,W,9} for W about 24, {compare,0,0,W,2} for W about 24.
3. **OPEN (only for a reader without the pages) · p of the descriptor file.** `descriptor-rows.json`: "Letters as in EDITION.md, table E4-b; p=bits(2(a+b+2))." For the shifts the table gives another p. Taken: the table; MEMBERS says "the shifts have their own". The json's shift formulas write their own bits(...) out, so only the note misleads. {shr,0,0,99,9}: p = 3, by the note 4.
4. *settled* · **"where d is the number of D if D has only one"** and an interval with equal ends. "`exact_width` and `exact_deficit` are the sole number of S and of D, also if they are written as an interval with equal ends" settles these two, but the sentence about `deficits` does not say it again. Taken: the same for `deficits` and `requested`. {shr,0,2,0,0}: deficits [w,1] or [w,null]. {xor,1,1,0,0} likewise.
5. *settled* · **D may have one number when S has more.** "`requested` in the event's line then has the number of S as its second number if S has only one". "then" could be read as "when D has one". Taken: S alone decides `requested`, D alone decides `deficits`. {shl,2,1,0,4}: S = 2..3, D = 0..0, so requested [w,null], deficits [w,0].
6. *settled* · **Merging of point and interval.** "if the point and the lower end … both become 0, they are one piece, and D is the interval from 0 to the image of the upper end." Kind `interval`, `point` gone, also when the upper end is 0 (0..0), and also on a certified stop. {shl,1,2,0,3}: 0..1; {shl,1,2,0,4}: 0..0. With C = 1 the point is 0 and the lower end 2, with C = 2 it is 0 and 1..2: two pieces. {shl,1,2,0,2} separates "neighbours merge" from "neighbours stay".
   (All these are priced: at W = 0 the certificate starts at b = 3.)
7. *settled, easy to miss* · **`minimum` on a certified stop.** MEMBERS: "the least number of D"; EDITION: "as D writes it … If D has a point, it is the point … Else it is the lower end, 0 or the expression." {shl,2,4,0,0}: `{"minus":0,"plus":2,"power":2}`, not 6. {shl,1,4,0,0}: 1.
8. *settled* · **An end whose image is 0 exactly.** "0 if 2^power + plus ≤ minus + C": at equality 0, not an expression that means 0. {shl,2,4,0,6}.  CHANGED 22 ("if it is above 0") agrees.
9. **OPEN, small · A certified stop and "the number of D if D has only one".** If both ends exceed C, D has more than one number; if both are 0, d = 0. Consistent, but the text never says that the test is on the meanings of the ends, except for the three classes. Taken: meanings. No input found where another reading is sensible.
10. **OPEN, small · Order of the certificate and of a stop `hold`/`commit`.** "If the event is refused before it reaches `hold` or `commit`, the refusal is the end". Certified stop taken as a refusal. {shl,0,4,0,0, stop hold}.
11. **OPEN, small · `primitive` of a wrong kind at `hold`.** "`add.natural` and `sub.natural` keep their route at a stop under the full hold". Kept route taken to be `natural-add` / `natural-sub` with `result_source` `"unreached"`; `add.wrong-kind`, `compare` and the seven get `route` `"unreached"`. "Their route" could also mean the row's name. {add,0,0,99,9, stop hold}. "All three" also includes `position_check` in a stopped `compare`: there, `"unreached"`.
12. **OPEN, small · "both natural rows of `compare`".** The names of these two rows stand nowhere here; MEMBERS has only one route, `natural-compare`. Nothing I write needs the names.
13. **OPEN, small · `bits(left\|right)`** in the table of E. The backslash can be the escape of a Markdown table or part of the text. Taken: `bits(left|right)`. It matters byte for byte. {or,0,0,0,0}.
14. **OPEN, small · `price_row`.** "the row's name; for the two old operations `add` and `sub`". Taken: `mul.natural`, `divmod.funded`, `shr.natural` (also far), but plain `add`, `sub`.
15. *settled* · **t for the bitwise size pass.** "from min(t,v)−1 down to c−1 … none if min(t,v) < c". For `or`/`xor`, t = m, so t never cuts anything; it works only for `and`. At c = 1 both operands go down to 0 also when the result is 0: {xor,1,1,99,9} gives 0..0 for both. {or,2,1,99,9}: operand 2 has no range (1 < 2). {and,2,1,99,9}: operand 1 starts at 0, not 1.
16. *settled* · **Emission of `mul` with a factor 0.** {mul,0,2,99,9}: size pass reads operand 2 0..1, emission 0..0. "the whole width unless a factor is 0" is right.
17. *settled* · **Which zero is it.** `shr` emission "none if y ≥ a": with x = 0, y = 0 the digit 0 is copied ({shr,0,0,99,9}: range 0..0), but `shl` "none if x = 0" ({shl,0,0,99,9}: `[]`). The two rows treat zero differently; a reader may take it for a slip.
18. *settled* · **L at b = 1.** The general rule 2^(b−1) would give 1; the text sets 0. `shl` S at a ≥ 2, b = 1 uses this L, which stands only in the `shr` row. {shl,2,0,0,0}: S = 2..3.
19. *settled* · **The far edge.** b > bits(a), where bits(a) is the width of the width. {shr,1,1,99,9} near (1 ≤ 1); {shr,1,2,99,9} far; {shr,2,2,99,9} and {shr,3,3,99,9} near; {shr,2,4,99,9} far. The far row is sized: refused by C = 0 it has WorkHold, ConstructionCheck, Release and no SizePass; its Quote keeps `[w,null]` though c = 1 is known.
20. *settled* · **Two letters with two meanings.** `K`, `L` of `e4_price` against K, L of the prices, said in the text. In `divmod.short` K is always 1 and L always a.
21. **OPEN, outside MEMBERS · Value of an event stopped after Commit.** The value is formed and paid, but the projection has only `stop`. My `value` gives the value. {add,0,0,99,9, stop commit}.
22. **OPEN, outside MEMBERS · Notation of a compared result.** I write `["case","order",3,k,["tuple",[]]]` after the pool form of EXAMPLE.
23. *settled* · **Absent or null.** `primitive` at a before-quote stop is an absent member in the record; my output, whose members are fixed, gives `null`.
24. **OPEN, small · Pool label of zero.** `source.literal` "the pool label as written" against `reference`. In all event members I use `["canonical","natural-zero"]`, also in `divisor_classification.reference` and in the ranges. If both operands are zero, two ranges have the same reference and only `position` tells them apart. {mul,0,0,99,9}.

## (b) Wrong, contradictory or missing

- Contradiction in wording: item 1 (no phase / `phase` always a text).
- Missing: ADD, SUB, COMPARE (p, γ, w), and E3's EDITION. `natural_*_price` and `b8_price` list the members, and R, T = 4p and `compare`'s γ, but nowhere p. One line with the three formulas would make the text complete for these.
- "S has the constructions that the two widths allow" is not true of `divmod.funded`, as the table itself admits. Smallest: a = 3, b = 2 (4 ÷ 2): S = 5..7, but only 5 and 6 occur. So with C = 6 the record says `undetermined` though no such division can lack construction. All other S are exact (check below), so the general sentence could carry the exception.
- "`shl.natural`: a+U, with U = 2^b−1; see L in the next row", and "L and U are the least and the greatest amount of width b" stands inside the `shr` cell. Correct, but a definition above the table would be easier.
- "The size pass runs also if C = 0" needs "except the far row"; the next bullet gives it only indirectly.
- `runtime/a4_nat.h`, `cases/`, and the pages under `docs/spec/` are cited and not available to me.
- No false number found. The w of 7÷1, 7÷3, 7÷7 and G27 in DIVISION-PRICE part 4 agree with the formula by hand or by program.

## (c) My checks (`python3 -B check.py`)

- EXAMPLE line 4 (7 ÷ 3, W = 100, C = 6): the nine members both sides have, whole fragments included, are equal with v7, v3 renamed to x, y and `paid_event` left out.
- All pairs x, y < 64, nine operations: c ≤ R; c is the width really formed (`divmod.zero`: 3); w = a+b+R+T+γ; for the seven new names, commits at exactly [w,c], refused with nothing paid at [w−1,c] and [w,c−1].
- `divmod.funded`: the schedule of DIVISION-PRICE section 1 counted round by round gives q, r and γ for all of these pairs.
- S contains every real c for each pair of widths up to 6. It is exactly the set of these, except `divmod.funded` at widths (3,2), (4,2), (5,2), (5,3), (6,2), (6,3), (6,4).
- D is the image of S under max(0,s−C) for all C < 75, merged forms included.
- Certificate: W < 40, y < 300, x in {0,1,2,5}, each with eleven C at the edges (38,432 certified stops): w > 2^(b−1) > W, and the expressions mean the same S and D, with the same kind, as the plain numbers would.
- 100,000 random lines take about 10 s.
- For `add`, `sub`, `compare` nothing here checks w or the branch chosen by the guess of item 2.
- Limit of this program: a `shl` result longer than 2^26 digits gives `{"incomplete":...}` in place of a commit.
