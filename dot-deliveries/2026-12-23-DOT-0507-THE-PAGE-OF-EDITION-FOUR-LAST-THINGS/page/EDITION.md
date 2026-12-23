# E4 · Multiplication, division, shifts and bitwise operations

**PROPOSED · Edition 4, in the form for its freeze.** Nothing here is adopted yet. With the freeze every sentence of this page is decided, and this paragraph and the next go (OWNER.patch). E4 is E3 with one more profile, **a4-pair**, which has seven more operations: `mul`, `divmod`, `shl`, `shr`, `and`, `or`, `xor`.

**PROPOSED · Three answers of the owner are still missing.** The page is written as if each were yes. (Q1) `and`, `or` and `xor` pay R+1 steps: table E4-b. (Q2) A division gives its numbers in the order quotient, remainder, tuple: E4-c. (Q3) A division without room for its buffer ends as an incomplete run: E4-e.

**Words.** *Site*, *visit* and *activation* are explained at the head of E3. These come besides:

- The *pool* is the map of the values that a start writes, each under its *label*. A *handle* is a name that `admissions` maps to a label. The *offered* one gives the argument of the entry. A *binder* is a name that a local reads. The *grant* is what a run gets of the two allowances. An *observer* is one of the texts `ordinary` and `linked-exact`. The *projection* is the last line of a record.
- An *event* is one reached priced site: the entry, a read, a call, or an operation. Here `tuple`, `case`, `length` and `get` are operations too. A *row* is a name with a price or a rule, such as `mul.natural`; tables E3-b and E4-b have them all. The rows that E3-b calls structural or pre-entry have no event.
- *Work* and *construction* are the two allowances. A pair is always [work, construction]. W and C are what is left of them when an event is reached, not the grant. w and c are what the event asks for.
- *Quote*, *check*, *hold*, *Stage* and *Commit* are phases of an event (E4-b). A hold reserves without paying. A Commit publishes payment and result together.
- The *width* of a number is the count of its binary digits: bits(x), with bits(0) = 1. Digit i stands for 2^i, so digit 0 is the lowest. h(v) is the width of a number and 1 for a tuple or a case.
- The *header* of a value is what is stored about it beside its contents: for a number its kind, its width and, at width 1, a *zero mark* that tells 0 from 1. For a tuple it is the arity, for a case its choice, count and alternative.
- The *name* of a value is how the record calls it (E4-c). The *standing zero* is the name `["canonical","natural-zero"]`. The *admitted none* is the value option.0(⟨⟩) that every start has (E4-c). A *bare none* is that value as an analysis returns it, without a payment of its own. A *wrong kind* is an event with an operand that its operation doesn't take.
- A *pass* goes over digits. The *size pass* finds the width of the result, the *emission* writes the result. A *step schedule* is the list of steps that a price counts. Only that of a funded division is written out (DIVISION); for the other rows γ and the ranges of E4-b are the whole rule. The *schedule of a start* is something else: the member `context.schedule`, which can stop a run.
- A *document error* and a *ground* both keep a start from its entry. The first gives exit 2 and no line. Table E3-d lists the grounds: exactly one gives a report and exit 0, several give exit 2. The *screen* of E4-d comes last: exit 2 and no line.
- A *run* carries out one start for one observer. An *evaluator* or an *image*, which is a compiled program, does it. Both are called a *build* here.

## E4-a · The files, the document and E3's page

**The files.** This page says what happens and what it costs. These files belong to it. Each counts with exactly the bytes named here, whatever stands under its path later.

| Name here | File | SHA-256 | What it gives |
|---|---|---|---|
| E3 | [`compiler/m2/editions/E3/EDITION.md`](../E3/EDITION.md) | `08ea4aaf486853b8a4e36a6cd7ae3368d024aecf5dc5c1cbd48d43ba14ce98fc` | every rule that this page doesn't change. Frozen |
| MEMBERS | [`compiler/m2/editions/E4/MEMBERS.md`](MEMBERS.md) | `edddb1c5423a84eace96c8c65759d303eca656361767e549704be83f8b16047c` | every member of every line of a record, with its value |
| DIVISION | [`compiler/m2/editions/E4/DIVISION-PRICE.md`](DIVISION-PRICE.md) | `72ba392fae227912e031bce4096226ce65ea1c014369b8ec67e3a81f141461af` | the steps of a division, and the proof that its price covers them |
| INPUT | [`reference/ocaml/PROGRAM-INPUT.md`](../../../../reference/ocaml/PROGRAM-INPUT.md) | `628b74ef5163017e1dfdd6280a6304c9cb4bbc42dadf46cc1159d7c34cf4e4d3` | only which byte a refusal of a wrong text names. The file goes on changing, so the link can lead to later bytes; these were frozen with E3, and `git show c1f40aeb40467b6e77f950908966bce31647fa67` prints them |
| descriptor | [`compiler/m2/editions/E4/descriptor.json`](descriptor.json) | `7108c8e0490a9eef4dd70c14b568f3be012a1584d4a8d77c34ce02b455d409d4` | the 41 rows as data |

If two of them differ, this page holds before the others, and E4's files before E3's. Report the difference all the same. No rule of a4-pair stands in a file that isn't in this table or cited by E3 for a rule of its own.

**The profile.** a4-pair has the 25 rows of a3b-pair and the sixteen of table E4-b, 41 in all, and never lacks a row. A start asks for it by `"profile":"a4-pair"`. A program with one of the seven operations under another profile stays a document error. a3a-pair and a3b-pair stay with E3: their starts and records don't change.

**How E3 is read.** Take a4-pair as a third name beside a3b-pair. E3's head and E3-a to E3-e hold with exactly the changes of the next table, and so does the paragraph on frames in E3-g. E3-f and the rest of E3-g speak of E3's own files. MEMBERS stands in place of E3-h. "This edition", "these two names", "both names", "both profiles" and "Neither E3 name" include a4-pair, and what E3 says for a3b-pair alone holds for a4-pair too.

| Where | Words of E3 | For a4-pair |
|---|---|---|
| E3-a | "Use descriptor.json exactly as supplied, SHA-256" | the descriptor of the table above. It names E3's as its base, whose `contract` and other members hold where this page says nothing else |
| E3-a | "**a3b-pair** adds analysis and rule-selection, bringing in choice.analysis, match.heads and match.unmatched for 25." | a4-pair covers these too, and the seven operations: 41 rows |
| E3-a | "Reject admission_mode, rule_mode, guard_mode, reading, loop, divmod, guards, nullary calls and answer adapters." | `divmod` is an operation of `prim`. All the rest stays rejected, a member named `divmod` included |
| E3-a | "Apply PI 15’s reader rules and preserve written member order." | "What the reader takes", below, stands in place of PI 15, PI 19–31, PI 53 and PI’s name restrictions, here and wherever E3-a names them. The written order of members is preserved as before |
| E3-a | "["prim",op,[left,right]] for add, sub and compare" | also for the seven. Left is the number to be shifted or the dividend, right is the amount or the divisor |
| E3-b | "Binary Add, Sub and Compare wait until both values and the before-quote boundary have passed" | the seven do so too |
| E3-b | "SOURCE · Natural arithmetic alone measures after work funding" | all nine sized rows of E4-b do, but `shr.natural` far has c from its headers. Their sets S are in E4-b |
| E3-b | "For formation, arithmetic, Compare, get and length prepare the complete stop line" | the seven do so too |
| E3-c | "A formation is a committed event of add.natural, sub.natural, length.tuple, tuple.form, case.form, compare.same-width or compare.different-width." | also of the nine rows of E4-b that aren't of a wrong kind |
| E3-c | "It makes one value and takes the next number of one counter, which starts at 1." | `divmod.short` and `divmod.funded` make three values and take three numbers (E4-c) |
| E3-c | "in the order of their Commits, n being the number of committed formations" | n is the number of values formed |
| E3-d | "At each live Add, Sub, Compare and get inspect both operands" | at each live event of the seven too (E4-d) |
| E3-e | "The Quote fragment of add and sub on two naturals writes [w,null]." | so does that of every sized row, but for a certified stop (E4-b). The four sentences after it hold for every sized row too |
| E3-e | "Members of the lines between the events." | MEMBERS stands in place of this paragraph with its table |
| E3-h, E3-e | digits that are read, one by one, in `digit_reads` | ranges in `digit_ranges`, for all operations (E4-b). The Stage of `add` and `sub` has `digit_ranges` and no `accesses` |

No other member of an old operation changes. All 25 old rows keep their price, which stands in table E3-b.

**What the reader takes.** E3-a gives the rules on values, grounds and labels that aren't repeated here.

- *Text.* A document is one JSON object in strict UTF-8, without a byte order mark, of at most 8,000,000 bytes, white space included. It is made of objects, arrays, strings, natural numbers and `null` alone. A number is written in decimal without a sign, a fraction, an exponent or a leading zero. A string has no backslash and no byte below 0x20. No object has a member twice, at any depth. At most 64 arrays and objects are open at one place. So `true` and `false` never occur.
- *White space.* Spaces, tabs, LF and CR may stand before the document, between its tokens and after it. No other byte may. How an image gets its input is another matter: E3-a gives that framing, and whoever starts an image supplies it.
- *Members.* The top object has exactly `batch`, `start`, `context`, `pool`, `admissions`, `offered`, `builtin_pool`, `grant`, `declarations`, `program`, `selection`. The context has exactly `admission`, `admission_map`, `build`, `descriptors`, `export`, `program`, `schedule`, `scope`. The descriptors have exactly `canonical`, `hash`, `profile`. The program has exactly `entry` and `definitions`. A definition has `parameters`, `sites` and either `root` or `rules`, a rule `patterns` and `body`. The grant has `W`, `C`, both or none; if one is missing, that is a ground (E3-d). A schedule that is an object has exactly `selection`, `after`, `cause` (E4-e). Any other member and any that is missing is a document error.
- *Values of these members.* `batch`, `start`, the strings of the context and `entry` are strings: `export` is `"b"`, `scope` is `"serial-root"`, `canonical` is `"K0"`, `hash` is `"H0"`. `pool` maps each label to a value: a number in decimal, `["natural",w,s]`, `["tuple",[labels]]` or `["case",choice,count,alternative,label]`. s is one text of w binary digits, the lowest first, and the highest is 1: `["natural",3,"011"]` is 6. The number 0 is `["natural",1,"0"]` and nothing else. No two labels hold equal contents, in whatever spelling, and no value contains itself. `admissions` maps handles to labels. `offered` is a list of one handle. `builtin_pool` is a list of labels of the pool, whatever their values, and a label may stand in it more than once. `W` and `C` are numbers. `declarations` is an object from choice name to count, or a list of pairs [name, count]. `selection` is [definition, occurrence, visit].
- *Names.* The name of a definition, a site, a parameter or a pattern variable isn't empty and has no dot. No site and no parameter is called `entry`. **A definition and a pattern variable may be called `entry`.** The parameters of one definition differ from each other and from the names of its sites. The name of a choice, a label, a handle, `batch` and `start` may be any string, the empty one too, but a declared choice name has none of the marks that E3-a lists.
- *Trees.* The sites of a definition form a tree under its root, or one tree under each rule's body. The entry has a root and exactly one parameter. Each site is written at one place only, as a root, as the body of one rule or as the child of one site, with one exception: the two operands of one `prim` may be the same site. A local names exactly one binder in whose scope it stands. A let's binder is in scope in the let's body, a branch's in that branch, a rule's variables in that rule's body, and a parameter in the tree under the root. A call names a definition with as many parameters as it has arguments, at least one. A literal names a label of the pool.

A breach is a document error: exit 2, no line. For a breach of *Text* or *White space* INPUT fixes which byte the message names, as in E3-d. For the others neither the place nor the words are fixed.

## E4-b · Charges and timing

**What an operation gives.** Let x be the left and y the right operand.

| Operation | Two numbers x, y |
|---|---|
| `mul` | xy |
| `divmod`, y > 0 | the tuple ⟨q, r⟩ with x = yq + r and 0 ≤ r < y |
| `divmod`, y = 0 | the tuple ⟨0, x⟩ |
| `shl` | x·2^y |
| `shr` | ⌊x/2^y⌋ |
| `and`, `or`, `xor` | digit by digit, without a fixed width |

If an operand is a tuple or a case, the result is the admitted none, and nothing is formed. This holds for `divmod` also if the divisor is 0. Else a committed event forms a new value, or three (E4-c), also if one is 0 or equals an operand. In ⟨0, x⟩ only the tuple is formed: the zero is the standing one, and x keeps its name. If an operand ends in a stop or in an unmatched call, the operation isn't reached.

**Table E4-b, prices.** a and b are the widths of x and y in this order, and m = max(a,b). For two numbers **w = a + b + R + T + γ**. R reserves the result, T the working space, γ counts the steps of the step schedule; for `divmod.short` and `divmod.zero` the price is more than they need (DIVISION, section 3). For a shift let u = 2^b−1, the greatest number of width b, and l = 2^(b−1), the least, but l = 0 if b = 1. For a division by a positive number let B = b+1, K = max(1, a−b+1) and L = min(a,b); L is only shown in the record.

| Row | When | R | p | T | γ | c |
|---|---|---|---|---|---|---|
| `mul.natural` | two numbers | a+b | bits(2(a+b+2)) | 8p | 2(ab+R) | bits(xy) |
| `divmod.zero` | y = 0 | 3 | bits(2(a+b+2)), shown but not used | 0 | 1 | 3 |
| `divmod.short` | y > 0, a < b | a+4 | bits(2(a+b+2)) | 8p | 2R | a+4 |
| `divmod.funded` | y > 0, a ≥ b | a+4 | bits(2(a+b+2)) | B+8p | 2B + 2K(3B+1) + 2b + 3 | 3+bits(q)+bits(r) |
| `shl.natural` | two numbers | a+u | bits(2(R+2)) | 4p | b+1+R | a+y, or 1 if x = 0 |
| `shr.natural`, near | b ≤ bits(a) | max(1, a−l) | bits(2(a+2)) | 4p | b+R | max(1, a−y) |
| `shr.natural`, far | b > bits(a) | 1 | bits(2(a+2)) | 4p | 1 | 1 |
| `and.natural` | two numbers | min(a,b) | bits(2(a+b+2)) | 4p | R+1 (Q1) | bits of the result |
| `or.natural`, `xor.natural` | two numbers | m | bits(2(a+b+2)) | 4p | R+1 (Q1) | bits of the result |
| `mul.wrong-kind`, `divmod.wrong-kind`, `shl.wrong-kind`, `shr.wrong-kind`, `and.wrong-kind`, `or.wrong-kind`, `xor.wrong-kind` | an operand is a tuple or a case | 0 | – | 0 | 1 | 0 |

For a wrong kind, w = h(x) + h(y) + 1. `bits(a)` is the width of the number a, which is itself a width.

INFERENCE · Why the price is so; this paragraph adds no rule. a+b pays for the two operands, also if no digit of them is read. R is never less than c. T holds fields of p digits, and a funded division has its buffer of B digits besides. For `and`, `or`, `xor` the size pass goes down from place R−1 to place c−1 and the emission up from 0 to c−1, together R+1 steps. For a shift there are at most b steps for the amount, one zero test (`shl` alone) and at most R digits written. The work w depends on the headers alone, the construction c can depend on digits: 2·2 costs [56,3] and 3·3 costs [56,4].

**What a quote may use.** The headers of the two operands, for `shl` also W, and nothing else. The divisor is classified so: b ≥ 2 means positive, and at b = 1 the zero mark decides. The name of the divisor plays no part, so 7 divided by a computed zero takes the row `divmod.zero`.

**Operands** are evaluated in written order. If one site is written in both places of a `prim`, it is evaluated and paid twice, and each time is a visit of its own. A read then gives the same name twice, a formation gives two names.

**The phases of an event, in order.** *Before the quote* is the instant when all operands are obtained and nothing has been quoted.

| Kind of row | Rows | Phases if it commits | If it is refused for work | If it is refused for construction |
|---|---|---|---|---|
| **sized** | `add.natural`, `sub.natural`, `mul.natural`, `divmod.funded`, `shl.natural`, `shr.natural` near, `and.natural`, `or.natural`, `xor.natural` | Quote, WorkCheck, WorkHold, SizePass, FullHold, Stage, Commit | Quote, WorkCheck | Quote, WorkCheck, WorkHold, SizePass, ConstructionCheck, Release |
| **sized by its headers** | `shr.natural` far | the same without SizePass | the same | the same without SizePass |
| **paired** | `divmod.zero`, `divmod.short`, both natural rows of `compare`, `tuple.form`, `case.form`, `length.tuple` | Quote, PairCheck, FullHold, Stage, Commit | Quote, PairCheck | Quote, PairCheck |
| **work only** | every other row that has events | Quote, WorkCheck, FullHold, Stage, Commit. `get.inside` and `get.outside` have PositionCheck between FullHold and Stage | Quote, WorkCheck | can't occur, c = 0 |

- Below, *sized* includes the far row of `shr.natural`. Its record has the form of the near one's, with three exceptions: no SizePass, `header_size` in its Quote, and `[]` as `digit_ranges` in its Stage.
- An event is refused for work if w > W, for construction if c > C. If both hold, it is refused for work. ConstructionCheck is written only when it refuses.
- A size pass that is reached runs also if C = 0.
- A sized row reads no digit before its WorkHold, a paired row none before its FullHold.
- `deficits` of a refused event: for a paired row [max(0,w−W), max(0,c−C)]; for a work-only row [w−W, 0]; for a refused ConstructionCheck [0, c−C]; for a refused WorkCheck of a sized row [w−W, d], where d is the number of D, below, if D has only one, else `null`. In a certified stop, below, it is [`null`, d] with the same d.
- `requested` in the event's line is [w,c]. For a refused WorkCheck of a sized row it is [w,s], where s is the number of S, below, if S has only one, else `null`. In a certified stop it is [`null`,`null`].
- `requested` in the Quote is [w,c], but [w,`null`] for every sized row, also if S has only one number, and [`null`,`null`] in a certified stop.
- An event that is refused or interrupted before its Commit pays nothing, and what it held is released. A stop at the Commit leaves the Commit and its payment.

**S and D.** A refused WorkCheck of a sized row writes down, in `width_evidence`, which constructions the widths a and b leave possible. No other fragment has it. The zero mark is not used here: S for 1 shifted left is that for 0 shifted left. S is the set of this table, and D is its image under s ↦ max(0, s−C). *Set*, *interval* and *point and interval* are the three ways in which the record writes them.

| Row | S |
|---|---|
| `add.natural` | set {a+1} if a = b ≥ 2, else set {m, m+1} |
| `sub.natural` | interval 1..1 if a < b; interval 1..max(1,a−1) if a = b; interval 1..a if a = b+1; else set {a−1, a} |
| `mul.natural` | set {1, m} if min(a,b) = 1, else set {a+b−1, a+b} |
| `divmod.funded` | interval a+4..a+4 if b = 1, else interval 5..R |
| `shl.natural`, a ≥ 2 | interval a+l..a+u |
| `shl.natural`, a = 1, b = 1 | interval 1..2 |
| `shl.natural`, a = 1, b ≥ 2 | point 1 and interval 1+l..1+u |
| `shr.natural`, near | interval max(1,a−u)..max(1,a−l) |
| `shr.natural`, far | interval 1..1 |
| `and.natural` | set {a} if a = b, else interval 1..min(a,b) |
| `or.natural` | set {m} |
| `xor.natural` | set {m} if a ≠ b, else interval 1..max(1,a−1) |

- A set with equal members has them once. An interval has both ends in it, also if they are equal.
- D has the kind of S, with one exception: if the point and the lower end of a point and interval both become 0, D is the interval from 0 to the image of the upper end. If only the point becomes 0, they stay two, also when the lower end becomes 1.
- `exact_width` is the number of S and `exact_deficit` that of D, if there is only one, also if it is written as an interval with equal ends. Else each is `null`.
- `minimum` is the least number of D. `classification` is `sufficient` if the greatest number of D is 0, `short` if its least is above 0, else `undetermined`.
- INFERENCE · Each number of S occurs as c for some operands of these widths, but for `divmod.funded` with b ≥ 2. There S only encloses c.

**The certified stop of `shl`.** If b ≥ bits(W) + 2, the quote forms neither 2^b nor w. It stops for work with the proof w > 2^(b−1) > W. The phases are Quote and WorkCheck, as for each refusal for work. Then:

- `e4_price` in the Quote has only `a`, `alpha`, `b` and `route`.
- The WorkCheck has `work_certificate` besides `width_evidence`.
- In S the two ends of the interval are not written out. The lower one, a+l, is `{"minus":0,"plus":a,"power":b-1}`, the upper one, a+u, is `{"minus":1,"plus":a,"power":b}`, with the numbers in place of the letters. Such an object means 2^power + plus − minus. The point 1 is a plain number.
- In D the image of such an end is the plain number 0 if 2^power + plus ≤ minus + C, with the `minus` of S. Else it is the same object with `minus` greater by C, so C for the lower and C+1 for the upper end. This holds also if C = 0 and also if the number would be small.
- `minimum` is the point of D if there is one, else D's lower end as D writes it. `classification` goes by the numbers that the objects mean.

Without a certificate all ends are plain numbers. INFERENCE · The same operands can be certified at one W and get a written price at the next: 1 shifted left by 4 is certified at W = 1. At W = 2 its price is written, and it is refused all the same.

**Table E4-b, digits read.** A *range* names an operand, a first digit, a last digit and a *sweep*, which is a word for what the pass does there. It means: the step schedule reads every digit from the first to the last, both included, in this direction. A range is written once, however often the schedule goes over it, and it is written also if a build reads fewer digits. The ranges stand in the record in the order of the table, from left to right. In the rows of `mul`, `and`, `or`, `xor`, c is the construction, which is there the width of the result.

| Row | Size pass | Emission, shown in Stage |
|---|---|---|
| `add.natural`, `sub.natural` | operand 1, 0 to a−1, `column`; operand 2, 0 to b−1, `column` | the same |
| `mul.natural` | operand 1, 0 to a−1, `column`; operand 2, 0 to b−1, `column` | operand 1, 0 to min(a,c)−1, `column`; operand 2, 0 to min(b,c)−1, `column`. That is the whole width unless a factor is 0 |
| `divmod.funded` | operand 1, a−1 to 0, `dividend`; operand 2, b−1 to 0, `compare`; and if q > 0, operand 2, 0 to b−1, `subtract` | the same |
| `divmod.short` | no size pass | operand 1, a−1 to 0, `remainder-emission` |
| `divmod.zero` | no size pass | no member `digit_ranges` |
| `shl.natural` | operand 2, b−1 to 0, `amount`; and if a = 1, operand 1, 0 to 0, `zero-test` | operand 1, 0 to a−1, `copy`; none if x = 0 |
| `shr.natural` | operand 2, b−1 to 0, `amount`. The far row has no size pass | operand 1, y to a−1, `copy`; none if y ≥ a |
| `and.natural`, `or.natural`, `xor.natural` | operand 1 with v = a, then operand 2 with v = b: from min(t,v)−1 down to c−1, `column`, where t is min(a,b) for `and` and m for the others; none if min(t,v) < c | operand 1 with v = a, then operand 2 with v = b: 0 to min(c,v)−1, `column` |
| `compare`, a = b | no size pass | operand 1, then operand 2, each from a−1 down to the highest place at which x and y differ, or to 0 if they are equal, `compare` |
| `compare`, a ≠ b | no size pass | none |
| every wrong kind | no size pass | no member `digit_ranges` |

Where the table says "none", no range is written for that operand, and if nothing is left the member is `[]`. For `compare` the member stands in `order_witness`, for all others in the Stage itself. Reading a width or a zero mark is no digit read.

A build may read whole words. The width and the number that it gives must not depend on digits outside the ranges. It may leave out digits that it doesn't need. It writes the ranges of the table in every case.

## E4-c · Names, continuations and calls

**Names.** A value has one name, and the record writes it wherever the value stands, also as a slot of another.

| Value | Name |
|---|---|
| the number zero of the pool, used or not, under whatever label, also inside other values; and the zero in the ⟨0, x⟩ of a division by zero, also if the pool has none | `["canonical","natural-zero"]` |
| any other value of the pool | its label, a text |
| the empty tuple, if the start uses no empty tuple of the pool | `["builtin","empty-tuple"]` |
| the admitted none, if the start uses no option.0(⟨⟩) of the pool | `["builtin","none"]`. It is option.0, and its payload is the empty tuple by its name in this start |
| the k-th value formed in the run, k from 1 | `["formed",k]` |

The start *uses* a value of the pool if it is offered, stands in `builtin_pool`, is the literal of any site, also in a definition that nobody calls, or is inside such a value. Nothing else counts as a use, neither a pattern nor a written case. A value formed later changes none of these names. A comparison takes its payload from the same empty tuple.

**Which events form values.** A committed natural row of `add`, `sub`, `mul`, `shl`, `shr`, `and`, `or`, `xor` forms one number. `length.tuple` forms one number, a `compare` of two numbers one case, `tuple.form` one tuple, `case.form` one case, `divmod.zero` one tuple.

**A division by a positive number forms three** (Q2). `divmod.short` and `divmod.funded` form them in one Commit: the quotient takes the next number, the remainder the one after it, the tuple the third. No stop is possible between them. This is an order of names. It doesn't say in which order a build fills its storage.

No other event forms a value. A read, a call, a `get`, an analysis and every wrong kind hand on a value with its name. An event that doesn't commit takes no number.

There is no look-up of equal contents. A formed zero is `["formed",k]`, also if the pool has a zero. In ⟨0, x⟩ of a division by zero the first slot is the standing zero, also if the pool has no zero, and the second slot is the name of x. Neither takes a number. The member `canonical_zero` of `start_context` depends on the pool alone.

All else in E3-c holds: origins and payments of operands, calls, jumps, analyses, rules and the order of release. A wrong kind hands on the admitted none as a paid value, not as a bare none.

## E4-d · Pre-entry decision

E3-d holds, with its grounds, its reports and its order: first the document, then the grounds, then the screen of B14. The screen covers both operands of the seven, as it does for `add`: if at a live site the operand is an analysis, or a let whose body, or that let's body and so on, is one, the start gets exit 2 and no line.

*Live* sites are found without looking at any value. The entry is reached, and so is each definition that is called at a live site. In a reached definition with a root every site is live, also in a branch that no run takes. In one with rules the sites under the bodies are live up to and with the first rule whose patterns are all variables, each with another name. If there is no such rule, all are. A division needs no zero in the pool and adds no ground.

## E4-e · Observation and interruption

The lines and their members are in MEMBERS. What E3-e says of bytes, of the projection and of the comparer holds.

**Interruptions.** `context.schedule` is the text `no-external-interruption`, or `{"selection":[definition,occurrence,visit],"after":a,"cause":c}` with a one of `before-quote`, `hold`, `commit` and c any text. It stops the run at the chosen visit of a priced site:

| `after` | When | Lines |
|---|---|---|
| `before-quote` | the operands are obtained | no phase is reached, so `fragments` is `[]`. The member `phase` is `HostStop`, and `requested`, `deficits` and `attempted_debit` are `null`. There is no `primitive` |
| `hold` | after FullHold | the phases up to FullHold, then HostStop, then Release of the full pair. No Stage, no Commit |
| `commit` | after Commit | the whole paid event, with `stop` beside `commit` in `terminal`. The names are taken and the pair is paid |

If the event is refused before the chosen `hold` or `commit`, the refusal ends the run and the schedule has no effect. A visit that never comes has none either. A definition or a site that isn't there, a site that has no event, and a visit 0 are document errors.

After the line of the stopped event come the `analysis-subject-cut` lines of the open analyses, then the projection. Only the `rule-selection` line of a call refused for work stands before them. In the projection the member `stop` has only the cause for an interruption and only the axis for a refusal. **Exit:** 0 for every run that has a projection, whether it ends with a result, an unmatched call, a refusal or an interruption.

**Limits of a build.** How long a number, how high a price and how long a record may be is the choice of the build, and a build names its limits. They are no rule of the edition. A run that meets one is *incomplete*: it writes neither the line that it can't make nor any later one, so there is no whole projection. Lines written before stay. It says outside the record which limit it met, and at which site and visit if it stands at an event. Its exit isn't 0. A build that can still choose it takes neither 0 nor 2. If storage runs out before that, it can be any other than 0, also 2, so an exit 2 without a message about the document doesn't show that the document was refused. An incomplete run never counts as agreement. But each whole line that it has written must be that of the expected record, and a line that differs is a difference. A limit on the length of a result comes after every refusal and after a stop before the quote or at `hold` of the same event, and before a stop at its `commit`. A limit is never told as a refusal for work or construction.

**No room for the buffer** (Q3). A funded division needs B digits beside its result. An image asks for them after the WorkHold, when c isn't known yet. If there is no room, the hold is released and the run is incomplete, as at any lack of storage in E3-b. So this can come before a refusal for construction and before a stop at `hold` of the same event. The order given above is for the length of a result alone.

## E4-f · How to judge the files

Expected records are made without the build that they judge, and frozen before it runs. Compare one fresh run for each observer: all bytes of the output, and the exit. FREEZE.md names the frozen starts.

## E4-g · Boundary

The starts and records of all earlier editions stay as they are. A build that lacks some of the 41 rows doesn't start a program with an operation that needs one of them. It writes no line, and its exit isn't 0. This page claims no compiled run and no qualification.

## E4-h · Where the rules come from

Nothing has to be looked up here. The meaning and most prices come from pages of `docs/spec/evaluator/`: MUL, DIVMOD, DIVMOD-ZERO, SHIFT, BITWISE and WRONG-KIND. Those pages describe trial profiles, go on changing, and hold for a4-pair in nothing. They differ from this page in at least these points:

| Page | It says | Here |
|---|---|---|
| DIVMOD | a pass clears the buffer and makes a rounds, for 8a(b+1)+2R steps | DIVISION, section 1 |
| DIVMOD-ZERO | a zero divisor is known by its identity | the zero mark. A computed zero counts too |
| BITWISE | 2(m+1) steps | R+1 (Q1) |
| SHIFT | the order in which the amount's digits are read is open | from b−1 down to 0 |
| WRONG-KIND | the other kinds are tuples and the built-in none | every case is one, and counts 1 |
| all | results that are "interned", and values known by their identity | E4-c |
| on `add`, `sub`, `compare` | digits listed one by one | ranges |

## E4-i · Example

These lines come from a run of the reference evaluator with the seven operations. The rules above hold if a line should differ from them. The start divides 13 by 3, with the observer ordinary:

~~~json
{"batch":"B","start":"s","context":{"admission":"A","admission_map":"M","build":"B","descriptors":{"canonical":"K0","hash":"H0","profile":"a4-pair"},"export":"b","program":"P","schedule":"no-external-interruption","scope":"serial-root"},"pool":{"x":13,"y":3},"admissions":{"h":"x"},"offered":["h"],"builtin_pool":[],"grant":{"W":200,"C":20},"declarations":[],"program":{"entry":"d","definitions":{"d":{"parameters":["p"],"root":"n","sites":{"n":["prim","divmod",["a","b"]],"a":["local","d.p"],"b":["literal","y"]}}}},"selection":["d","n",1]}
~~~

For an evaluator this is the document as it stands. Its record has 5 lines: the entry, two reads, the division and the projection. The division has a = 4, b = 2, B = 3, K = 3, p = bits(16) = 5, R = 8, T = 3+40, γ = 6+60+4+3 = 73, so w = 4+2+8+43+73 = 130. q = 4 and r = 1, so c = 3+3+1 = 7. This is its line:

~~~json
{"activation":1,"attempted_debit":[130,7],"balances_before":[197,20],"batch":"B","committed_pair":[133,7],"committed_prefix_after":4,"committed_prefix_before":3,"debit_attempted":true,"deficits":[0,0],"definition":"d","event":"divmod","event_debit":[130,7],"fragments":[{"e4_price":{"K":3,"L":2,"R":8,"T":43,"a":4,"alpha":6,"b":2,"divisor_classification":{"classification":"positive","method":"validated-width","reference":"y"},"gamma":73,"p":5,"route":"divmod.funded"},"operand_headers":[{"access":"operand-header","contribution":4,"kind":"natural","phase":"Quote","position":1,"reference":"x","width":4},{"access":"operand-header","contribution":2,"kind":"natural","phase":"Quote","position":2,"reference":"y","width":2}],"phase":"Quote","requested":[130,null]},{"affordable":true,"phase":"WorkCheck"},{"pair":[130,0],"phase":"WorkHold","unreserved":[67,20]},{"construction":7,"digit_ranges":[{"first":3,"last":0,"position":1,"reference":"x","sweep":"dividend"},{"first":1,"last":0,"position":2,"reference":"y","sweep":"compare"},{"first":0,"last":1,"position":2,"reference":"y","sweep":"subtract"}],"phase":"SizePass","widths":{"quotient":3,"remainder":1}},{"pair":[130,7],"phase":"FullHold","replaces":[130,0],"unreserved":[67,13]},{"construction":7,"digit_ranges":[{"first":3,"last":0,"position":1,"reference":"x","sweep":"dividend"},{"first":1,"last":0,"position":2,"reference":"y","sweep":"compare"},{"first":0,"last":1,"position":2,"reference":"y","sweep":"subtract"}],"header":{"arity":2,"kind":"tuple"},"natural_stages":[{"binary_digits":"100","natural":4,"reference":["formed",1],"role":"quotient","width":3},{"binary_digits":"1","natural":1,"reference":["formed",2],"role":"remainder","width":1}],"phase":"Stage","reference":["formed",3],"slots":[["formed",1],["formed",2]],"widths":{"quotient":3,"remainder":1}},{"debit":[130,7],"paid_event":{"activation":1,"commit_ordinal":4,"definition":"d","occurrence":"n","site":"d.n","visit":1},"phase":"Commit","publication":{"construction":7,"digit_ranges":[{"first":3,"last":0,"position":1,"reference":"x","sweep":"dividend"},{"first":1,"last":0,"position":2,"reference":"y","sweep":"compare"},{"first":0,"last":1,"position":2,"reference":"y","sweep":"subtract"}],"header":{"arity":2,"kind":"tuple"},"natural_stages":[{"binary_digits":"100","natural":4,"reference":["formed",1],"role":"quotient","width":3},{"binary_digits":"1","natural":1,"reference":["formed",2],"role":"remainder","width":1}],"reference":["formed",3],"slots":[["formed",1],["formed",2]],"widths":{"quotient":3,"remainder":1}}}],"held_account":[],"holds_consumed":[[130,7]],"holds_reached":[[130,0],[130,7]],"holds_released":[],"initial":[200,20],"kind":"private-event","latest_debit":[130,7],"observer":"ordinary","occurrence":"n","outstanding":[0,0],"pending_arguments":[],"phase":"Commit","primitive":{"position_check":"unreached","result_source":{"kind":"formed-tuple","reference":["formed",3]},"route":"divmod.funded"},"request_prefix":[],"requested":[130,7],"settled":[67,13],"site":"d.n","source":{"operands":[{"paid_event":{"activation":1,"commit_ordinal":2,"definition":"d","occurrence":"a","site":"d.a","visit":1},"position":1,"reference":"x","site":{"definition":"d","occurrence":"a","site":"d.a"}},{"paid_event":{"activation":1,"commit_ordinal":3,"definition":"d","occurrence":"b","site":"d.b","visit":1},"position":2,"reference":"y","site":{"definition":"d","occurrence":"b","site":"d.b"}}]},"start":"s","start_context":{"admission":"A","admission_map":"M","admitted_input":"x","build":"B","choices":{"option":2,"order":3,"truth":2},"descriptors":{"canonical":"K0","hash":"H0","profile":"a4-pair"},"entry":"d","export":"b","grant":{"C":20,"W":200},"meaning_manifest":{"head_coverage":{},"possible_effects":[]},"offered":["h"],"program":"P","schedule":"no-external-interruption","scope":"serial-root","selection":["d","n",1]},"terminal":{"commit":{"activation":1,"commit_ordinal":4,"definition":"d","occurrence":"n","site":"d.n","visit":1}},"trail_prefix":[],"visit":1}
~~~

If the same program shifts 1 left by 9 with W = 3 and C = 1 at the shift, then a = 1, b = 4 and bits(3)+2 = 4, so the stop is certified. S is the point 1 and the interval from 1+8 to 1+15. In D the point has become 0, and each end has `minus` greater by C = 1. The `fragments` of the shift are:

~~~json
[{"e4_price":{"a":1,"alpha":5,"b":4,"route":"shl.natural"},"operand_headers":[{"access":"operand-header","contribution":1,"kind":"natural","phase":"Quote","position":1,"reference":"x","width":1},{"access":"operand-header","contribution":4,"kind":"natural","phase":"Quote","position":2,"reference":"y","width":4}],"phase":"Quote","requested":[null,null]},{"affordable":false,"phase":"WorkCheck","size_pass":"unreached","width_evidence":{"classification":"undetermined","deficit_image":{"kind":"point-interval","lower":{"minus":1,"plus":1,"power":3},"point":0,"upper":{"minus":2,"plus":1,"power":4}},"exact_deficit":null,"exact_width":null,"minimum":0,"possible_widths":{"kind":"point-interval","lower":{"minus":0,"plus":1,"power":3},"point":1,"upper":{"minus":1,"plus":1,"power":4}},"symbolic_deficit":{"C":1,"definition":"d","expression":"max(0,bits(left<<right)-C)","occurrence":"n","operands":["x","y"],"price_row":"shl.natural","profile":"a4-pair","site":"d.n","visit":1}},"work_certificate":{"available":3,"power":3,"row":"shl.natural","symbolic_deficit":{"W":3,"definition":"d","expression":"a+b+R+T+gamma-W","occurrence":"n","operands":["x","y"],"price_row":"shl.natural","profile":"a4-pair","site":"d.n","visit":1},"width":4}}]
~~~
