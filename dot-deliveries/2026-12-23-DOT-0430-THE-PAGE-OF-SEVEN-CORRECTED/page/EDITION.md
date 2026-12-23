# E4 · Multiplication, division, shifts and bitwise operations

**PROPOSED · E4 corrected supplement for card 0430, against E3 at 93fdc265.** Owner decisions marked DECIDED; other rows retain draft standing. In particular Boolean γ=R+1 is the reviewer proposal, not adopted. E4 is E3 with seven more operations. A *row* is one priced line of the edition. An *event* is one reached operation. *Work* and *construction* are the two allowances, and a pair is always [work, construction]. W and C are what is left of them when an event is reached, not the grant. A *hold* reserves without paying. *Commit* publishes payment and result together. The *width* of a number is the count of its binary digits, and bits(x) is the width of x, with bits(0) = 1. The *header* of a value is what is stored about it when formed or admitted: kind, natural width and at width one an internal *zero mark*, tuple arity, or case choice, count and alternative. The natural zero mark is internal, not itself a record member. A division of width-one divisor records the classification in divisor_classification; this does not disclose the zero mark of every admitted value. The recorded construction header for a natural contains only kind; an operand-header read supplies its width. A *digit* is a binary digit; digit i stands for 2^i. A *pass* goes over digits of the operands. The *size pass* finds the width of the result and the *emission* writes the result. A *schedule* is the list of steps that a price counts. A *run* carries out one start for one observer. An *image* is a compiled program. Page names without a folder are files of `docs/spec/evaluator/`.

The text has two pages. This one says what happens and what it costs. [MEMBERS.md](MEMBERS.md) lists every member of every line of the record. The examples and complete record predictions accompany the supplement. Where this text and E3, or this text and a page of `docs/spec/evaluator/`, differ, this text holds for a4-pair. [CHANGES.md](../CHANGES.md) maps the replaced sentences of the current E3 page and the known changed evaluator clauses; unbound underlying page wording is explicitly missing.

## E4-a · Domain and document

DECIDED (SOURCE: the task's statement of the owner's decisions) · (1) A record shows the digits that were read as ranges. (2) The k-th value formed in a run is value k, whether an equal one was formed before or not. The logical store retains neither content nor header of a dead value. Its name may stand in records and provenance; no physical storage release is claimed. A computed zero is value k like any other number. Only the zero in the result (0, n) of n divided by 0 is a standing constant with a fixed name. (3) Division costs the exact count of [DIVISION-PRICE.md](DIVISION-PRICE.md). (4) All seven operations come in one edition, and the bitwise ones are built first.

PROPOSED · One new profile, **a4-pair**. It has the 25 rows of a3b-pair and the sixteen rows of table E4-b, 41 in all. The operations and their rows are exactly table E4-b and the 25 inherited rows. Its descriptor is a new file with its own digest. E1 to E3 keep their digests, starts and records.

PROPOSED · **Read a4-pair as a3b-pair** in E3-a through E3-e and E3-h (including the current member clarifications); E4-f/g cover the new test and gate obligations, while all existing E3 populations are untouched (`compiler/m2/editions/E3/EDITION.md`), with exactly these changes:

1. `["prim",op,[left,right]]` also takes the names `mul`, `divmod`, `shl`, `shr`, `and`, `or`, `xor`. For a shift, left is the number and right is the amount. For `divmod`, left is the dividend and right is the divisor.
2. `divmod` is now an operation of `prim`. No document member is added; a top-level member named `divmod` is rejected. All other E3-a exclusions remain.
3. The new rows and their timing: E4-b.
4. E3 already uses fresh formation names; E4-c extends that rule to the new operations, with division formation order proposed separately. Existing formation names are unchanged.
5. The screen before entry covers the seven: E4-d.
6. Digits are shown as ranges, also for `add`, `sub` and `compare`: E4-b.
7. As in E3, no `interned` or `alias_of_staged_child` member. For a4-pair only, use `digit_ranges` in place of `digit_reads` (including Compare order_witness); drop `accesses` in the Stage of `add` and `sub`. No other old member is deleted.

So `meaning_manifest` is always there and all 25 old rows keep their price. A program with one of the seven names under a3a-pair or a3b-pair stays a document error.

## E4-b · Charges and timing

**What an operation gives.** Let x be the left and y the right operand.

| Operation | Two numbers x, y | SOURCE |
|---|---|---|
| `mul` | xy | MUL |
| `divmod`, y > 0 | the tuple ⟨q, r⟩ with x = yq + r and 0 ≤ r < y | DIVMOD |
| `divmod`, y = 0 | the tuple ⟨0, x⟩ | DIVMOD-ZERO |
| `shl` | x·2^y | SHIFT |
| `shr` | ⌊x/2^y⌋ | SHIFT |
| `and`, `or`, `xor` | digit by digit, without a fixed width | BITWISE |

If an operand is a tuple or a case, the result is the admitted none (WRONG-KIND, SHIFT, BITWISE). No one of these operations on obtained operands itself fails. Each committed natural row forms its E4-c values anew even when zero or equal to an operand; a wrong kind forms nothing. Operand failure or stop propagates.

**Table E4-b, prices.** a and b are the widths of x and y in this order, m = max(a,b). For two natural operands, work is **w = a + b + R + T + γ**; for wrong kinds the separate rule below governs. R reserves the result, T the working space, γ counts the steps. c is the construction.

| Row | When | R | p | T | γ | c |
|---|---|---|---|---|---|---|
| `mul.natural` | two numbers | a+b | bits(2(a+b+2)) | 8p | 2(ab+R) | bits(xy) |
| `divmod.zero` | y = 0 | 3 | bits(2(a+b+2)), shown but not used | 0 | 1 | 3 |
| `divmod.short` | y > 0, a < b | a+4 | bits(2(a+b+2)) | 8p | 2R | a+4 |
| `divmod.funded` | y > 0, a ≥ b | a+4 | bits(2(a+b+2)) | b+1+8p | 2B + 2K(3B+1) + 2b + 3, with B = b+1, K = a−b+1 | 3+bits(q)+bits(r) |
| `shl.natural` | two numbers | a+U, with U = 2^b−1; see L in the next row | bits(2(R+2)) | 4p | b+1+R | a+y, or 1 if x = 0 |
| `shr.natural`, near | b ≤ bits(a) | max(1, a−L), with L = 2^(b−1), but L = 0 if b = 1. So L and U are the least and the greatest amount of width b | bits(2(a+2)) | 4p | b+R | max(1, a−y) |
| `shr.natural`, far | b > bits(a) | 1 | bits(2(a+2)) | 4p | 1 | 1 |
| `and.natural` | two numbers | min(a,b) | bits(2(a+b+2)) | 4p | R+1 (**PROPOSED**) | bits of the result |
| `or.natural`, `xor.natural` | two numbers | m | bits(2(a+b+2)) | 4p | R+1 (**PROPOSED**) | bits of the result |
| `mul.wrong-kind` and six more, one for each operation | an operand is no number | 0 | – | 0 | 1 | 0 |

**Reason for each summand.** α=a+b charges two validated operand widths even if their digits are not read, as in E3 Compare. R bounds total new logical cells: product width ≤a+b; divmod includes pair and both widths; for shifts R follows from both operand widths; Boolean uses min/max width as appropriate. T reserves cursor/state fields of p digits (four generally, eight for multiply and positive division, none for division by zero, with a B-digit buffer for funded division). γ reserves the schedule actions: product a·b plus a+b output-column work per pass, funded division as derived in DIVISION-PRICE, zero division one transfer action, short division 2R per draft, shifts b amount steps plus R emission and one possible zero test in shl, far shr one zero emission. Boolean PROPOSED: in the prescribed grouped column schedule, downward size pass and forward emission cover R+1 steps, not 2(m+1), including a zero result. This is an exact count for that schedule, not a lower bound for every algorithm. Work w depends only on the headers and, in the left-shift certificate, the available W. Construction c is the exact result charge and can depend on the digits; in a sized row it is established after WorkHold (far shr by headers alone).

For a wrong kind, w = h(x) + h(y) + 1, where h is the width of a number and 1 for a tuple or a case. `bits(a)` is the width of the number a, which is itself a width. The rows `divmod.short` and `divmod.funded` show two more numbers under the names `K` and `L`: max(1, a−b+1) and min(a,b). `divmod.zero` does not show them. This `L` is not the L of the shifts.

SOURCE · Of the draft prices, all except the three Boolean γ terms retain their draft rule here. Boolean γ=R+1 is the reviewer proposal and not adopted. The division funded count is owner-decided; its proof is in [DIVISION-PRICE.md](DIVISION-PRICE.md).

**What a quote may use.** The headers of the two operands, for `shl` also W, and nothing else. No digit is read before the work is held. The divisor is classified so: b ≥ 2 means positive. At b = 1 the zero mark decides. The name of the divisor plays no part, so 7 divided by a computed zero takes the row `divmod.zero`.

**Operands.** They are evaluated in written order, each occurrence anew. One child may be written in both places of an operation. It is then reached and paid twice, and each reach is a visit of its own. Each reach is evaluated anew. A read of the same bound value gives the same name twice; a child ending in a formation gives fresh names on each Commit.

**The phases of an event, in order.** *Before the quote* is the instant when all operands are obtained and nothing has been quoted.

| Kind of row | Phases if it commits | Refusals |
|---|---|---|
| **sized**: `add.natural`, `sub.natural`, `mul.natural`, `divmod.funded`, `shl.natural`, `shr.natural`, `and.natural`, `or.natural`, `xor.natural` | Quote, WorkCheck, WorkHold, SizePass, FullHold, Stage, Commit | after WorkCheck; or WorkHold, SizePass, ConstructionCheck, Release |
| **paired**: `divmod.zero`, `divmod.short`, both natural rows of `compare`, `tuple.form`, `case.form`, `length.tuple` | Quote, PairCheck, FullHold, Stage, Commit | after PairCheck |
| **work only**: all others | Quote, WorkCheck, FullHold, Stage, Commit. `get.inside` and `get.outside` have PositionCheck between FullHold and Stage | after WorkCheck |

- `ConstructionCheck` is written only when it refuses.
- The far row of `shr.natural` is sized but has no SizePass, since its headers already give c = 1. Its Quote has the member `header_size`. Everything else is as for a sized row: Quote [w,null], WorkCheck (width_evidence on refusal), WorkHold, then full hold or ConstructionCheck refusal and release. Stage digit_ranges is []; never a paired check.
- The size pass runs also if C = 0.
- The checks: work w ≤ W, construction c ≤ C. PairCheck makes both. If both fail, the stop is for work.
- `deficits` is [max(0,w−W), max(0,c−C)] for a paired row. A refused WorkCheck of a work-only row gives [w−W, 0]. A refused ConstructionCheck gives [0, c−C]. A refused WorkCheck of a sized row gives [w−W, d], where d is the number of D if D has only one, else `null`. On a certified stop it is [`null`, d] with the same d.
- A refused event or interruption before Commit pays nothing. Everything held is released. A stop at Commit preserves that Commit and its debit.

**S and D.** A refused WorkCheck of a sized row knows two sets. S covers constructions permitted by the two widths; it is an exact set except the explicitly enclosing interval for divmod.funded. The interval is not a claim of attainability of every member. The zero mark is not used for it: at a = 1, S covers both 0 and 1. D is its image under s ↦ max(0, s−C). S as written, with the kind of set used in the record:

| Row | S |
|---|---|
| `add.natural` | set {a+1} if a = b ≥ 2, else set {m, m+1} |
| `sub.natural` | interval 1..1 if a < b; interval 1..max(1,a−1) if a = b; interval 1..a if a = b+1; else set {a−1, a} |
| `mul.natural` | set {1, m} if min(a,b) = 1, else set {a+b−1, a+b} |
| `divmod.funded` | interval a+4..a+4 if b = 1, else interval 5..R. This encloses c; not every number in it need occur |
| `shl.natural`, a ≥ 2 | interval a+L..a+U, with L and U as in table E4-b |
| `shl.natural`, a = 1, b = 1 | interval 1..2 |
| `shl.natural`, a = 1, b ≥ 2 | point 1 and interval 1+L..1+U |
| `shr.natural`, near | interval max(1,a−U)..max(1,a−L) |
| `shr.natural`, far | interval 1..1 |
| `and.natural` | set {a} if a = b, else interval 1..min(a,b) |
| `or.natural` | set {m} |
| `xor.natural` | set {m} if a ≠ b, else interval 1..max(1,a−1) |

A set with equal members has them once. D has the kind of S. There is one exception: if the point and the lower end of a *point and interval* both become 0, they are one piece, and D is the interval from 0 to the image of the upper end. Two pieces that are only neighbours, such as 0 and 1..2, stay two. `requested` in the event's line then has the number of S as its second number if S has only one, while `requested` in Quote keeps `null`. `exact_width` and `exact_deficit` are the sole number of S and of D, also if they are written as an interval with equal ends. The *minimum* is the least number of D. D is *sufficient* if its greatest number is 0, *short* if its least number is above 0, else *undetermined*.

**The certified stop of `shl`.** If b ≥ bits(W) + 2, the quote forms neither 2^b nor w. It stops for work with the proof w > 2^(b−1) > W (SHIFT, phase 1). Then:

- `requested` is `[null,null]`, in Quote and in the event, and `e4_price` has only `a`, `alpha`, `b` and `route`.
- The WorkCheck has `work_certificate` besides `width_evidence`.
- In S, the ends a+L and a+U are not written out. They are `{"minus":0,"plus":a,"power":b-1}` and `{"minus":1,"plus":a,"power":b}`, with the numbers in place of the letters. The point 1 is a plain number.
- In D, the image of such an end is 0 if 2^power + plus ≤ minus + C. Otherwise it is the same expression with C added to `minus`. This holds also if C = 0 and also if the number would be small.
- `minimum` is the least number of D as D writes it. If D has a point, it is the point, a plain number. Else it is the lower end, 0 or the expression. *Sufficient*, *short* and *undetermined* are decided by the numbers that the expressions mean.

Without a certificate, all ends are plain numbers.

SOURCE · The same operands can be certified at one W and priced at the next: 1 shifted left by 4 is certified at remaining W = 1 and priced at remaining W = 2. With entry and two reads the respective initial work grants are 4 and 5.

**Table E4-b, digits read.** A range names an operand, a first digit, a last digit and a sweep. It says that this sweep reads every digit from the first to the last, both included, and in which direction it goes. It does not say how often. A digit above an operand's width is never read. The ranges stand in the record in the order given here (sweep order then operand position); this is record order, not a temporal order of individual reads. Each table range is listed once, not one entry per interleaved digit. a and b are the widths of the operands, and in the rows of `mul`, `and`, `or`, `xor` c is the construction, which is there the width of the result.

| Row | Size pass | Emission, shown in Stage |
|---|---|---|
| `add.natural`, `sub.natural` | operand 1, 0 to a−1, `column`; operand 2, 0 to b−1, `column` | the same |
| `mul.natural` | operand 1, 0 to a−1, `column`; operand 2, 0 to b−1, `column` | operand 1, 0 to min(a,c)−1, `column`; operand 2, 0 to min(b,c)−1, `column`. That is the whole width unless a factor is 0 |
| `divmod.funded` | operand 1, a−1 to 0, `dividend`; operand 2, b−1 to 0, `compare`; and if q > 0, operand 2, 0 to b−1, `subtract` | the same |
| `divmod.short` | no size pass | operand 1, a−1 to 0, `remainder-emission` |
| `divmod.zero` | no size pass | no member `digit_ranges` |
| `shl.natural` | operand 2, b−1 to 0, `amount`; and if a = 1, operand 1, 0 to 0, `zero-test` | operand 1, 0 to a−1, `copy`; none if x = 0 |
| `shr.natural` | operand 2, b−1 to 0, `amount`. The far row has no size pass | operand 1, y to a−1, `copy`; none if y ≥ a |
| `and.natural`, `or.natural`, `xor.natural` | for k = 1, 2 with operand width v: from min(t,v)−1 down to c−1, `column`, where t is min(a,b) for `and` and m for the others; none if min(t,v) < c | for k = 1, 2 with operand width v: 0 to min(c,v)−1, `column` |
| `compare`, a = b | no size pass | operand 1, then operand 2, each from a−1 down to the highest place at which x and y differ, or to 0 if they are equal, `compare` |
| `compare`, a ≠ b | no size pass | none |
| every wrong kind | no size pass | no member `digit_ranges` |

If no range applies, the member is there with `[]`, unless the table says that there is no such member. The ranges are those of the schedule that the price counts. The price can reserve steps not made, as in a product with a factor zero. Reading a width or zero mark from a stored header is a header read and not a digit read. An image may read whole words. Each word that it reads holds a digit of a range of the same pass, and the width and the number that it gives do not depend on digits of that word outside the ranges. It may do without some digits of a range, for example when a difference is 0.

## E4-c · Names, continuations and calls

PROPOSED · **Names.** A value of the document keeps its pool label as its name, at every place, inside other values too. The number zero of the pool, under whatever label, has the name `["canonical","natural-zero"]` instead. If the empty tuple or none is not among the values that the start uses (offered, written as a literal, in `builtin_pool`, or inside one of these), it is installed under the name `["builtin","empty-tuple"]` or `["builtin","none"]`. Installed none is option/2 alternative 0; its payload is the empty tuple under its name in this start, and a comparison takes its payload from there too. A tuple formed later does not change this.

A name is written into the record as it is, also where a value is a slot of another.

DECIDED · The k-th value formed in the run has the name `["formed",k]`, with k from 1.

SOURCE for inherited E3 formations, PROPOSED for new E4 rows · These events form a value: a natural row of `add`, `sub`, `mul`, `shl`, `shr`, `and`, `or`, `xor` one number; `length.tuple` one number; `compare` of two numbers one case; `tuple.form` and `case.form` one tuple or case, also the empty tuple; `divmod.zero` one tuple.

PROPOSED, OWNER UNDECIDED: `divmod.short` and `divmod.funded` form quotient, remainder and tuple. Assign next names first to quotient, then remainder, then tuple, all in the same atomic Commit; this is the candidate used for this page and its tests. The owner decided fresh sequential names, not this internal order. On a different order, all affected references and subsequent predictions must be regenerated. No observable intermediate stop is proposed. This is a role order for wire names, not a physical allocation order.

SOURCE inherited E3-c · An event that does not commit takes no number. A wrong kind, a read, a call, `get` and an analysis form nothing: their result keeps the name it has.

So there is no look-up of equal contents, and no line says whether a value existed before. A formed zero is `["formed",k]`, also if the pool has a zero. In ⟨0, x⟩ of a division by zero, the first slot is `["canonical","natural-zero"]`, also if the pool has no zero. No number is used up for it. The member `canonical_zero` of `start_context` depends on the pool alone.

SOURCE · All else in E3-c stands: origins and payments of operands, calls, jumps, analyses, rules and the order of release. A wrong kind returns the admitted none as a paid value, not as a bare none.

## E4-d · Pre-entry decision

SOURCE · E3-d stands, with its grounds, its reports and its order.

PROPOSED · The screen of B14 covers both operands of the seven, as it does for `add`. If at a live site (E3-d/B14) the operand, or the body at the end of a chain of lets, is an analysis, the start gets exit 2 and no line. A division needs no pool zero and no new ground.

## E4-e · Observation and interruption

PROPOSED · The lines and their members are in [MEMBERS.md](MEMBERS.md). The sections E3-e on lines, bytes, the public projection and the comparer stand where this text says nothing else.

**Interruptions.** `context.schedule` is the text `no-external-interruption`, or `{"selection":[definition,occurrence,visit],"after":a,"cause":c}` with a one of `before-quote`, `hold`, `commit`. It stops the run at the chosen visit of a priced site:

| `after` | When | Lines |
|---|---|---|
| `before-quote` | the operands are obtained | the event reaches no charge phase; its phase is HostStop: `fragments` is `[]`, and `requested`, `deficits` and `attempted_debit` are `null`. No name is taken |
| `hold` | after FullHold | the phases up to FullHold, then HostStop, then Release of the full pair. No Stage, no Commit, no name is taken |
| `commit` | after Commit | the whole paid event, with `stop` beside `commit` in `terminal`. The names are taken and the pair is paid |

If the event is refused before the selected `hold` or `commit`, refusal ends the run and the schedule has no effect. An unreached valid visit likewise has no effect. Target not a priced site or visit zero is a document error. At refusal and under-hold stop primitive.route and result_source are unreached, except the inherited natural Add/Sub route at under-hold; before quote primitive is absent. After any stop come the `analysis-subject-cut` lines of the open analyses and the projection. Only the `rule-selection` line of a call refused for work comes before them. In the projection, `stop` of interruption has only the cause; that of refusal has only the axis. The observer `linked-exact` has `selected_debit` and `available` there as always.

**Limits of a build.** SOURCE · SHIFT: "A machine-word overflow in a build, on a price the profile can establish, is a build fault: never an allowance cut and never 'unavailable'." PROPOSED · How long a number, how high a price and how long a record may be is the choice of the build. A build names its limits. When a run meets one, the run is incomplete, and no comparison counts it, neither as agreement nor as a difference. Such a run is incomplete: no further canonical line or projection; report the limit, site and visit outside the record.

## E4-f · How to judge the files

PROPOSED · Freeze the companion forty documents and their exact records with the standing of every price explicit. Compare one fresh run per observer, preserving actual output bytes, exit and independently bound descriptor/page. No compiled qualification follows.

## E4-g · Boundary

SOURCE · All earlier populations are preserved. PROPOSED · E4 can be frozen only with a reviewed text, its descriptor, reference support for all seven operations, and records of the reference that agree with the frozen companion records. The bitwise operations may be built and compared before the others exist; until a row is built, the emitter refuses a program that asks for it. No freeze, no compiled run and no qualification is claimed here.

### Current E3-h inheritance (clarification, not new law)
The private event envelope and complete source at stops, ordered source operands including child site strings where applicable, open ancestor pending frames, holds reached/released and phase sequence, Quote and WorkCheck evidence, SizePass/ranges, Stage/Compare order_witness, and route/result_source table retain the current E3-h member discipline. See CHANGES.md at 195–297 for explicit additions only. Entry event activation is null while its paid_event names activation 1. Before-quote has no primitive; refusal/hold has unreached route except inherited natural Add/Sub. Construction refusal releases [w,0], not the unfunded [w,c]; hold-stop releases full pair. Commit-stop preserves publication and selected sample but ordinary projection gives stop cause, not successful result. Conditional records require correct admission and descriptor; K0/H0 are fixture placeholders, not a real descriptor seal.
