# E4 · Multiplication, division, shifts and bitwise operations

**PROPOSED · draft for review. No part of it is adopted.** E4 is E3 with seven more operations. A *row* is one priced line. An *event* is one reached operation. *Work* W and *construction* C are the two allowances, and a pair is always (work, construction). A *hold* reserves without paying. *Commit* publishes payment and result together. A *header* is the known width of a number, a *digit* is a binary digit, and bits(0) = 1. The page names below are files of `docs/spec/evaluator/`. "Point n" is a point of [OPEN-POINTS.md](OPEN-POINTS.md).

## E4-a · Domain

PROPOSED · One new profile, **a4-pair**. It has the 25 rows of a3b-pair and the rows in [descriptor-rows.json](descriptor-rows.json). Its descriptor is a new file with its own digest. E1 to E3 keep their digests, starts and records (point 3). Read E3-a with three changes:

- `["prim",op,[left,right]]` also takes the names `mul`, `divmod`, `shl`, `shr`, `and`, `or`, `xor` (point 4). For a shift, left is the number and right the amount.
- `divmod` is no longer among the refused members. Loops, guards, nullary calls and answer adapters still are.
- The number zero always has the name `["canonical","natural-zero"]`, also if the catalogue has no zero (point 2).

SOURCE · E3-a: "Omit … Reject their presence" and the missing-row ground of E3-d stay as they are. A program with one of the seven names under a3a-pair or a3b-pair stays a document error, as today.

INFERENCE · Every example in `cases/starts/` has the form that E3's reader accepts. That was checked with the seven names replaced by `compare` and the profile by a3a-pair (245 of 245 starts).

## E4-b · When an operation is allowed, and what it gives

| Operation | Two numbers x, y | SOURCE |
|---|---|---|
| `mul` | xy | MUL: "Emit the exact natural xy into private staging." |
| `divmod`, y > 0 | the tuple ⟨q, r⟩, x = yq+r, 0 ≤ r < y | DIVMOD: "uniquely determined by n=dq+r and 0≤r<d" |
| `divmod`, y = 0 | the tuple ⟨0, x⟩ | DIVMOD-ZERO: "For a natural dividend n and zero divisor, the result is (0,n)." |
| `shl` | x·2^y | SHIFT: "left shift: L(x,n) = x·2^n" |
| `shr` | ⌊x/2^y⌋ | SHIFT: "right shift: R(x,n) = ⌊x / 2^n⌋" |
| `and`, `or`, `xor` | digit by digit | BITWISE: "There is no fixed width." |

SOURCE · If an operand is a tuple or a case, the result is the admitted none (WRONG-KIND: "select the existing none, and commit its reference, record and the work debit together"; SHIFT and BITWISE, rule K-1). E3-b: "Every case contributes one." No primitive fails (DESIGN §16.6).

SOURCE · A result is built on every occurrence, "even when the result is zero, equals an operand or is already interned" (SHIFT, BITWISE; MUL: "even if its value is already interned").

PROPOSED · The screen of B14 in E3-d also covers both operands of the seven (point 5).

## E4-c · Prices

SOURCE · a and b are the widths of the operands in order, m = max(a,b), p = bits(2(a+b+2)). Work is w = a+b+R+T+γ: R reserves the result, T the scratch, and γ counts steps.

| Row | R | T | γ | Construction c | Page |
|---|---|---|---|---|---|
| `mul.natural` | a+b | 8p | 2(ab+R) | bits(xy) | MUL "Price and phases" |
| `divmod.zero`, y = 0 | 3 | 0 | 1 | 3 | DIVMOD-ZERO "Price row" |
| `divmod.short`, a < b | a+4 | 8p | 2R | a+4 | DIVMOD "Width-definite short arm" |
| `divmod.funded`, a ≥ b, y > 0 | a+4 | b+1+8p | 8a(b+1)+2R | 3+bits(q)+bits(r) | DIVMOD "Funded division arm" (point 6) |
| `shl.natural` | a+U | 4·bits(2(R+2)) | b+1+R | a+y, or 1 if x = 0 | SHIFT "Work invoice" |
| `shr.natural` | max(1, a−L), or 1 if b > bits(a) | 4·bits(2(a+2)) | b+R, or R if b > bits(a) | max(1, a−y) | SHIFT "Work invoice" |
| `and.natural` | min(a,b) | 4p | 2(m+1) | bits(x and y) | BITWISE "Work invoice" |
| `or.natural`, `xor.natural` | m | 4p | 2(m+1) | bits(x or y), bits(x xor y) | BITWISE "Work invoice" |
| the seven `.wrong-kind` rows | 0 | 0 | 1 | 0 | WRONG-KIND; w = h(x)+h(y)+1 |

U = 2^b−1 is the largest amount of width b. L = 2^(b−1) is the smallest one, and L = 0 for b = 1. INFERENCE · DIVMOD writes R = 3+K+L with K = max(1,a−b+1) and L = min(a,b). That is a+4 in both arms.

SOURCE · On a zero divisor: "no digit read, exact size pass or emission of a natural is required: the identity route classifies the zero divisor at quote." This is the only fact beyond the two widths that a quote may use.

## E4-d · The order of steps

SOURCE · "Check work first, then measure the exact size of the result, then commit everything together" (D1952). Three ways:

1. **Sized rows** (`mul`, `divmod.funded`, both shifts, the three bitwise ones): Quote, WorkCheck, WorkHold (w,0), SizePass, ConstructionCheck, FullHold (w,c), Stage, Commit. The size pass runs "including at C=0" (MUL, SHIFT, BITWISE). For `shr` with b > bits(a) there is no size pass: "in that case R=c=1" (SHIFT).
2. **Paired rows** (`divmod.zero`, `divmod.short`): Quote, PairCheck, FullHold, Stage, Commit. "A passing PairCheck reserves the full pair" (B8-RECORDS).
3. **Wrong kinds**: Quote, WorkCheck, FullHold (w,0), Stage, Commit, as for `add` in E3.

What is paid before the work begins: the whole w is held before any digit is read. It includes the reserve R for a result of the largest possible size. Then c is held before the first digit of the result is written. MUL: "Commit nothing and leave the settled balances and prefix as before", if C is short.

SOURCE · Endings of the event:

| Ending | When | Paid |
|---|---|---|
| work stop | W < w, also if C is short too | nothing |
| construction stop | W ≥ w, C < c | nothing; the work hold is released |
| none | an operand of another kind, W ≥ w | (w,0) |
| result | W ≥ w, C ≥ c | (w,c) |
| interruption | as scheduled: before the quote, after the full hold, or after Commit | nothing, nothing, (w,c) |
| end by a limit of the build | a price, a record or the memory does not fit | not an ending of the reference; see E4-f |

SOURCE · **A certified work stop, `shl` only.** "The left-shift quote does this exactly when b ≥ β(W)+2: stop for work with the certificate w > 2^(b−1) > W … The quote forms neither 2^b nor w" (SHIFT, phase 1). Here β(W) = bits(W).

SOURCE · **What a work stop on a sized row knows.** The set S of constructions that the two headers allow:

| Row | S |
|---|---|
| `mul` | {1, m} if min(a,b) = 1, else {a+b−1, a+b} |
| `divmod.funded` | {a+4} if b = 1, else 5..R. DIVMOD: "a sound enclosure of c, and the interior is not a claim of attainability" |
| `shl` | a+L..a+U; for a = 1 also the point 1 |
| `shr` | max(1,a−U)..max(1,a−L), or {1} if b > bits(a) |
| `and` | {a} if a = b, else 1..min(a,b) |
| `or` | {m} |
| `xor` | {m} if a ≠ b, else 1..max(1,a−1) |

The image D of S under s ↦ max(0,s−C), its minimum and its status are recorded as in E3: sufficient, short or undetermined.

## E4-e · The lines of the record

PROPOSED · An event line keeps every member that E3 has for `add`. The `event` member has the name of the operation. New spellings:

**Quote.** One member `e4_price` for all seven, before `operand_headers`. Its members are those of the reference's `b8_price`: `R`, `T`, `a`, `alpha`, `b`, `gamma`, `p`, `route`. The division rows also have `K`, `L` and `divisor_classification`, spelled as the reference spells them today. A wrong kind has `R`, `T`, `alpha`, `contributions`, `gamma`, `route`. For 7 divided by 3:

```json
{"e4_price":{"K":2,"L":2,"R":7,"T":35,"a":3,"alpha":5,"b":2,"divisor_classification":{"classification":"positive","method":"validated-width","reference":"v3"},"gamma":86,"p":4,"route":"divmod.funded"},"operand_headers":["…as in E3…"],"phase":"Quote","requested":[133,null]}
```

**SizePass.** Ranges in place of the list of single digits (point 1). `first` and `last` are in the order of reading. For 7 divided by 3:

```json
{"construction":6,"digit_ranges":[{"first":2,"last":0,"position":1,"reference":"v7","sweep":"dividend"},{"first":1,"last":0,"position":2,"reference":"v3","sweep":"divisor"}],"phase":"SizePass","widths":{"quotient":2,"remainder":1}}
```

| Row | Ranges of the size pass, in this order |
|---|---|
| `mul` | position 1, 0..a−1, `column`; position 2, 0..b−1, `column` |
| `divmod.funded` | position 1, a−1..0, `dividend`; position 2, b−1..0, `divisor` |
| `shl` | position 2, b−1..0, `amount`; if a = 1 also position 1, 0..0, `zero-test` |
| `shr` | position 2, b−1..0, `amount`; none if b > bits(a) |
| `and`, `or`, `xor` | for each operand that reaches the first column, from that column down to column c−1, `column`. The first column is min(a,b)−1 for `and`, else m−1 |

SOURCE for the last line · BITWISE: "The pass stops at the first column i whose value is 1, with c=i+1", and "a slot whose width is at most i supplies zero from its header and performs no payload read".

**WorkCheck, refused.** `width_evidence` as in E3. `possible_widths` can also be `{"kind":"point-interval","lower":…,"point":1,"upper":…}`. `price_row` is the row's name. The symbolic expressions are `max(0,bits(left*right)-C)`, `max(0,3+bits(quotient)+bits(remainder)-C)`, `max(0,bits(left<<right)-C)`, `max(0,bits(left>>right)-C)`, and `max(0,bits(left&right)-C)` with `&`, `|` or `^`.

**WorkCheck, certified** (point 7). `requested` and `deficits` are `[null,null]`, and there is one more member. For 1 shifted by 2^64 with 1000000 left:

```json
{"affordable":false,"phase":"WorkCheck","size_pass":"unreached","width_evidence":{"…":"…"},"work_certificate":{"available":1000000,"exceeds_power_of_two":64,"row":"shl.natural","width":65}}
```

**Stage and Commit.** A natural result has the members of a sum in E3 (`accesses`, `binary_digits`, `interned`, `natural`, `reference`, `width`). `accesses` lists only operands that emission reads: none for the zero of a shift. A division has the members that the reference writes for batch 8 (`construction`, `header`, `interned`, `natural_stages`, `reference`, `slots`, `widths`, and for a zero divisor `slot_origins`), without its list `emission_digit_reads`. The quotient is named first, then the remainder, then the tuple (point 8).

**primitive.** `route` is the row's name. `result_source.kind` is `constructed-product`, `constructed-shift`, `constructed-bits`, `formed-tuple` or `admitted-none`.

## E4-f · What the build cannot hold

SOURCE · SHIFT: "A machine-word overflow in a build, on a price the profile can establish, is a build fault: never an allowance cut and never 'unavailable'."

PROPOSED · These end the run as limits of the build. The run is then incomplete, and no comparison counts it: a price above about 2^60, a width above 2^58, a record above 4,000,000 bytes, no memory. The start B9-01 of CASES-SHIFT-BITWISE.md (0 shifted by 2^64 at a grant of 2^70) is such a run: its w is 73786976294838206864 > 2^64 (point 9).

## E4-g · How to judge the files

`cases/checks.json` has the expected outcome, payment, linked sample, result, request, parts of the price, S, D, deficits and digit ranges of 245 starts. Amounts are [W,C], as in E3-f. In a name, F funds exactly, W, C and WC take one unit from the named allowance, Z gives no construction, and K is a certified stop. `stop-…` is an interruption. `reads` holds the ranges of the size pass and of the emission. Its `times` says how often the page's own schedule reads the range. That number is not part of the proposed record.
