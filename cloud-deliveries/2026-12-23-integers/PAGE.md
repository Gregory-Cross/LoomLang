# Integers · trial profile `trial-integers`

**PROPOSED.** This page is a trial and no edition. It adds seven operations on integers to edition 4. This is its second text: the second evaluator was built from the first, and [its author's questions](second/QUESTIONS.md) are answered here. No rule, price or record changed between the two. Nothing here changes a rule, a price or a record of an older profile.

**How to read it.** `trial-integers` is read like `a4-pair`. [E4](../../compiler/m2/editions/E4/EDITION.md) and its files MEMBERS and DIVISION hold, and through them E3, with exactly the changes of this page. "E4" means the page after patch 10 of the review of edition 4 (SHA-256 of EDITION.md, MEMBERS.md and DIVISION-PRICE.md in [checks/pins.json](checks/pins.json)). Where E4 says "a4-pair", read "trial-integers" too; `profile` in a record is the profile's own name, also in the lines of an old operation. "The seven" in E4 stays the seven of E4. The new ones are called *the integer operations* here, and "the ten operations of `prim`" in MEMBERS are seventeen. The descriptor and its digest are not part of the trial.

**Words**, besides those of E4.
- A *natural* is 0, 1, 2, … as in E4. Where MEMBERS says *number* for the form of a member, it means a natural, as before. A *negative* is −1, −2, −3, … An *integer* is a natural or a negative. A *number* in the rules below is an integer.
- The *magnitude* |z| of an integer is the natural without its sign. The *width* of an integer is the width of its magnitude: bits(z) = bits(|z|). So −4 has width 3, like 4.
- *Like* signs: both operands are naturals, or both are negatives. *Unlike*: one of each. Zero is a natural.

## I-a · The form of an integer

**Value.** There are two rows of numbers: the naturals, and the negatives. A negative is a value of a new kind, `negative`. Its header has the kind and the width. Its digits are those of its magnitude, which is at least 1. The naturals are the naturals of E4, unchanged. So 5 as a natural and 5 as an integer are one value, and there is one zero in the whole language. No negative has the magnitude 0, so −0 can't be written or formed.

**Who pays for the sign.** Nobody separately. The sign is the kind, and the kind belongs to the tag that the first digit of every number pays for (DESIGN §15.11). To form −4 costs 3 construction, as to form 4. h(z), the contribution of an integer, is its width.

**Start document.** The pool takes two more spellings: `["negative",n]` with a number n in decimal, and `["negative",w,s]` with w and s as in `["natural",w,s]`, both for the magnitude. `["negative",5]` and `["negative",3,"101"]` are −5. A magnitude 0 is a document error in either spelling, and so is either spelling under another profile. No two labels hold equal contents, as before; 5 and −5 differ. A number with a minus sign stays an error of the text.

**Name.** A negative of the pool is called by its label. A formed one is `["formed",k]`.

**In a record.** A negative is written as a JSON number with a minus sign, `-5`, wherever E4 writes the value itself as a number or in a text: the result of a run, a failure's argument, `⟨-5,3⟩`. All widths, prices and counts stay naturals.

**Old operations on a negative.** For every operation of E4 a negative is a wrong kind: `add`, `sub`, `compare`, `mul`, `divmod`, `shl`, `shr`, `and`, `or`, `xor` with a negative operand, `get` with a negative index or a negative in place of the tuple, `length` of a negative. The answer is the admitted none, at the price of the wrong kind of that operation, with h as above. In `case_of` and in a pattern a negative is no case.

**Between naturals and integers.** There is no operation for either way.
- *Up:* a natural is an integer. It costs nothing and forms nothing.
- *Down:* `icompare` with 0 tells whether z is a negative. If not, z already is a natural and every operation of E4 takes it. `iabs` always gives a natural.

## I-b · The operations

**Written** `["prim",op,[left,right]]` for `iadd`, `isub`, `imul`, `idivmod`, `icompare`, and `["prim",op,[operand]]`, with exactly one operand, for `ineg` and `iabs`. A site stands at one place only, but the two operands of one binary `prim` may be the same site, as in E4. Under another profile these names are document errors, as other unknown names are.

The integer operations are priced operations like those of E4: operands in written order, then one event with that name in `event`. The screen of E4-d covers their operands, also the one of `ineg` and `iabs`.

**What they give.** x is the left and y the right operand, or x the only one.

| Operation | Integers |
|---|---|
| `iadd`, `isub`, `imul` | x + y, x − y, xy. Never cut off at 0 |
| `idivmod`, y ≠ 0 | the tuple ⟨q,r⟩ with x = yq + r and 0 ≤ r < \|y\| |
| `idivmod`, y = 0 | the admitted *undefined*, below |
| `icompare` | `order.0(⟨⟩)`, `order.1(⟨⟩)`, `order.2(⟨⟩)` for x < y, x = y, x > y |
| `ineg` | −x; 0 gives 0 |
| `iabs` | \|x\| |

If an operand is a tuple or a case, the answer is the admitted none.

A result that isn't below 0 is a natural of E4. The remainder always is.

**Undefined.** `undefined` is a fourth built-in choice, with 1 case. It stands beside `option`, `order` and `truth` everywhere: in `choices` of `start_context` with count 1, and in the ground for a built-in choice declared again. The *admitted undefined* is the value undefined.0(⟨⟩). Every start has it, as it has the admitted none, and it is named by the same rule: by its label if the start uses an undefined.0(⟨⟩) of the pool, else `["builtin","undefined"]`. Its payload is the empty tuple by its name in this start. Handing it on forms nothing.

## I-c · Prices

a and b are the widths of x and y, m = max(a,b). B = b+1. For the binary rows p = bits(2(a+b+2)), for `ineg` and `iabs` p = bits(2(a+2)). For all rows on integers **w = α + R + T + γ**, with α = a+b, or α = a for one operand. For division K = a−b+1 and N = 2B + 2K(3B+1) + 2b + 3, as in DIVISION.

| Row | When | R | T | γ | c |
|---|---|---|---|---|---|
| `iadd.sum` | like signs | m+1 | 4p | 2(m+1) | bits(x+y) |
| `iadd.difference` | unlike signs | m | 4p | 2m | bits(x+y) |
| `isub.sum` | unlike signs | m+1 | 4p | 2(m+1) | bits(x−y) |
| `isub.difference` | like signs | m | 4p | 2m | bits(x−y) |
| `imul.integer` | | a+b | 8p | 2(ab+a+b) | bits(xy) |
| `idivmod.undefined` | y = 0 | 0 | 0 | 1 | 0 |
| `idivmod.short` | y ≠ 0, a < b, x ≥ 0 | a+4 | 8p | a+4 | a+4 |
| `idivmod.short-negative` | y ≠ 0, a < b, x < 0 | b+4 | 4p | 2b+4 | 3 + 1 + bits(r) |
| `idivmod.funded` | y ≠ 0, a ≥ b, x ≥ 0 | a+4 | B+8p | N | 3 + bits(q) + bits(r) |
| `idivmod.funded-negative` | y ≠ 0, a ≥ b, x < 0 | a+5 | B+10p | N+1 | 3 + bits(q) + bits(r) |
| `icompare.header` | unlike signs, or a ≠ b | 3 | 4p | 1 | 2 |
| `icompare.digits` | like signs and a = b | 3 | 4p | 1+2m | 2 |
| `ineg.integer`, `iabs.integer` | | a | 2p | a | a |
| `iadd.wrong-kind`, `isub.wrong-kind`, `imul.wrong-kind`, `idivmod.wrong-kind`, `icompare.wrong-kind`, `ineg.wrong-kind`, `iabs.wrong-kind` | an operand is a tuple or a case | 0 | 0 | 1 | 0 |

For a wrong kind α is the sum of the h of the operands: w = h(x)+h(y)+1, or h(x)+1 for one operand. A wrong kind goes before `undefined`: a tuple divided by 0 gives none.

**What a quote may use:** the headers of the operands, which are kind, width and, at width 1, the zero mark. Nothing else. The zero mark serves only to know y = 0 for `idivmod`. `icompare` looks at the signs first, then at the widths. The sign of `isub` goes by the kinds: 3 − 0 is `isub.difference`, −3 − 0 is `isub.sum`.

**Phases** (E4-b).

| Kind of row | Rows |
|---|---|
| sized | `iadd.sum`, `iadd.difference`, `isub.sum`, `isub.difference`, `imul.integer`, `idivmod.short-negative`, `idivmod.funded`, `idivmod.funded-negative` |
| paired | `idivmod.short`, `icompare.header`, `icompare.digits`, `ineg.integer`, `iabs.integer` |
| work only | `idivmod.undefined` and all wrong kinds |

**S for a refused WorkCheck of a sized row** (E4-b). It goes by the widths and the row alone. INFERENCE: each number of S occurs for some operands of these widths in this row, with the one exception that the table names. For a given pair of signs fewer can occur: −1 + −1 can't have width 1, and neither can a product with m > 1 whose factor of width 1 is −1.

| Row | S |
|---|---|
| `iadd.sum`, `isub.sum` | set {a+1} if a = b ≥ 2, else set {m, m+1} |
| `iadd.difference`, `isub.difference` | interval 1..max(1,a−1) if a = b; interval 1..m if a and b differ by 1; else set {m−1, m} |
| `imul.integer` | set {1, m} if min(a,b) = 1, else set {a+b−1, a+b} |
| `idivmod.short-negative` | interval 5..b+4 if a = b−1, else set {b+3, b+4} |
| `idivmod.funded` | interval a+4..a+4 if b = 1, else interval max(5,a−b+4)..a+4. 7 doesn't occur for a = 3, b = 2 |
| `idivmod.funded-negative` | interval a+4..a+4 if b = 1. Else the interval from 5 if a = b, from 6 if a = b+1, from a−b+4 if a ≥ b+2; up to a+5 if a ≤ 2b−3, else up to a+4 |

There is no certified stop.

**Digits read,** as ranges (E4-b).

| Row | Size pass | Emission, shown in Stage |
|---|---|---|
| `iadd` and `isub`, `.sum` and `.difference` | operand 1, 0 to a−1, `column`; operand 2, 0 to b−1, `column` | the same |
| `imul.integer` | operand 1, 0 to a−1, `column`; operand 2, 0 to b−1, `column` | operand 1, 0 to min(a,c)−1, `column`; operand 2, 0 to min(b,c)−1, `column` |
| `idivmod.short` | no size pass | operand 1, a−1 to 0, `remainder-emission` |
| `idivmod.short-negative` | operand 1, 0 to a−1, `complement`; operand 2, 0 to b−1, `complement` | the same |
| `idivmod.funded` | operand 1, a−1 to 0, `dividend`; operand 2, b−1 to 0, `compare`; and if q ≠ 0, operand 2, 0 to b−1, `subtract` | the same |
| `idivmod.funded-negative` | operand 1, a−1 to 0, `dividend`; operand 2, b−1 to 0, `compare`; if \|x\| ≥ \|y\|, operand 2, 0 to b−1, `subtract`; and always operand 2, 0 to b−1, `complement` | the same |
| `icompare.digits` | no size pass | operand 1, then operand 2, each from a−1 down to the highest place at which the magnitudes differ, or to 0 if they are equal, `compare` |
| `icompare.header` | no size pass | none, the member is `[]` |
| `ineg.integer`, `iabs.integer` | no size pass | operand 1, 0 to a−1, `copy` |
| `idivmod.undefined`, every wrong kind | no size pass | no member `digit_ranges` |

## I-d · Where the prices come from

INFERENCE. This section adds no rule. It counts steps as E3-b and DIVISION do: one step is the work at one place of a pass, with the digits read there, the carries, and the digit written. α pays for the operands, R for the cells of the result, T for fields of p digits. Reading a header costs nothing, so neither does a sign.

- **Sum.** With like signs the magnitudes are added and the sign is kept. That is the addition of E4: m+1 columns, twice.
- **Difference.** With unlike signs the magnitudes are subtracted, and the sign is that of the larger one. Nobody knows which is larger before the last column. One upward pass of m columns therefore keeps both differences, |x|−|y| and |y|−|x|: two borrows, and for each the highest place with a digit 1. At the end one of the two has no borrow; that is the magnitude, and its width is known. The emission forms this one in m columns. So γ = 2m. Four fields: the place, the state (two digits and two borrows, 16 values, and p ≥ 4), and the two highest places. The emission needs only one of these two; the other then tells which difference is written, by m+1 or m+2, which no place reaches. No column m+1 is needed, since a difference has no more digits than the larger operand.
- **Product.** The magnitudes are multiplied as in E4. The sign follows from the kinds, but a product 0 is the natural 0, which the size pass shows.
- **Short division, x ≥ 0.** q = 0 and r = x, as in DIVISION: a+1+3 cells, one step each.
- **Short division, x < 0.** Here 0 < |x| < |y|, so x = −|y| + (|y|−|x|): q is −1 or 1 and r = |y|−|x|. An upward pass of b columns finds bits(r). The emission forms r in b columns, then the one digit of q and three cells of the tuple: 2b+4. Four fields: place, borrow with digits and pass (16 values), highest place, cells formed.
- **Funded division, x ≥ 0.** The magnitudes are divided by the schedule of DIVISION. q is negative if y is and q ≠ 0.
- **Funded division, x < 0.** Let |x| = |y|Q + s with 0 ≤ s < |y|. If s = 0, then |q| = Q and r = 0. Else x = −|y|(Q+1) + (|y|−s), so |q| = Q+1 and r = |y|−s. The schedule of DIVISION finds Q and s. Three changes make it give q and r:
  1. In the first pass, step 4 of a round also notes the lowest place t with quotient digit 0, or K if there is none. Then Q+1 has the digits of Q above t, 1 at t, and 0 below. Its width is that of Q, or one more if all digits of Q are 1.
  2. The last sweep (iii) goes up instead of down, over places 0 to b−1. At each place it takes the digit of |y|−s with borrow. It notes the highest 1 of s and the highest 1 of |y|−s. If s has none, s = 0. So after the first pass it is known which of the two cases holds and how wide q and r are. In the second pass the sweep writes r: its digit at each place below the width of r, or the one digit 0 if s = 0.
  3. The second pass has one more step between load and rounds, for the digit of Q+1 at place K. It is carried out if t = K and s ≠ 0, otherwise skipped.

  So the two passes have N+1 steps. The result can have one digit more, so R = a+5. Two more fields are needed, for t and for the width of |y|−s: T = B+10p. All values of the fields are below 2^p, as in DIVISION: t ≤ K ≤ a, the 15 positions in the schedule are below 16, and the number of cells formed is at most a+5 < 2(a+b+2).
- **Comparison.** Unlike signs or different widths decide by header. Else the digits are scanned from the top, one step for each digit of both, 2m as in E4; between two negatives the larger magnitude is the smaller number.
- **`ineg`, `iabs`.** One pass over a digits: read one, write one. The headers give c, so there is no size pass. Two fields: the place and the digit.
- **Undefined.** The headers decide, and an answer that is there already is handed on. So it is priced like a wrong kind.

## I-e · Names and order

A committed `iadd`, `isub`, `imul`, `ineg` or `iabs` on integers forms one number, also if it is 0 or equals an operand. `icompare` of two integers forms one case, whose payload is the empty tuple. `idivmod.short`, `idivmod.short-negative`, `idivmod.funded` and `idivmod.funded-negative` form three values in one Commit: quotient, remainder, tuple, in this order. `idivmod.undefined` and the wrong kinds form nothing and take no number. A computed zero is `["formed",k]`.

## I-f · Members of the records

The lines, members and phases are those of MEMBERS. What a row of this page shows is that of its cousin in E4, with these differences. Where a table here lists members, it lists all: `integer_price` has no `m`, no `L` and no classification of the divisor, for the headers show these.

**`operand_headers`,** for old and new operations: `kind` can be `negative`; then `width` is there. For `ineg` and `iabs` the list has one item, with position 1.

**The header of a number** in an analysis or a match is `{"kind":"negative"}` for a negative.

**`source`** of the integer operations has `operands`, one item for each written operand. `pending_primitives` lists them like the others; for a unary one `position` is 1.

**Quote.** The members are `integer_price`, `operand_headers`, `phase`, `requested`. `requested` is [w,`null`] for a sized row, [w,c] for a paired one and [w,0] for a work-only one. `integer_price` has:

| Rows | Members |
|---|---|
| two integers, but `idivmod.undefined` | `R`, `T`, `a`, `alpha`, `b`, `gamma`, `p`, `route`; the two funded rows also `K` |
| `idivmod.undefined` | `R` 0, `T` 0, `a`, `alpha`, `b`, `gamma` 1, `route` |
| `ineg.integer`, `iabs.integer` | `R`, `T`, `a`, `alpha`, `gamma`, `p`, `route` |
| wrong kinds | those of the price of a wrong kind in MEMBERS; `contributions` has one number for each operand |

`route` is the row's name.

**Checks.** As in E4 for sized, paired and work-only rows. In `width_evidence` of a sized row, `symbolic_deficit` has `price_row` the row's name, `operands` both references, and `expression` the text `max(0,E-C)` with E = `bits(left+right)` for `iadd`, `bits(left-right)` for `isub`, `bits(left*right)` for `imul`, `3+bits(quotient)+bits(remainder)` for `idivmod`.

**SizePass.** As in E4: `construction`, `digit_ranges`, `phase`, and for `idivmod` `widths` with `quotient` and `remainder`.

**Stage,** and `publication` without `phase`:

| Rows | Members |
|---|---|
| `iadd`, `isub`, `imul`, `ineg`, `iabs` on integers | `binary_digits`, the digits of the magnitude, highest first; `digit_ranges`; `integer`, the result as a number, with a minus sign if it is negative; `reference`; `width` |
| the four rows of `idivmod` that form values | `construction`, `digit_ranges`, `header` (tuple of arity 2), `integer_stages`, `reference`, `slots`, `widths`. `integer_stages` has the quotient, then the remainder, each with `binary_digits`, `integer`, `reference`, `role` (`quotient`, `remainder`) and `width` |
| `icompare` on integers | `construction` 2, `header`, `order_witness`, `payload_source`, `reference`, `slots`, as for `compare` |
| `idivmod.undefined` | `construction` 0, `reference`, the admitted undefined |
| wrong kinds | `construction` 0, `reference`, the admitted none |

`order_witness` for unlike signs has `digit_ranges` `[]` and `method` `"sign"`, and nothing else. For like signs it is that of `compare`: `method` `"width"` with `widths` if a ≠ b, `"digits"` with `first_difference` if a = b.

**`primitive`.** If the event commits, `route` is the row's name, and `result_source` has the result's reference and the kind `constructed-sum` (`iadd`), `constructed-difference` (`isub`), `constructed-product` (`imul`), `formed-tuple` (`idivmod`), `order-case` (`icompare`), `constructed-negation` (`ineg`), `constructed-absolute-value` (`iabs`), `admitted-undefined` (`idivmod.undefined`) or `admitted-none` (wrong kinds). `position_check` is `"unreached"` and is there but for a committed `icompare` of two integers. If the event doesn't commit, all three are `"unreached"`, also at a stop at `hold`.

**Projection.** The access of a shown negative is `negative-payload` in place of `natural-payload`.

## I-g · What a refused or interrupted operation shows

By the kind of row, as in E4-b: a sized row refused for work shows S and D and reads no digit; refused for construction it has done its size pass and shows c; a paired row shows both deficits; a work-only row only that of work. It pays nothing, forms nothing and takes no number. A sign is always shown, since it stands in `operand_headers`.

Stops from outside follow E4-e without a change. A stop before the quote shows neither price nor headers.

## I-h · Limits of a build

As in E4-e. The limit on the length of a formed number goes by its width.

## I-i · Examples

SOURCE: from runs of the reference evaluator with the patch. The second evaluator writes the same.

| Operation | Operands | Answer | Price | Row |
|---|---|---|---|---|
| `iadd` | 3, 5 | 8 | [33,4] | `iadd.sum` |
| `iadd` | −3, −5 | −8 | [33,4] | `iadd.sum` |
| `iadd` | 3, −5 | −2 | [30,2] | `iadd.difference` |
| `iadd` | −3, 3 | 0 | [26,1] | `iadd.difference` |
| `isub` | 3, 5 | −2 | [30,2] | `isub.difference` |
| `isub` | 3, −5 | 8 | [33,4] | `isub.sum` |
| `imul` | −6, 7 | −42 | [82,6] | `imul.integer` |
| `imul` | −6, 0 | 0 | [54,1] | `imul.integer` |
| `idivmod` | 13, 3 | ⟨4,1⟩ | [130,7] | `idivmod.funded` |
| `idivmod` | 13, −3 | ⟨−4,1⟩ | [130,7] | `idivmod.funded` |
| `idivmod` | −13, 3 | ⟨−5,2⟩ | [142,8] | `idivmod.funded-negative` |
| `idivmod` | −13, −3 | ⟨5,2⟩ | [142,8] | `idivmod.funded-negative` |
| `idivmod` | −12, 3 | ⟨−4,0⟩ | [142,7] | `idivmod.funded-negative` |
| `idivmod` | 2, −9 | ⟨0,2⟩ | [58,6] | `idivmod.short` |
| `idivmod` | −2, 9 | ⟨−1,7⟩ | [46,7] | `idivmod.short-negative` |
| `idivmod` | −7, 0 | undefined.0(⟨⟩) | [5,0] | `idivmod.undefined` |
| `icompare` | −3, 5 | order.0(⟨⟩) | [25,2] | `icompare.header` |
| `icompare` | −3, −5 | order.2(⟨⟩) | [25,2] | `icompare.header` |
| `icompare` | −6, −5 | order.0(⟨⟩) | [36,2] | `icompare.digits` |
| `ineg` | 5 | −5 | [17,3] | `ineg.integer` |
| `iabs` | −5 | 5 | [17,3] | `iabs.integer` |
| `ineg` | 0 | 0 | [9,1] | `ineg.integer` |

−13 by 3: a = 4, b = 2, K = 3, B = 3, p = bits(16) = 5, R = 9, T = 3 + 50, N = 6 + 60 + 4 + 3 = 73, γ = 74, so w = 6 + 9 + 53 + 74 = 142. |x| = 3·4 + 1, so Q = 4, s = 1, q = −5, r = 3 − 1 = 2, and c = 3 + 3 + 2 = 8.

If −13 by 3 finds W = 50 and C = 5, it is refused for work. S is the interval 6..8, D is 1..3, `requested` is [142,`null`], `deficits` is [92,`null`], `classification` is `short`.

If 3 + −5 finds W = 997 and C = 1, the size pass runs and gives c = 2. Then come ConstructionCheck with `deficit` 1 and Release. `requested` is [30,2], `deficits` is [0,1], and nothing is paid.
