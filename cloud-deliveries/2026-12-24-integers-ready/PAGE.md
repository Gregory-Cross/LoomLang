# Integers: the rules

**PROPOSED.** One profile more, called `z-pair` here. It is `a4-pair` of edition 4 (SOURCE: `E4/EDITION.md` of the series, SHA-256 `a34917ad…`, "E4" below) with numbers below 0 and one operation more, `minus`. The page is written for the five leans of [OWNER.md](OWNER.md): one kind of number; x divided by 0 is ⟨0, x⟩; `sub` stays; a negative number is counted from −1; digit operations work on it. [CHOICES.md](CHOICES.md) says what changes with another choice. Whatever isn't said here is as in E4.

**Words**
- A *number* is a whole number. Its *mark* is 0 for 0, 1, 2, … and 1 for −1, −2, −3, …. Its *place* is where it stands in its row, counted from 0: n has place n, and −1−n has place n too. So 7 and −8 have place 7, 0 and −1 have place 0.
- bits(n) is the count of binary digits of n ≥ 0, with bits(0) = 1. The *width* of a number is bits(its place): 3 for 7 and for −8, 4 for 8, 1 for 0, 1, −1 and −2.
- h(v) is the width of a number, and 1 for a tuple or a case, whatever is in it.
- *none* is the value `option.0(⟨⟩)`. *less*, *equal*, *greater* are `order.0(⟨⟩)`, `order.1(⟨⟩)`, `order.2(⟨⟩)`.
- A price is [work, construction], as in E4. The mark stands in the header beside the width. Reading a header is free, and so is the mark, in work and in construction. E4's zero mark says "the place is 0" here: together with the mark it tells 0 from 1 and −1 from −2.

## 1. What the operations give

x is the left operand, y the right one.

| Operation | Two numbers | With a number below 0, for example |
|---|---|---|
| `add` | x + y | −2 + −3 = −5 |
| `sub` | max(x − y, 0) | 5, −3: 8. −3, −5: 2. −5, 3: 0 |
| `minus` (new) | x − y | 3, 5: −2. −x is `minus(0, x)` |
| `mul` | xy | −2, 3: −6 |
| `compare` | less, equal or greater, in the order … −2, −1, 0, 1 … | −3, 2: less |
| `divmod`, y ≠ 0 | the tuple ⟨q, r⟩ with x = yq + r and 0 ≤ r < \|y\| | 7, −3: ⟨−2, 1⟩. −7, 3: ⟨−3, 2⟩. −7, −3: ⟨3, 2⟩ |
| `divmod`, y = 0 | the tuple ⟨0, x⟩ | −7, 0: ⟨0, −7⟩ |
| `shl` | ⌊x·2^y⌋ | −3, 2: −12. −5, −1: −3 |
| `shr` | ⌊x·2^(−y)⌋ | −7, 1: −4. −7, 8: −1. 5, −2: 20 |
| `and`, `or`, `xor` | digit by digit. A number below 0 has endlessly many digits 1 in front; digit i of −1−n is the opposite of digit i of n | −1 `and` 6 = 6. −1 `xor` 6 = −7 |

If an operand is a tuple or a case, the result is none, as in E4, also for `minus` and also if the divisor is 0.

**Everything else that editions 3 and 4 have**

| Where | With a number below 0 |
|---|---|
| entry, `local`, `literal`, `call`, `let` | nothing new: [1,0], `let` [0,0]. A number below 0 may be the input, a literal, an argument, a part of a tuple or a case, and the result |
| `tuple` of j values | [sum of h + j + 1, j + 1]. It counts h(−8) = 3 |
| `case` | [h(v) + 2, 2] |
| `length` of a number | none, [h + 1, 0]. The length of a tuple is never below 0 |
| `get(t, i)`, i below 0, t a tuple | none, by the row `get.outside`: [h(t) + h(i) + 1, 0]. No digit of i is read. It does **not** count from the end |
| `get(x, i)`, x a number | none, `get.wrong-kind`, the same price |
| analysis (`case_of`) of a number | none, without a branch, also if there is an `else` |
| a rule's pattern | a variable matches every number, a constructor none |
| W, C, positions, counts, case numbers, ordinals, visits | stay 0 or more |
| the order over all values (DESIGN §16.4) | numbers by size, those below 0 first |

## 2. The document and the names

- `"profile":"z-pair"`. In the pool a number may be written `-5`, a minus sign and a decimal above 0 without a leading zero, or `["negative",w,s]`, where s is the text of the w digits of the place, the lowest first. So −7, with place 6, is `["negative",3,"011"]`, and −1 is `["negative",1,"0"]`. −0, −01 and a superfluous highest 0 are document errors. Outside of texts a minus sign may stand nowhere else in a document. No two labels hold equal contents, in whatever spelling.
- `["prim","minus",[left,right]]` is the new form. The screen before the entry (E4-d) covers its operands as it does those of `add`. In every older profile `minus`, a minus sign and `negative` stay document errors.
- Names are those of E4-c. There is one zero and it has the fixed name of E4. −1 has none. `minus` forms one value; `divmod` with y ≠ 0 forms three, quotient, remainder, tuple; with y = 0 only the tuple, and its second slot keeps the name of x.

## 3. Prices

a and b are the widths of x and y, m = max(a, b). **s and t are their marks,** so 1 for an operand below 0, else 0. For two numbers **w = a + b + R + T + γ**. Unless the row says otherwise, p = bits(2(a+b+2)).

A row `….natural` and `divmod.funded` are those of E3 and E4, unchanged: s = t = 0. A row `….integer` takes the same operation if s or t is 1. With s = t = 0 its formula gives the old price, but for `sub`: there the old row has less room, a in place of m+1, since x − y can't be longer than x. `minus.integer` holds for all marks. `compare`, `divmod.zero` and `divmod.short` have one row for all marks.

| Row | When | R | T | γ | c | Kind |
|---|---|---|---|---|---|---|
| `add.natural`, `add.integer`, `minus.integer`, `sub.integer` | | m+1 | 4p | 2(m+1) | width of the result | sized |
| `sub.natural` | s = t = 0 | a | 4p | 2(m+1) | width of the result | sized |
| `compare.different-width` | the marks or the widths differ | 3 | 4p | 1 | 2 | paired |
| `compare.same-width` | the marks and the widths agree | 3 | 4p | 1+2m | 2 | paired |
| `mul.natural`, `mul.integer` | | a+b+st | R+8p | ab + sb + ta + 2R | width of the result | sized |
| `divmod.zero` | y = 0 | 3 | 0 | 1 | 3 | paired |
| `divmod.short` | y ≠ 0, a < b, x ≥ 0 | a+4 | 8p | R | a+4 | paired |
| `divmod.short-integer` | y ≠ 0, a < b, x < 0 | b+4 | b+8p | b+R | 4 + width of r | sized |
| `divmod.funded`, `divmod.integer` | y ≠ 0, a ≥ b. B = b+1, K = a−b+1, K′ = K+st | K′+b+3 | B+K′+8p | B + K(B+1) + b + tK′ + R | 3 + widths of q and r | sized |
| `and`, `or`, `xor`: `.natural`, `.integer` | | next table | 4p | R+1 | width of the result | sized |
| any `.wrong-kind` | an operand is a tuple or a case | 0 | 0 | 1 | 0, w = h(x)+h(y)+1 | work only |

| R of the digit operations | both ≥ 0 | one below 0 | both below 0 |
|---|---|---|---|
| `and` | min(a, b) | width of the operand that is ≥ 0 | m |
| `or` | m | width of the operand that is below 0 | min(a, b) |
| `xor` | m | m | m |

**Shifts.** The number is moved by k = |y| places: to the left for `shl` with y ≥ 0 and `shr` with y < 0, else to the right. Let l = 2^(b−1), but 0 if b = 1, and u = 2^b − 1. Then l+t ≤ k ≤ u+t. a₀ is a, but 0 if x = −1.

| Row | When | R | p | T | γ | c | Kind |
|---|---|---|---|---|---|---|---|
| `shl.zero`, `shr.zero` | x = 0: `shl.zero` whatever y is, `shr.zero` if y < 0. This row goes before all others; each forms one number | 1 | 3 | 12 | 1 | 1 | paired |
| `shl.natural`, `shl.integer`, `shr.integer` to the left | x ≠ 0 | a+u+t | bits(2(R+2)) | 4p | b+R+t | max(1, a₀+k) | sized |
| `shr.natural`, `shr.integer`, `shl.integer` to the right (for `.integer` x ≠ 0), near | b ≤ bits(a) | max(1, a−l−t) | bits(2(a+2)) | 4p | b+R+t | max(1, a−k) | sized |
| the same, far | b > bits(a) | 1 | bits(2(a+2)) | 4p | 1 | 1; the result is 0 or −1 | sized by its headers |

`.natural` is for s = t = 0, `.integer` for s or t = 1. 0 shifted right by y ≥ 0 has the row `shr.natural`, as in E4.

**Examples.** 2 + 3 and 2 + −3 cost [29,3] and [29,1]. −2 · −3 costs [56,3]. −7 by 3 has a = 3, b = 2, B = 3, K = 2, p = 4, R = 7, T = 37, γ = 3+8+2+0+7 = 20, w = 69, c = 3+2+2 = 7.

**Possible constructions, S.** E4 writes them on a refusal for work, from the headers alone. {…} is a set, i..j an interval; E4-b says how S and D stand in the record. The old rows keep those of E4-b, such as {a+1} for `add.natural` if a = b ≥ 2, else {m, m+1}.

| Row | S |
|---|---|
| `add.integer` with s = t; `minus.integer` with s ≠ t; `sub.integer` with s = 0, t = 1 | {a+1} if a = b ≥ 2, else {m, m+1} |
| `add.integer` with s ≠ t; `minus.integer` with s = t; `sub.integer` with s = t = 1 and a ≤ b | 1..max(1, a−1) if a = b; 1..m if a and b differ by 1; else {m−1, m} |
| `sub.integer`, all other cases | {1} |
| `mul.integer`, both below 0 | a+b−1..a+b+1 |
| `mul.integer`, one below 0. Let e be the width of the one below 0 and f that of the other | {1, e} if f = 1; f−1..f+1 if e = 1 < f; else {a+b−1, a+b} |
| `divmod.short-integer` | {b+3, b+4} if b ≥ a+2, else 5..b+4 |
| `divmod.integer` | a+4..a+4 if y = 1. Else max(5, a−b+4)..R, but max(5, a−b+3)..R if x ≥ 0 and y < 0 |
| `and.integer`, `or.integer` with one below 0: let f be the width that isn't R in the table above | {R} if f < R; 1..max(1, R−1) if f = R; 1..R if f > R |
| `and.integer`, both below 0 | {m} |
| `or.integer`, both below 0 | {a} if a = b, else 1..min(a, b) |
| `xor.integer` | {m} if a ≠ b, else 1..max(1, a−1) |
| to the left | max(1, a₀+l+t)..max(1, a₀+u+t) |
| to the right, near | max(1, a−u−t)..max(1, a−l−t) |
| to the right, far | 1..1 |

Every construction lies in its S. Not every number of an interval occurs, and in some rows not its end: for widths 3 and 2, as in 7 by −3, S is 5..7, and 7 never occurs.

**Certified stop.** E4's rule for `shl` holds for every shift to the left with x ≠ 0: if b ≥ bits(W) + 2, the run stops for work without writing w. E4 writes the ends of S there as 2^power + plus − minus; `plus` is a₀+t here, where E4 has a.

**Phases, refusals, interruptions** go by the kind of the row, exactly as in E4-b, whose words *sized*, *paired* and *work only* these are. In short: W and C are what is left of the grant at the event. It is refused for work if w > W, else for construction if c > C, and then pays nothing. The lack is written as a pair:

| Refused | sized row | paired row | work only |
|---|---|---|---|
| for work | [w−W, d], with d the one number that max(0, s−C) takes for s in S, or `null` if it takes several | [w−W, max(0, c−C)] | [w−W, 0] |
| for construction | [0, c−C], after the size pass | [0, c−C] | can't occur |
| certified stop | [`null`, d] | – | – |

**Digits read** are the digits of the places. `add.integer`, `minus.integer`, `sub.integer`, `mul.integer`, `compare`, `divmod.integer` and the digit operations have the ranges of the row of E4 that they stand beside: that of `add` for the first three, of `divmod.funded` for the division, and for `and`, `or`, `xor` E4's row with this page's R in place of t. The three others:

| Row | Size pass | Emission |
|---|---|---|
| `divmod.short-integer` | operand 1, 0 to a−1, `column`; operand 2, 0 to b−1, `column` | none: the digits are kept |
| to the left | operand 2, b−1 to 0, `amount` | operand 1, 0 to a−1, `copy`; none if x = −1, whose header says all |
| to the right | the same; far: no size pass | operand 1, k to a−1, `copy`; none if k ≥ a |

The steps that γ counts are in [STEPS.md](STEPS.md). They are part of the rules.

## 4. The record

Member by member as in E4's MEMBERS, with these changes. A line in which no number below 0 stands, and no `minus`, changes only in the profile's name. **One rule for the rest:** `minus` with all its rows, `add.integer`, `sub.integer`, `shr.zero` and every other `.integer` row are written as E4 writes the rows of its seven operations. So the price is the member `e4_price`, and `route` and `price_row` are the row's own name, also for `minus.wrong-kind`. `route` is `unreached` if the event doesn't commit. The Stage is that of `mul.natural` for one number, that of `divmod.funded` for a division.

| Where | For a number below 0 |
|---|---|
| `kind` of an operand's header, of a number in an analysis or a match | `negative` in place of `natural` |
| `width`, `contribution` | of the place |
| `binary_digits` | the digits of the place, highest first |
| the member `natural` of a Stage and of an item of `natural_stages` | the member is called `negative`, and its value is the decimal with its sign, such as −6 |
| projection and arguments of a failure | the decimal with its sign, `-6`, also inside a text: `⟨-3,2⟩`. Its access is `natural-payload`, as for every number |
| `divisor_classification` | `classification` is `negative`, `method` is `row-mark` |
| PositionCheck of `get`, i below 0 | `accesses` is `[]`, `in_range` is `false` |
| `result_source` of `minus` | the kind is `constructed-difference` |
| `work_certificate`: `row`, and `price_row` in it | the row's name: `shl.natural`, `shl.integer` or `shr.integer` |
| `header_size` | in each far row to the right |
| `e4_price` of `divmod.short-integer` and `divmod.integer` | has `K` = max(1, a−b+1) |
| `compare`: `gamma` | by the row of section 3; `order_witness` with marks that differ is `{"digit_ranges":[],"method":"row-mark","widths":[a,b]}` |
| `event`, and `expression` in `symbolic_deficit` | `minus`; `max(0,bits(left-right)-C)` |
| `widths` of a division, in SizePass and Stage | in `divmod.integer` and `divmod.short-integer` as in `divmod.funded` |

A decimal is a JSON number with `-` directly before its digits.

**Owed before a freeze:** the file of rows with its digest, as E4 has one. It holds the 42 rows of E4 and these 13: `minus.wrong-kind`, `shr.zero`, `divmod.short-integer`, and `.integer` of `add`, `sub`, `minus`, `mul`, `divmod`, `shl`, `shr`, `and`, `or`, `xor`. This page doesn't fix its bytes.

## 5. Old programs

**Theorem (INFERENCE, proof in one line).** If every number of a start is 0 or more and no site is a `minus`, then every number of its run is 0 or more: each old operation gives numbers ≥ 0 from numbers ≥ 0. So each event has its old row, and the run has the same results, prices, stops and lines as under `a4-pair`, but for the profile's name.

SOURCE, what was run: the model of this page replays 631 of 631 runs of edition 4's test set: 5,740 events, with payment, refusal, lack, digits read and possible widths ([replay.txt](model/replay.txt)).
