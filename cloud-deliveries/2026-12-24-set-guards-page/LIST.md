# The sentences and their likeliest misreading

SOURCE: left, sentences of EDITION.md, MEMBERS.md and DIVISION-PRICE.md of edition 4 at e2c7b8b8, shortened, in the order of the pages; where edition 4 takes a rule over from edition 3's page unchanged, that page is meant. INFERENCE: right, what a careful programmer could take it for. Written before any trial, before the set's records were opened and before the earlier work on gaps was read.


## Words (EDITION, head)

| No | Sentence | Misreading |
|---|---|---|
| 1 | W and C are what is left of them when an event is reached, not the grant. | W and C are the grant. |
| 2 | bits(x), with bits(0) = 1. | bits(0) = 0. |
| 3 | bits(x) is the count of binary digits. | It is found with a floating logarithm, or in a word of 64 bits: wrong at 2^53, 2^64 and above. |
| 4 | h(v) is the width of a number and 1 for a tuple or a case. | A case counts the width of its payload, or 1 more. |
| 5 | h(v) is ... 1 for a tuple. | A tuple counts its arity. |
| 6 | The zero mark tells 0 from 1 at width 1. | A number of width 1 is taken as 0. |

## E4-a, how E3 is read

| No | Sentence | Misreading |
|---|---|---|
| 7 | What E3 says for a3b-pair alone holds for a4-pair too. | meaning_manifest is left out for a4-pair. |
| 8 | Reject ... a member named `divmod` included. | A member `divmod` at the top is let pass. |
| 9 | Left is the number to be shifted or the dividend, right is the amount or the divisor. | Swapped. |
| 10 | n is the number of values formed; a division takes three. | The counter goes on by one for each event. |
| 11 | A call that is handed over is charged once, like any call. | It is not charged, or its lines are left out. |
| 12 | A jump keeps its line and gets the next activation number. | A jump keeps the activation. |
| 13 | The lines of the record are the same either way. | A call handed over drops the pending frames of its caller. |

## E4-a, what the reader takes: text and white space

| No | Sentence | Misreading |
|---|---|---|
| 14 | `true` and `false` never occur. | They are let pass as cause or label. |
| 15 | At most 64 arrays and objects are open at one place, the outermost object and an empty one counted. | The outermost isn't counted, so 65 pass. |
| 16 | ... 64 ... an empty one counted. | An empty one isn't counted. |
| 17 | A string has no backslash. | `\"` or `\\` is taken. |
| 18 | No byte below 0x20 in a string; 0x7F and above may stand. | 0x7F or a character above U+FFFF is refused. |
| 19 | A document has at most 8,000,000 bytes, white space included. | The limit is 2^23, or the last line feed is not counted. |
| 20 | No object has a member twice, at any depth. | The last one wins. |
| 21 | A number has no leading zero, sign, fraction or exponent. | 05, 1e3 or 1.0 are taken. |
| 22 | Spaces, tabs, LF and CR may stand between tokens. | CR or a tab is refused, or a form feed is taken. |

## E4-a, what the reader takes: members and their values

| No | Sentence | Misreading |
|---|---|---|
| 23 | The top object has exactly eleven members. | A further member is overlooked. |
| 24 | The top object has exactly eleven members; `builtin_pool` is one. | A missing builtin_pool counts as an empty list. |
| 25 | The context has exactly eight members. | A further or missing member is let pass. |
| 26 | The descriptors have exactly three members. | A further member is let pass. |
| 27 | A definition has `parameters`, `sites` and either `root` or `rules`. | Both at once are let pass. |
| 28 | A rule has `patterns` and `body`. | A further member is let pass. |
| 29 | The grant has no other members than W and C. | A further member is let pass. |
| 30 | The grant is there. | A missing grant is a ground, not a document error. |
| 31 | If W, C or both are missing, that is a ground. | A document error. |
| 32 | If W, C or both are missing, that is one ground. | Two grounds if both are missing, so exit 2. |
| 33 | A schedule that is an object has exactly `selection`, `after`, `cause`. | A further member is let pass. |
| 34 | A schedule is the text `no-external-interruption` or an object. | Any text is let pass. |
| 35 | `export` is "b", `scope` "serial-root", `canonical` "K0", `hash` "H0". | Any text is let pass. |
| 36 | The strings of the context are strings. | Any value is let pass. |
| 37 | s is one text of w binary digits, the lowest first. | The highest first. |
| 38 | The highest digit is 1; 0 is `["natural",1,"0"]` and nothing else. | `["natural",2,"10"]` is taken as 1. |
| 39 | s has w digits. | w isn't compared with the length. |
| 40 | No two labels hold equal contents, in whatever spelling. | 6 and ["natural",3,"011"] are let pass side by side. |
| 41 | No two labels hold equal contents. | Tuples with equal fields, or cases with another count, aren't compared (rightly compared: contents include the count). |
| 42 | No value contains itself. | Not checked where the value isn't used. |
| 43 | `admissions` maps handles to labels. | A label that the pool lacks is taken as a missing handle (a ground). |
| 44 | `offered` is a list of one handle. | Two or none are let pass. |
| 45 | `builtin_pool`: a label may stand in it more than once. | A repetition is refused. |
| 46 | `builtin_pool` is a list of labels of the pool, whatever their values. | Only the empty tuple and the none may stand there. |
| 47 | `declarations` is an object or a list of pairs. | The object form is refused. |
| 48 | `selection` is [definition, occurrence, visit]. | A number too big for a word, or a visit 0 under ordinary, is refused. |
| 49 | The name of a definition, site, parameter or variable isn't empty and has no dot. | Empty or dotted names pass. |
| 50 | No site and no parameter is called `entry`. | Such a parameter passes. |
| 51 | A definition may be called `entry`. | It is refused. |
| 52 | A pattern variable may be called `entry`. | It is refused. |
| 53 | The parameters of one definition differ from each other. | Not checked. |
| 54 | The parameters differ from the names of its sites. | Not checked. |
| 55 | Choice, label, handle, `batch` and `start` may be any string, the empty one too. | The empty one is refused. |
| 56 | A declared choice name has none of the marks . ( ) , ⟨ ⟩. | Not checked. |
| 57 | ... a *declared* choice name has none of the marks. | Checked also for a choice name in the pool or in a site that is not declared. |
| 58 | The entry has a root and exactly one parameter. | Not checked. |
| 59 | Each site is written at one place only; every site is on a path. | A lost site or a shared one passes. |
| 60 | ... with one exception: the two operands of one `prim` may be the same site. | It is refused. |
| 61 | ... the two operands of one `prim`. | `get` or a tuple may do the same. |
| 62 | A local names exactly one binder in whose scope it stands. | A local out of scope passes, for example in the else. |
| 63 | A local names *exactly one* binder: f.r0.b0 can be a variable and an arm. | The inner one is taken. |
| 64 | A parameter is in scope in the tree under the root. | Also in the bodies of rules. |
| 65 | A call names a definition with as many parameters as arguments, at least one. | A call without arguments passes. |
| 66 | A literal names a label of the pool. | A missing label is seen only when read. |
| 67 | An operation of `prim` is one of ten. | An unknown one passes until reached. |
| 68 | The seven operations under another profile stay a document error. | They run under a3b-pair. |
| 69 | A breach is a document error: exit 2, no line. | A report is written. |

## E4-b, what an operation gives

| No | Sentence | Misreading |
|---|---|---|
| 70 | `mul` gives xy. | In 64 or 128 bits. |
| 71 | `divmod`, y > 0: ⟨q, r⟩. | ⟨r, q⟩. |
| 72 | `divmod`, y = 0: ⟨0, x⟩. | ⟨0, 0⟩, or ⟨x, 0⟩, or none. |
| 73 | `shl` gives x·2^y. | x and y swapped. |
| 74 | `shr` gives ⌊x/2^y⌋. | Rounded; or 1 as least result. |
| 75 | `shr` ... y not below the width gives 0. | y is taken modulo 64. |
| 76 | `and`, `or`, `xor` go digit by digit without a fixed width. | On 64 digits. |
| 77 | If an operand is a tuple or a case, the result is the admitted none. | The left operand, or a new none is formed. |
| 78 | This holds for `divmod` also if the divisor is 0. | ⟨0, x⟩ for a tuple x. |
| 79 | Else a committed event forms a new value, also if one is 0 or equals an operand. | An operand's name is handed on when equal. |
| 80 | ... forms a new value also if one is 0. | 0 gets the standing name. |
| 81 | In ⟨0, x⟩ only the tuple is formed. | Three numbers are taken. |
| 82 | If an operand ends in an unmatched call, the operation isn't reached. | A line is written for it. |

## E4-b, table of prices

| No | Sentence | Misreading |
|---|---|---|
| 83 | w = a + b + R + T + γ. | a + b is left out where no digit is read (short division, shl.zero, far shr). |
| 84 | mul: R = a+b. | R = max(a,b). |
| 85 | mul: p = bits(2(a+b+2)). | bits(2(a+b)+2). |
| 86 | mul: T = R+8p. | 8p; or R+4p. |
| 87 | mul: γ = ab+2R. | 2(ab+R), or ab+R. |
| 88 | mul: c = bits(xy). | a+b. |
| 89 | divmod.zero: R 3, γ 1, c 3. | c = 2, or γ = 3. |
| 90 | divmod.zero: p is shown but not used. | p left out of the quote. |
| 91 | divmod.zero: y = 0 also if x = 0 or a > 1. | 0 ÷ 0 or a big dividend goes to `funded`. |
| 92 | divmod.short: a < b. | x < y (value). |
| 93 | divmod.short: R = a+4. | 5+a, or b+4. |
| 94 | divmod.short: T = 8p. | B+K+8p. |
| 95 | divmod.short: γ = R. | 2R. |
| 96 | divmod.short: c = a+4. | 3+bits(q)+bits(r) measured (equal), or 3+a. |
| 97 | divmod.funded: a ≥ b, also if x < y. | Goes to the short row if x < y. |
| 98 | divmod.funded: R = a+4. | R = K+b+4. |
| 99 | divmod.funded: K = max(1, a−b+1). | K = bits(q), or a−b. |
| 100 | divmod.funded: B = b+1. | B = b. |
| 101 | divmod.funded: T = B+K+8p. | 8p; or B+8p. |
| 102 | divmod.funded: γ = B + K(B+1) + b + R. | K·B; or the last correction only counted when the sign is 1. |
| 103 | divmod.funded: c = 3+bits(q)+bits(r). | R. |
| 104 | shl.zero: x = 0. R 1, T 4p, γ 1. | γ = b+R. |
| 105 | shl.zero: p = bits(2(R+2)) = 3. | bits(2(a+b+2)). |
| 106 | shl.natural: R = a+u, u = 2^b−1. | R = a+y. |
| 107 | shl.natural: u = 2^b−1. | u = 2^b. |
| 108 | shl.natural: p = bits(2(R+2)). | bits(2(a+b+2)). |
| 109 | shl.natural: γ = b+R. | R+1, or R. |
| 110 | shl.natural: c = a+y. | a+u. |
| 111 | shr: near if b ≤ bits(a). | near if y < a; or if b < bits(a). |
| 112 | shr near: R = max(1, a−l), l = 2^(b−1). | R = a. |
| 113 | shr near: l = 0 if b = 1. | l = 1 at b = 1. |
| 114 | shr near: R = max(1, ...). | R can be 0. |
| 115 | shr: p = bits(2(a+2)). | bits(2(R+2)), or bits(2(a+b+2)). |
| 116 | shr near: γ = b+R. | R+1. |
| 117 | shr far: R 1, γ 1. | γ = b+1. |
| 118 | shr: c = max(1, a−y). | a−y. |
| 119 | and: R = min(a,b). | m. |
| 120 | or, xor: R = m. | a. |
| 121 | and, or, xor: γ = R+1. | 2(m+1), or R. |
| 122 | and, or, xor: p = bits(2(a+b+2)). | bits(2(m+2)). |
| 123 | and, or, xor: c is the width of the result. | R. |
| 124 | For a wrong kind w = h(x)+h(y)+1. | 1; or 3 whatever the widths. |
| 125 | wrong kind: c = 0, no R, T. | R = 1. |
| 126 | All 25 old rows keep their price. | The new forms of T or γ are taken for add, sub and compare too. |

## E4-b, the quote, operands, phases

| No | Sentence | Misreading |
|---|---|---|
| 127 | The headers of the two operands, for `shl` also W, and nothing else (are used by a quote). | The quote uses the values: c is written for a sized row. |
| 128 | The divisor is classified: b ≥ 2 positive, at b = 1 the zero mark decides. | By its name: only the standing zero is 0. |
| 129 | The left operand of `shl` is classified before a certified stop is thought of. | 0 shifted by a very long amount is certified. |
| 130 | If it is 0, the row is `shl.zero`, whatever the amount and W are. | A short W makes another row. |
| 131 | Operands are evaluated in written order. | The right one first. |
| 132 | If one site is written in both places it is evaluated and paid twice, each a visit of its own. | Once. |
| 133 | A formation gives two names. | One name for both places. |
| 134 | Sized rows: Quote, WorkCheck, WorkHold, SizePass, FullHold, Stage, Commit. | mul is checked as a pair. |
| 135 | Paired rows: divmod.zero, divmod.short, shl.zero ... | divmod.short is sized. |
| 136 | divmod.zero is paired. | Work only. |
| 137 | shl.zero is paired. | Sized. |
| 138 | shr far is sized by its headers: the same without SizePass. | A SizePass is written; or it is paired. |
| 139 | Work only: every other row, c = 0; the wrong kinds. | A PairCheck is written. |
| 140 | get.inside and get.outside have PositionCheck between FullHold and Stage. | Also get.wrong-kind; or before FullHold. |
| 141 | An event is refused for work if w > W, for construction if c > C. | ≥. |
| 142 | If both hold, it is refused for work. | For construction, or both axes. |
| 143 | ConstructionCheck is written only when it refuses. | Always. |
| 144 | A size pass that is reached runs also if C = 0. | It is refused at once. |
| 145 | `deficits`, paired row: [max(0,w−W), max(0,c−C)]. | The second is 0 when the work fails. |
| 146 | `deficits`, paired, refused for construction: [0, c−C]. | The first is w−W < 0 or null. |
| 147 | `deficits`, work only: [w−W, 0]. | [w−W, null]. |
| 148 | `deficits`, refused ConstructionCheck: [0, c−C]. | [w−W.., ] or [null, c−C]. |
| 149 | `deficits`, refused WorkCheck of a sized row: [w−W, d], d the one number in D. | null whenever S has more than one. |
| 150 | So one can be null and the other not (requested and deficits). | Both null together. |
| 151 | In a certified stop `deficits` is [null, d]. | [null, null]. |
| 152 | `requested` in the line of a refused WorkCheck is [w,s]. | [w,null] always. |
| 153 | `requested` in the Quote is [w,null] for every sized row, also if S has only one number. | [w,s]. |
| 154 | [null,null] in a certified stop. | [null,s], or w. |
| 155 | What it held is released. | settled lacks the hold. |
| 156 | What its line shows of the size pass is construction, ranges and the two widths, no digit of the result. | The result is shown at a refusal for construction. |
| 157 | A stop at the Commit leaves the Commit and its payment. | It is rolled back. |

## E4-b, S and D

| No | Sentence | Misreading |
|---|---|---|
| 158 | Only a refused WorkCheck of a sized row has width_evidence. | Also ConstructionCheck. |
| 159 | S add: {a+1} if a = b ≥ 2, else {m, m+1}. | {a+1} also at a = b = 1. |
| 160 | S sub: 1..1 if a < b. | Set {1}. |
| 161 | S sub: 1..max(1,a−1) if a = b. | 1..a. |
| 162 | S sub: 1..a if a = b+1. | {a−1, a}. |
| 163 | S sub: {a−1, a} else. | interval. |
| 164 | S mul: {1, m} if min(a,b) = 1. | {a+b−1, a+b} always; or {m}. |
| 165 | S mul: {a+b−1, a+b}. | interval. |
| 166 | S mul, a = b = 1: {1}, once. | {1,1}. |
| 167 | S funded: a+4..a+4 if b = 1. | max(5,a+3)..a+4. |
| 168 | S funded: max(5, a−b+4)..R. | 5..R; or max(4,...). |
| 169 | S funded is written as an interval. | As a set. |
| 170 | S shl: a+l..a+u. | a..a+u; l = 1 at b = 1. |
| 171 | S shr near: max(1,a−u)..max(1,a−l). | Ends swapped, or without the max. |
| 172 | S shr far: interval 1..1. | set {1}. |
| 173 | S and: {a} if a = b. | 1..a (the top digits are both 1). |
| 174 | S and: 1..min(a,b) else. | 1..m. |
| 175 | S or: {m}, a set. | interval m..m. |
| 176 | S xor: {m} if a ≠ b, else 1..max(1,a−1). | 1..m; or 1..a−1 giving 0 at a = 1. |
| 177 | A set with equal members has them once; so D too. | D keeps two zeros. |
| 178 | D has the kind of S. | D with one member is written as a set. |
| 179 | exact_width/exact_deficit are the one number also of an interval with equal ends. | null for each interval. |
| 180 | exact_deficit is that of D, also if S has more. | null whenever exact_width is null. |
| 181 | `minimum` is the least number of D. | Of S. |
| 182 | sufficient if the greatest number of D is 0. | If the least is 0. |
| 183 | short if its least is above 0. | If its greatest is above 0. |
| 184 | D is the image under max(0, s−C), C what is left. | C of the grant. |
| 185 | 7 never occurs for divmod.funded at a = 3, b = 2, but stands in S. | It is taken out of the interval. |

## E4-b, the certified stop

| No | Sentence | Misreading |
|---|---|---|
| 186 | b ≥ bits(W) + 2. | b > bits(W)+2, b ≥ bits(W)+1. |
| 187 | ... with W as it is left at this event. | The grant. |
| 188 | x > 0 (is needed). | a ≥ 2 is needed. |
| 189 | The phases are Quote and WorkCheck. | The quote is left out. |
| 190 | e4_price has only a, alpha, b and route. | Has p too. |
| 191 | The WorkCheck has work_certificate besides width_evidence. | In place of it. |
| 192 | work_certificate: power b−1, available W, width b. | power b. |
| 193 | Lower end {minus 0, plus a, power b−1}. | plus a−1. |
| 194 | Upper end {minus 1, plus a, power b}. | {0, a−1, b}. |
| 195 | In D an end is the plain 0 if 2^power + plus ≤ minus + C. | <. |
| 196 | Else the same object with `minus` greater by C, C+1 for the upper end. | C for both. |
| 197 | This holds also if C = 0 and also if the number would be small. | Written as a plain number. |
| 198 | `minimum` is D's lower end as D writes it. | A plain number, or the power object also when 0. |
| 199 | `classification` goes by the numbers that the objects mean. | Always `short`. |
| 200 | ... undetermined, if only the lower end is 0. | `short`. |
| 201 | If C is at least a+u ... minimum and exact_deficit are 0, deficits [null,0]. | null. |
| 202 | bits(W) at W = 0 is 1: b ≥ 3. | bits(0) = 0: b ≥ 2. |
| 203 | Without a certificate all ends are plain numbers. | Power objects in every refusal of shl. |
| 204 | A priced refusal just below the threshold is no certified stop. | w > W is tested by the certificate alone. |

## E4-b, digits read

| No | Sentence | Misreading |
|---|---|---|
| 205 | Ranges stand in the order of the table. | Right operand first; or interleaved. |
| 206 | A range is written once, however often the schedule goes over it. | K times for the divisor. |
| 207 | It is written also if a build reads fewer digits. | An amount or a factor 0 gives []. |
| 208 | add, sub: size pass and emission the same two ranges. | The emission has [] or accesses. |
| 209 | mul: emission none. | The ranges again. |
| 210 | divmod.funded: operand 1 a−1 to 0, operand 2 0 to b−1. | Both down. |
| 211 | divmod.funded: emission none, [] stands. | The member is missing. |
| 212 | divmod.short: operand 1 a−1 to 0 `remainder-emission`. | 0 to a−1. |
| 213 | divmod.zero: no member digit_ranges. | []. |
| 214 | shl.zero: `[]`. | No member. |
| 215 | shl: operand 2 b−1 to 0 `amount`. | 0 to b−1. |
| 216 | shl: emission operand 1, 0 to a−1 `copy`. | a−1 to 0. |
| 217 | shr: emission y to a−1. | 0 to a−1−y. |
| 218 | shr: none if y ≥ a. | One range y to a−1 with first > last at y = a. |
| 219 | shr far has no size pass. | The amount is read. |
| 220 | bitwise size pass: from min(t,v)−1 down to c−1. | Down to 0. |
| 221 | bitwise size pass: t is min(a,b) for `and`, m for the others. | m for all. |
| 222 | bitwise size pass: last c−1. | c (without the digit that decides). |
| 223 | bitwise size pass: none if min(t,v) < c. | first < last written; or ≤. |
| 224 | bitwise emission: 0 to min(c,v)−1. | 0 to c−1 also in the shorter operand. |
| 225 | compare, a = b: from a−1 down to the highest place of difference. | One place further; or to 0. |
| 226 | compare, equal: to 0. | None. |
| 227 | compare: first_difference is a place, null if equal. | Counted from the top. |
| 228 | wrong kind: no member digit_ranges. | []. |

## E4-c, names

| No | Sentence | Misreading |
|---|---|---|
| 229 | The number zero of the pool has the canonical name under whatever label. | Its label. |
| 230 | ... also inside other values. | A slot keeps the label. |
| 231 | Any other value: its label. | A number read through two labels ... |
| 232 | The empty tuple is ["builtin","empty-tuple"] if the start *uses* no empty tuple of the pool. | If the pool has none. |
| 233 | The none is ["builtin","none"] if the start uses no none of the pool. | If the pool has none. |
| 234 | Uses: is offered. | Not counted. |
| 235 | Uses: stands in builtin_pool. | Not counted. |
| 236 | Uses: is the literal of any site, also in a definition that nobody calls. | Only of called ones. |
| 237 | Uses: is inside such a value, at any depth. | Only one deep. |
| 238 | A used none of the pool contains an empty tuple, which is thereby used. | Its label isn't taken. |
| 239 | Neither a pattern nor a written case is a use. | They are. |
| 240 | The payload of ["builtin","none"] is the empty tuple by its name in this start. | Always the builtin one. |
| 241 | A comparison takes its payload from the same empty tuple. | A new one, or the builtin name. |
| 242 | The k-th value formed is ["formed",k]. | From 0; or numbered per activation. |
| 243 | shl.zero forms: its 0 is a formed one. | The standing zero. |
| 244 | length.tuple forms a number, compare a case. | Not counted. |
| 245 | divmod: quotient, remainder, tuple in this order of names. | Tuple first. |
| 246 | A wrong kind forms nothing and hands on the none. | Takes a number. |
| 247 | An event that doesn't commit takes no number. | The number is lost. |
| 248 | There is no look-up of equal contents. | Equal contents get the older name. |
| 249 | In ⟨0, x⟩ the first slot is the standing zero also if the pool has none. | A formed zero. |
| 250 | `canonical_zero` depends on the pool alone. | On use; or appears after a division by zero. |
| 251 | A wrong kind hands on the none as a paid value, not as a bare none. | origin in place of paid_event. |

## E4-d

| No | Sentence | Misreading |
|---|---|---|
| 252 | The screen covers both operands of the seven. | Only add, sub and compare; or the left alone. |
| 253 | ... or a let whose body ... is one. | Only an analysis written there directly. |
| 254 | Screen: exit 2 and no line, last. | Before the grounds. |
| 255 | In a reached definition with a root every site is live, also in a branch that no run takes. | Only taken branches. |
| 256 | A definition not reached isn't screened. | All definitions. |
| 257 | With rules, bodies are live up to and with the first rule whose patterns are all variables. | All of them; or without that rule. |
| 258 | ... no two of them alike. | A repetition is a ground, so this never shows. |
| 259 | A division needs no zero in the pool and adds no ground. | A ground. |

## E3-d, grounds as they hold for a4-pair

| No | Sentence | Misreading |
|---|---|---|
| 260 | One ground gives a report and exit 0. | Exit 2. |
| 261 | Several grounds give exit 2 and no line. | The first is reported. |
| 262 | The selection is judged for linked-exact alone. | For both. |
| 263 | option/2 declared twice gives three grounds. | Two. |
| 264 | Locus and extras of each of the grounds. | Members left out or added. |
| 265 | A range fault is counted for each path. | For each label. |
| 266 | A repeated branch number is checked against the count again. | Not. |
| 267 | missing-operation-row doesn't exist for a4-pair. | It is reported. |

## E4-e

| No | Sentence | Misreading |
|---|---|---|
| 268 | `before-quote`: fragments [], phase HostStop, requested, deficits, attempted_debit null. | requested as a pair. |
| 269 | `before-quote`: no `primitive`; pending_loops and pending_primitives are there. | Left out if empty; pending_construction too. |
| 270 | `before-quote`: no scheduled_stage. | "before_quote". |
| 271 | `hold`: after FullHold, HostStop, Release of the full pair. | Release of the WorkHold. |
| 272 | `hold`: no number is taken, the pair is not paid. | Paid. |
| 273 | `hold`: E3's exception: the route of add and sub stays. | `unreached`, or also for the seven. |
| 274 | `commit`: the whole paid event with stop beside commit; names are taken. | Phase HostStop. |
| 275 | `commit`: the run ends here, also if this was its last event. | It returns a result. |
| 276 | `commit`: ... or a call that no rule fits. | A rule-selection or failure is written. |
| 277 | If the event is refused before the chosen `hold` or `commit`, the refusal ends the run. | HostStop is written. |
| 278 | A stop before the quote comes before every refusal, the certified one too. | The refusal wins. |
| 279 | A visit that never comes has none. | A document error. |
| 280 | A schedule at an unknown site, at one without an event, a visit 0: document errors. | Grounds; or no effect. |
| 281 | The entry can be chosen by [entry definition, "entry", 1]. | Refused. |
| 282 | After the line come the subject-cut lines, then the projection. | The other order. |
| 283 | subject-cuts innermost first. | Outermost first. |
| 284 | An analysis whose subject was supplied by the very Commit is among them. | It is selected first. |
| 285 | Only the rule-selection line of a call refused for work stands before them. | After them; or missing. |
| 286 | A call interrupted has no rule-selection line, not even after its Commit. | It has. |
| 287 | In the projection the stop has only the cause or only the axis. | Both; or the visit. |
| 288 | The projection of an interruption has the cause as written. | A fixed word. |
| 289 | Exit 0 for every run that shows a result, an unmatched call, a refusal or an interruption. | Exit 1 for a refusal. |

## MEMBERS, the line of an event

| No | Sentence | Misreading |
|---|---|---|
| 290 | Sort the members by the bytes of their names: capitals first. | Alphabetical without case. |
| 291 | Sort map members (choices, head_coverage) by bytes. | By UTF-16 units or in written order. |
| 292 | In a text only `"` and `\` get a backslash. | Characters above 0x7F, or 0x7F, are written as \u. |
| 293 | `binary_digits`: the highest first. | The lowest first. |
| 294 | `activation` null for the entry's own line. | 1. |
| 295 | `paid_event.activation` of the entry is 1. | null. |
| 296 | `activation` of a call's line is the caller's. | The callee's. |
| 297 | `balances_before`: after its operands. | Before them. |
| 298 | `committed_pair` sums all debits, with this one. | Without. |
| 299 | `latest_debit`: else the debit of the last commit before. | [0,0] or null at a refusal. |
| 300 | `latest_debit` [0,0] if there is none. | null. |
| 301 | `holds_reached`: [w,0] then [w,c]. | Only the last. |
| 302 | `holds_released` the pair of the Release. | [] at a refusal for construction. |
| 303 | `holds_consumed`. | Also at a stop. |
| 304 | `pending_arguments`: the outermost first. | The innermost first. |
| 305 | `pending_arguments`: a call leaves the list when its own event is reached. | It stays while the body runs. |
| 306 | What was pending around the call stays there. | It is emptied in the body. |
| 307 | An open analysis or let has no item. | It has. |
| 308 | `pending_primitives` has the operations, length and get. | Without length and get. |
| 309 | `position` in a pending item tells the two places of the same site apart. | The first place found by name. |
| 310 | `child`: the written child, also while an event inside it runs. | The running site. |
| 311 | `contribution_reads` for each completed child. | Missing. |
| 312 | `settled`. | Lacks the release. |
| 313 | `visit`: how often this site has been reached in the run, this time included. | Per activation. |
| 314 | visit: the inner event of a site reached again inside its operands has the lower number. | Counted when the evaluation of the site begins. |
| 315 | `selection` in start_context under both observers. | Only for linked-exact. |
| 316 | `choices`: option 2, order 3, truth 2 and the declared. | Only the declared. |
| 317 | `grant` the object of the document, sorted. | As written. |
| 318 | head_coverage: all-variable-head if *some* head has only variables. | If the first or all have. |
| 319 | A head without patterns counts as one that has only variables. | Unestablished. |
| 320 | head_coverage has each definition with rules. | Only the called ones. |
| 321 | possible_effects: if any coverage is unestablished. | Always for rules. |
| 322 | literal: `literal` is the label as written. | The name. |
| 323 | let: `bound_at_prefix` is the commits when the let was extended. | When it was read. |
| 324 | branch: `bound_at_prefix` is the commits when the branch was chosen. | At the analysis' start. |
| 325 | branch: `binder` counts positions, not the numbers of the alternatives. | Named by the alternative. |
| 326 | rule: `argument_origin` also if the variable stands for a value inside it. | Only at depth 0. |
| 327 | rule: `argument_paid_event` of a bare none as in prepayment. | Missing. |
| 328 | rule: `bound_at_prefix` includes the call's commit. | Without it. |
| 329 | call: `formals` also for a definition with rules. | []. |
| 330 | call: `child_sites` without the definition. | Full sites. |
| 331 | bare: a let whose body is bare is bare. | Paid by the initializer. |
| 332 | bare: an analysis whose chosen body is bare keeps the inner origin. | Its own origin. |
| 333 | A call pays, so its result never is bare. | The origin goes through. |
| 334 | A value read through a local isn't bare. | It is. |
| 335 | operand: for a call the call's own Commit; for a let the body's; for an analysis the chosen body's. | The body's Commit for a call. |
| 336 | prepayment: a bare none has both origin and paid_event. | origin alone. |
| 337 | completed of pending_arguments: a bare none has origin alone. | Both. |
| 338 | paid_event of a bare none: the payment of the subject of its analysis, and so on. | Of the last commit. |
| 339 | paid_event of a bare none out of a let: that of the subject, not the initializer. | The initializer. |

## MEMBERS, fragments

| No | Sentence | Misreading |
|---|---|---|
| 340 | e4_price: K only for the two divisions. | Also for zero. |
| 341 | e4_price: `alpha`. | a+b+1. |
| 342 | e4_price: divisor_classification for each natural division. | Only for funded. |
| 343 | e4_price: divisor_classification.method `validated-width` if b ≥ 2, `zero-mark` if b = 1. | validated-width for every positive one. |
| 344 | e4_price: route `shr.natural` without near or far. | With. |
| 345 | e4_price of wrong kinds: route is the row's name. | `wrong-kind`. |
| 346 | wrong price: contributions h of both. | Kinds. |
| 347 | header_size only for shr far. | Also for divmod.short. |
| 348 | old_price: `work`. | Missing. |
| 349 | WorkCheck refused for a row that isn't sized: affordable alone. | width_evidence, size_pass. |
| 350 | PairCheck: construction_affordable by itself, also when the work fails. | false or left out when the work fails. |
| 351 | size_pass "unreached" in the refused WorkCheck, shr far included. | Left out for far. |
| 352 | WorkHold: unreserved [W−w, C]. | [W, C]. |
| 353 | ConstructionCheck: deficit. | c. |
| 354 | FullHold: replaces only if there was a WorkHold. | Always. |
| 355 | PositionCheck: accesses one item if j ≥ 1 and bits(i) ≤ bits(j). | Only if in range. |
| 356 | PositionCheck.in_range: i < j. | ≤. |
| 357 | Release: [w,0] after ConstructionCheck. | [w,c]. |
| 358 | symbolic_deficit.expression with E of the operation. | One text for all, or `<<` escaped. |
| 359 | symbolic_deficit.price_row for add and sub is `add`, `sub`. | The row's name. |
| 360 | symbolic_deficit.operands both, also if equal. | Once. |
| 361 | symbolic_deficit.visit. | 1. |
| 362 | SizePass.widths for funded: bits(q), bits(r). | K, b. |
| 363 | Stage of a short division: widths 1 and a. | Left out. |
| 364 | Stage length.tuple: accesses [], result_source, route tuple. | Left out. |
| 365 | Stage length.tuple: width bits(j). | 1. |
| 366 | Stage get: route in-range, out-of-range, wrong-kind. | get.inside. |
| 367 | Stage get.inside: one slot access. | Left out. |
| 368 | Stage compare: alternative 0, 1, 2 for less, equal, greater. | Another order. |
| 369 | Stage compare: order_witness, method width/digits. | digits always. |
| 370 | Stage wrong kind of the seven: construction 0 and reference. | Also result_source. |
| 371 | Stage divmod.zero: slot_origins two. | Missing; obtained-dividend. |
| 372 | Stage divmod: natural_stages quotient, then remainder. | Remainder first. |
| 373 | Commit: publication without phase; a phase inside accesses stays. | Removed there too. |
| 374 | bindings: one for each parameter, bound_by_commit this commit. | The one before. |
| 375 | primitive: not for length and get. | Also there. |
| 376 | primitive.route of the seven the row's name; for shr without far. | natural-mul. |
| 377 | primitive.position_check left out for a committed compare of two numbers. | Always there. |
| 378 | primitive.position_check is there for a compare that doesn't commit. | Left out. |
| 379 | primitive.result_source kinds of the seven. | constructed-bits for shifts... |
| 380 | terminal.stop refused: limiting_scope, phase, axis. | Without. |
| 381 | terminal.stop interrupted: committed_pair, committed_prefix, with this one after commit. | Without this one. |
| 382 | terminal.stop interrupted: outstanding_at_stop [w,c] at hold, else [0,0]. | [0,0] always; or the pair after commit. |

## MEMBERS, the lines between

| No | Sentence | Misreading |
|---|---|---|
| 383 | rule-selection: activation is the caller's. | The callee's. |
| 384 | analysis-enter before the subject. | After it. |
| 385 | analysis-enter: visit of the analysis, counted when it begins. | When it is selected. |
| 386 | subject_prefix_before: commits when the analysis was entered, in all three lines. | When the subject is there. |
| 387 | analysis-select: accesses, the second only if a branch is chosen. | Also for the else. |
| 388 | analysis-select: kind else, branch, Q-CaseNone. | Q-CaseNone although there is an else. |
| 389 | Choice of the subject is compared by its name (and count); a number or tuple is no case. | By the alternative alone. |
| 390 | let-extension after the initializer, before the body. | Missing for a bare none. |
| 391 | let-extension: initializer_origin for a bare none. | paid_event. |
| 392 | rule-selection: before the body, right after the call's line. | After the body. |
| 393 | rule-selection refused: phase WorkCheck, selection unreached, no rejected. | Empty rejected. |
| 394 | rejected: rules tried before, in order, with discarded bindings. | Without the bindings. |
| 395 | failing_position: from 1. | From 0. |
| 396 | failure.payload_depth: that of the last access; one more for non-empty-payload. | The pattern's depth. |
| 397 | expected and observed only for different-tag. | Always. |
| 398 | reason non-case for a number or a tuple. | different-tag. |
| 399 | match_access: a constructor reads header, then payload reference, then without child the payload's header. | The payload isn't read. |
| 400 | Substitution of nested variables: payload_depth k. | 0. |
| 401 | failure of an unmatched call: argument_references. | Values. |
| 402 | available and committed_prefix of rule-selection after the call's commit. | Before it. |

## MEMBERS, projection

| No | Sentence | Misreading |
|---|---|---|
| 403 | A number is a JSON number only if it is the whole result or a whole argument. | Always a text. |
| 404 | A tuple is ⟨…⟩, a case choice.number(payload). | Brackets of another kind; spaces. |
| 405 | `available`, `selected_debit` only for linked-exact. | For both. |
| 406 | `available`: right after the selected event's Commit; else at the end. | At the end always. |
| 407 | selected_debit [0,0] if it never committed. | null. |
| 408 | A selected site without a commit (never reached) is no error. | An error. |
| 409 | private_projection_accesses: read twice if met twice. | Once. |
| 410 | private_projection_accesses: a slot, then at once everything of that child. | All slots first. |
| 411 | private_projection_accesses for a failure: failure_argument from 1. | Missing. |
| 412 | ... for a stop []. | The result so far. |
| 413 | failure: payload.arguments each as a result is shown. | All texts. |
| 414 | An unmatched call has no subject-cut lines. | It has. |
| 415 | An unmatched call skips the enclosing operations. | They go on. |
| 416 | pre-entry line: report members, detail equals cause. | Without detail. |

## DIVISION

| No | Sentence | Misreading |
|---|---|---|
| 417 | γ counts all steps whatever the digits are. | The add-back only if the sign is 1. |
| 418 | (iii) counts b actions also if nothing is added. | 0. |
| 419 | γ = KB + 2K + 3B + 1. | K = bits(q). |
| 420 | bits(q) is noted at the first 1 or at k = 0. | 0 for q = 0. |
| 421 | r = 0 has width 1. | 0. |
| 422 | The size pass is done when the event is refused for construction; its widths stand there. | No widths. |
| 423 | p = bits(2(a+b+2)). | bits(2(a+b)+2) (differs only at one step of growth). |
| 424 | A build may divide by words, but the request must be that of E4. | The price goes by words. |

## E4-e and E4-f, limits and breaking off

| No | Sentence | Misreading |
|---|---|---|
| 425 | These limits are no rule of the edition; a run that meets one is incomplete. | Told as a refusal. |
| 426 | It writes neither the line that it can't make nor any later one. | A projection is written. |
| 427 | Its exit isn't 0; a build that can choose takes neither 0 nor 2. | Exit 0 or 2. |
| 428 | Exit 2 is a refusal only if a line on standard error begins with one of four words. | Any exit 2 is. |
| 429 | What stands there: at the beginning of a line, compared by bytes. | Anywhere in the text; without case. |
| 430 | What it has written must be the beginning of the expected record. | Not looked at. |
| 431 | A limit on the length of a result comes after every refusal and after a stop before the quote or at `hold`. | Before the quote, or when the price is formed. |
| 432 | ... and before a stop at its `commit`. | After it. |
| 433 | Two limits of a compiled program can be told in the record: `stack guard`, `memory guard`. | Only outside. |
| 434 | ... in the form of a stop at `hold`, but with "unreached" as route also for add and sub. | The route stays. |
| 435 | Such a run is incomplete whatever its exit. | A match. |
| 436 | Of such a run the lines before the stop must be the beginning, and the stop exactly such a stop. | The stop line isn't judged. |
| 437 | A stop ordered by the schedule with that cause is judged as the ordered stop. | By its cause as the build's. |
| 438 | No room for the workspace: the hold is released and the run is incomplete. | Refused for construction. |
| 439 | It can come before a refusal for construction and before a stop at `hold`. | It comes after. |
| 440 | The bound on open calls is met only at a call, after its refusal and after a stop ordered before its quote or at `hold`, before its Commit. | Before the refusal; after the Commit. |
| 441 | `memory guard` doesn't come before a stop ordered at `hold` of the same event. | It does. |
| 442 | A call handed over: the depth isn't tested. | Tested. |
| 443 | The first frame hands nothing over: a call in the list is an ordinary call there. | It is handed over. |
| 444 | Its manifest lists the places chosen, also if empty. | Missing. |
| 445 | All checks of the moves come before the first move. | An argument is overwritten before it is read (swap). |
| 446 | A build that lacks some of the 42 rows doesn't start such a program; no line, neither 0 nor 2. | Exit 2, or it starts. |

## Added later: what the blind changes of generic.py found and I had overlooked

| No | Sentence | Misreading |
|---|---|---|
| 447 | A value of another form than the one that the edition names is a document error (E3-a, kept). | A list with one item too many is taken, and the item is overlooked. |
| 448 | ... of another kind. | A number where a text is due, or a text where a number is due, is taken. |
| 449 | For each root path a missing declaration or an unequal count gives a ground (E3-d, kept). | The count isn't compared, or not at every kind of root. |
| 450 | A name with no unique resolution gives no missing-name or count fault. | It counts as undeclared, or its first count is used. |
| 451 | The admitted none is option.0(⟨⟩). | Any option.0 of the pool is taken for it. |
| 452 | A number out of range covers nothing. | A number just at the count covers. |
| 453 | A value of another kind (E3-a, kept), at the places that 448 leaves; the digits of a number are 0 and 1; a label stands in the pool. | A text is taken for a list of its letters, a text for a number, a missing label is seen only when read. |
