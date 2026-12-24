# What the compiler and its C runtime need for integers

**No part of the compiler was built or run: NOT RUN.** This is a reading of the tree "main + the patches of edition 4" against [PAGE.md](PAGE.md). It is no patch and no approval.

- **Labels.** The columns "place" and "now" are SOURCE: I read the lines. "Needs", "risk" and what would go wrong are INFERENCE. Every number of lines and every order of work is PROPOSED.
- **Paths** are under `compiler/m2/`. `R/` = `runtime/`, `M/` = `machine/`, `I/` = `integration/`, `D/` = `development/`.
- **Lines** are added or changed lines, with the comments that this code usually has.
- **Linux** column: **unit** = the C file alone, with gcc and a small driver; **image** = a whole program built with gcc and the stand-ins `editions/E3/tests/linux/{windows,io}.h`; **py** = Python only; **no** = needs the pinned Windows compiler or the launcher.

## 1. Result

| Group | Edition 4 (counted) | Integers | Risk |
|---|---|---|---|
| A. C runtime and child | 1,070 | **610–1,050** | high |
| B. Emitter, document, subject record | 105 | **65–135** | medium |
| C. Gate: receiver, resolver, verifier, with tests | 298 | **310–535** | medium |
| D. Stream comparers, table of names | 149 | **90–180** | medium |
| E. Planner `plan_runs.py` | 194 | **120–230** | high |
| F. Test tools and their rows | 642 | **490–770** | medium |
| **Total** | **2,458** | **about 1,700–2,900** | |

Edition 4 is the sum of the added lines of patches 2 to 7 and 9. Not in the table: 139 lines of patch 5 for deep calls (its tool `a1_deep.py`, its rows and `a1_frames.py`; integers need none), and the page with its test set (about 1,760 lines of page and descriptor, about 3,750 of set). If the trial becomes an edition, that part comes again and is larger than the compiler's.

**Three findings**
1. **The value fits.** `kind` is an unsigned char with three values in use (`R/a1.h:34`, `R/a1.h:39`), and the digits are already a magnitude. A fourth value `A1_NEGATIVE` needs no new field. That matters: a block has 88 bytes on a 64-bit machine, and `R/a1_case.h:39` asserts 88 + 4 ≤ 92. **A new field of a word breaks the build.** One padding byte is free, behind `kind`. (88 with gcc, 64 bits, on a copy of that one declaration.)
2. **Old operations pay right without a change.** They all test `kind != A1_NATURAL`, so a negative takes the wrong-kind path at the right price. **The printers don't.** They end in an `else`, and there a negative silently becomes a natural, a case or a tuple.
3. **The biggest risk is `idivmod.funded-negative`**: new arithmetic in both passes, in words where the page counts digits, plus a fourth digit range in an array that has room for three.

## 2. A · C runtime

### A1. The value, the document, the constants

| Place | Now | Integers need | Lines | Risk | Linux |
|---|---|---|---|---|---|
| `R/a1.h:34` | natural, tuple, case | a fourth kind, and a test "is a number" | 3–6 | low | image |
| `R/a1.h:112`–`R/a1.h:124` | operations; `A4_ROW` is the range MUL..XOR | seven more **before** TUPLE, since `<TUPLE` and `>TUPLE` are asked elsewhere; two of them unary | 8–14 | medium: the order carries meaning | image |
| `R/a1.h:131`–`R/a1.h:151` | routes, compared with `>=` (`A1_HEADERS`, `A1_PAIRED`) | a route for undefined. A new route at the wrong place changes others in silence | 4–8 | medium | image |
| `R/a1.h:27`, `R/a1_runtime.c:397` | three built-in choices come first | four, only in this profile, since `a4-pair` may declare an `undefined` of its own | 3–8 | medium | image |
| `R/a1.h:250`, `R/a1_runtime.c:651`–`675` | finds or makes the empty tuple and none | the same for undefined.0(⟨⟩), in every start: number of its choice, one block more, freed at close by the pool | 15–28 | medium: the counts of blocks move in every test | image |
| `I/child.c:443`–`467` | tuple, natural, case | `["negative",n]` and `["negative",w,s]`: after the first number a `]` or a comma decides. Magnitude 0 refused in both. Unknown under older flags | 18–32 | medium | image |
| `R/m1_runtime.h:23`–`32` | the entry of the pool | a mark for the sign | 1–3 | low | image |
| `R/a1_runtime.c:322`, `R/a1_runtime.c:362`–`378` | `is_natural`; reads the digits | read a negative the same way; it never sets `zero` | 5–10 | low | image |
| `R/a1_runtime.c:326`–`353` | hash, equal content | **compare the sign too.** Else 5 and −5 are "two entries hold one value". The two spellings of −5 must be one value. The hash may stay | 3–8 | **high**: easy to miss | image |
| `R/a1_runtime.c:476`, `R/a1_runtime.c:495` | kind and name of a pool block | the third kind of entry. The name is the label | 3–6 | low | image |

`["canonical","natural-zero"]` (`R/a1_runtime.c:379`) and the standing zero (`R/a1_runtime.c:679`) need nothing: zero is a natural, and `idivmod` by 0 forms no pair.

### A2. The operations

| Place | Now | Integers need | Lines | Risk | Linux |
|---|---|---|---|---|---|
| `R/a1_runtime.c:1556`–`1566` | the switch to each operation | the seven | 2–4 | low | image |
| `R/a1_runtime.c:1790`–`1800` | `children`: every `A4_ROW` has 2 | 1 for `ineg` and `iabs` | 2–4 | medium | image |
| `R/a1_runtime.c:1896`, `R/a1_runtime.c:1905` | edition must be 4; at least three choices | the trial's number | 2–4 | low | image |
| `R/a4_event.h:239`–`275` `reckon` | reads `args[0]` and `args[1]`, asks for two naturals | one or two operands. Sign of the second turned for `isub`. Wrong kind before undefined | 35–60 | **high**: `args[1]` of a unary operation is a read outside the array | image |
| `R/a4_event.h:204`–`236` `stage` | `q->c` known means a short division (`R/a4_event.h:208`) | `ineg` and `iabs` also know c. Kind of the result: a computed 0 is a natural | 25–45 | **high** | image |
| `R/a4_event.h:184`–`200` `part_room` | quotient, remainder, pair | kind of the quotient. Order and names as they are | 3–6 | low | image |
| `R/a1_runtime.c:1285`–`1295` `retain_none` | hands on none for α + 1 work | the same with undefined: **the same price**, another box, another route | 6–12 | low | image |
| `R/a4_nat.c:45`–`109` `a4_price` | rows with R, T, γ, S and guards | eleven rows, their sets S, and a proof that no sum wraps | 80–130 | medium | unit |
| `R/a4_nat.h` whole | the contract with ranges and limits | the same for the new functions | 45–75 | low | unit |
| `R/a1_order.h:43`–`98` | price and run of `compare` | `icompare`: unlike signs by header; between negatives the answer is turned round | 25–45 | medium | image |

### A3. Arithmetic on words

| Row | Can be reused | New | Lines | Risk | Linux |
|---|---|---|---|---|---|
| `.sum` | `nat_add` (`R/a1_nat.c:78`), `nat_size_add` (`R/a1_nat.c:69`) | nothing but the sign | 2–5 | low | unit |
| `.difference` | the word loop of `nat_sub_floor` (`R/a1_nat.c:92`) | the difference of magnitudes: which is larger, its width, its digits. `nat_size_sub` gives only max(x−y,0) and is no help | 35–60 | medium | unit |
| `imul` | `nat_size_mul`, `nat_mul` (`R/a4_nat.c:141`, `R/a4_nat.c:152`) | nothing but the sign | 2–4 | low | unit |
| `idivmod.short` | row `A4_SHORT` (`R/a4_nat.c:363`) | nothing | 1–3 | low | unit |
| `idivmod.short-negative` | the difference above | ranges `complement`; q is 1 or −1 | 20–35 | medium | unit |
| `idivmod.funded` | `divide` (`R/a4_nat.c:291`) | nothing but the sign of q | 1–3 | low | unit |
| `idivmod.funded-negative` | `divide` | Q+1 and \|y\|−s, below | 80–135 | **high** | unit |
| `ineg`, `iabs` | the copy at `R/a4_nat.c:365` | the range `copy`, lowest first | 8–15 | low | unit |

Sum of this table: 149–260. What makes `funded-negative` hard:
- `divide` leaves the remainder **moved up by k digits** in the scratch (`R/a4_nat.c:341`–`342`). The complement must take the digits back first, word by word, also in the size pass, which may store nothing.
- **Q+1 is one digit longer only if all digits of Q are 1.** In words: the top word is 2^n−1 and each word below it is full. Then the quotient may need one word more than `divide` writes, for which `if (z && j<z->count)` (`R/a4_nat.c:337`) says nothing.
- The range `subtract` stands if |x| ≥ |y|, so if **Q** ≠ 0. The final q is never 0 here. `R/a4_nat.c:354` asks the final number.
- With a = b and |x| < |y|: Q = 0, s = |x|, q = ±1.

### A4. Printers

| Place | Now | Integers need | Lines | Risk | Linux |
|---|---|---|---|---|---|
| `R/a1_records.c:349` | natural, tuple, **else case** | `negative`, and `width` at line 351 | 2–4 | **high**: reached by old operations | image |
| `R/a1_analysis.h:9` | **else natural** | `{"kind":"negative"}` | 1–2 | **high** | image |
| `R/a1_records.c:979`, `R/a1_records.c:991` | everything but a natural is opened as a tuple | a negative is a leaf. Else −5 prints as `⟨⟩` | 3–6 | **high** | image |
| `R/a1_records.c:930` | access `natural-payload` | `negative-payload`. The bound of 87 bytes at line 945 stays, since the word is longer | 2–4 | low | image |
| `R/a1_records.c:1036` | quotes for all but a natural | none for a negative | 1–2 | medium | image |
| `R/a1_records.c:70` | a natural in decimal | a minus sign in front | 4–8 | low | image |
| `R/a1_records.c:134`–`145` | names of the operations, by number | seven more, in the order of the enum | 1–3 | low | image |
| `R/a1.h:325` | **room for three ranges in a pass** | four: dividend, compare, subtract, complement. `range` (`R/a4_event.h:8`) has no check | 1–2 | **high**: writes past the array | unit, image |
| `R/a4_event.h:21` | names of the sweeps | `complement` | 1–2 | low | image |
| `R/a4_event.h:32`–`55` | row name, `e4_price` | `integer_price` with its four member lists; e->y missing for unary | 35–55 | medium | image |
| `R/a4_event.h:87`–`97` | expression, both operands | `left+right`, `left-right`, … | 8–14 | low | image |
| `R/a4_event.h:114`–`149` | the pair, `natural_stages`, `primitive` | `integer_stages`, `integer`, the result words | 35–55 | medium | image |
| `R/a1_records.c:460`–`475` | binary digits, `natural`, only for route ARITHMETIC | `integer`; also for `ineg` and `iabs`, whose route is a paired one | 6–12 | medium | image |
| `R/a1_order.h:17`–`39` | witness `width` or `digits`; `natural-compare` | witness `sign`, also at equal widths; row names | 10–18 | medium | image |

`R/a1_records.c:326` writes `"kind":"natural"` as a fixed word. It is reached only for two naturals and may stay.

### A5. What needs nothing

| Place | Why |
|---|---|
| `R/a1_rules.h:24`, `R/a1_analysis.h:138` | they ask for a case, so a negative is no case |
| `R/a1_runtime.c:1308`, `R/a1_runtime.c:1481`, `R/a1_runtime.c:1503`, `R/a1_order.h:72`, `R/a4_event.h:250` | they ask for a natural or a tuple; h of a negative is its width |
| `R/a1_runtime.c:1175`–`1180`, `R/a1_runtime.c:1533`–`1550` | three values in one commit, and giving them back, exist. A negative has no slots, so its release is that of a natural |
| `R/a1_records.c:221`–`226` | a waiting operation is found by `>=ADD` |
| `M/a1_bundle.py:37`–`42`, `D/a1_frames.py` | only the frames of printed functions are counted. The C functions below them use the fixed margin of 1 MiB. The event grows by less than 100 bytes |
| limits (`R/a4_event.h:6`, `R/a4_event.h:254`–`258`) | they go by widths. A minus sign is one byte in a decimal text |
| `compiler/src/*.ml`, `compiler/*.md` | milestone B, another language level with its own numbers. Edition 4 didn't touch it |

Sum of group A: A1 63–123, A2 225–385, A3 149–260, A4 110–187, and 60–100 for the flags `#ifdef` that keep the object code of older images as it is. **610–1,050.**

## 3. B · Emitter, document, subject record

| Place | Now | Integers need | Lines | Risk | Linux |
|---|---|---|---|---|---|
| `M/a2_subject.py:12`–`18` | profile → edition; the names of a prim | the profile, and the seven, two of them unary | 5–9 | low | py |
| `M/a2_subject.py:130`, `M/choices.py:106`, `M/calls.py:361` | a prim has **two** operands | one for `ineg` and `iabs`, in all three | 6–12 | medium | py |
| `M/calls.py:21`–`22` | arity 2 for each of the seven of E4 | 1 or 2 | 2–4 | low | py |
| `M/calls.py:389`, `M/calls.py:402`, `M/arms.py:44`, `M/a2_export.py:19`, `M/a2_export.py:110` | tables of operations | the seven. `arms.py` is what refuses an analysis as an operand | 5–9 | medium | py |
| `M/choices.py:33`, `M/choices.py:280`–`305` | `BUILT_IN` for every profile | four in this profile only. `Names` is made at four places without a profile (`M/calls.py:1367`, `M/calls.py:1432`, `M/choices.py:381`, `M/choices.py:388`) | 14–28 | **high**: a fixed fourth name changes E3 and E4 | py |
| `M/a2_subject.py:162`–`174`, `M/a2_export.py:132`–`139` | pool entry → `natural`, `binary`, case | a spelling for a negative in the record, in both writers, and a version `P2-4`. PAGE.md has none: **open** | 12–25 | medium | py |
| `M/a2_subject.py:200`–`207`, `M/a1_emit.py:20`–`21`, `M/choices.py:153`, `M/calls.py:1426` | E4 by its name | "E4 or later", and one more flag for C | 6–12 | medium | py |
| `M/calls.py:1404` | prints the edition's name without its first letter as a number | a name like `E5`. A name like `trial` gives C that doesn't compile. `M/calls.py:1504` does the same | 1–3 | low | py, image |
| `M/a1_emit.py:92`–`98` | each profile has a folder with descriptor, digest and page | the trial has no descriptor. Without one no image can be emitted | 3–15 | medium: **a decision** | py |
| `M/a1_bundle.py:8`–`11`, `M/a1_bundle.py:27` | header lists; **one** file behind a unit | new headers; a second file behind the same unit, or the code goes into `a4_nat.c` | 3–8 | low | py |
| `M/a1_emit.py:122` | a number is `0` or without a leading zero | nothing: `-5` is refused before any table sees it | 0 | low | py |
| `M/shared.py:58`–`64` | copies of a shared operand | nothing | 0 | low | py |

Sum: about 60–125, rounded up for imports and error words to **65–135**.

## 4. C · Gate

| Place | Now | Integers need | Lines | Risk | Linux |
|---|---|---|---|---|---|
| `I/p2_receive_e3.py:57`–`79` | entries of the pool | two spellings, magnitude 0 refused, no labels below | 8–15 | medium | py |
| `I/p2_receive_e3.py:90`–`113`, `I/p2_receive_e3.py:138` | one natural in two spellings | the same for negatives, apart from naturals | 8–14 | **high**: `["negative",5]` and `["negative",3,"101"]` have different heads and pass as two values | py |
| `I/p2_receive_e3.py:19`–`21`, `I/p2_receive_e3.py:285` | profiles, operations, built-in choices | the profile, the seven, `undefined` in this profile only | 6–12 | medium | py |
| `I/p2_receive_e3.py:240`–`247` | what is stored for the record | the negative | 2–4 | low | py |
| `I/p2_receive_e3.py:514` | `node[1] == node[2]` for each operation | **a unary one has no `node[2]`**: an IndexError in the gate | 2–4 | **high** | py |
| `I/p2_receive_e3.py:497` | what is an operand of a primitive | nothing beyond the list | 0 | low | py |
| `I/p2_resolve.py:98`–`100`, `I/p2_resolve.py:194` | versions; always two sides | `P2-4`; one or two | 6–12 | medium | py |
| `I/p2_verify.py:172`–`190` | entries of the record | the negative, tied to its version | 5–10 | medium | py |
| `I/p2_runs.py:24`–`28`, `I/p2_runs.py:63`–`67`, `I/p2_gate.py:29`, `I/p2_receive.py:23` | tables of suites and profiles | one more of each. Without a table of stored starts every run is withheld, as for E4 | 8–20 | low | py |
| tests: `I/p2_e4_test.py` whole (225 lines), and rows beside `I/p2_receive_e3_test.py:62`–`77` | the gate on E4 | the same for this profile, more for the pool | 260–440 | low | py |

Sum: **310–535.**

## 5. D · Comparers

| Place | Now | Integers need | Lines | Risk | Linux |
|---|---|---|---|---|---|
| `D/stream_compare.py:27`–`28` | profiles with analyses, with divisions | the profile in both | 1–2 | medium | py |
| `D/stream_compare.py:218`–`240` | counts the names of a division; knows `divmod` and `natural_stages` | `idivmod` and `integer_stages`. Undefined costs no construction and is no formation, which `D/stream_compare.py:205` gives by itself | 10–22 | medium: without it a right stream is a mismatch | py |
| `D/stream_compare_test.py`, its JSON | 97 lines for E4 | the same kind of rows and twins | 60–110 | low | py |
| `a1_compare.py:284`–`300` | the evaluator's refusals ↔ the image's words | rows for wrong negatives. The evaluator's words must exist first | 10–25 | medium | py |
| `D/profile_names.py:43` | finds names that are priced or end in `-pair` | the trial's name ends otherwise; it is found only if it has a line in `rows` | 1–5 | low | py, then image |
| `D/stream_reference.py:10` | digest of the evaluator's runner | the new digest | 1 | low | py |
| `compare.py:26` | reads `-0` as a value of its own | nothing: −5 is read as it is, and −0 can't occur | 0 | low | py |
| planted negatives, exit words | – | small additions | 7–15 | low | py |

Sum: **90–180.**

## 6. E · Planner, and F · Test tools with prices of their own

| Place | Now | Integers need | Lines | Risk | Linux |
|---|---|---|---|---|---|
| `D/plan_runs.py:101`–`113`, `D/plan_runs.py:119`, `D/plan_runs.py:129` | **a natural is a Python int** | a negative is an int too, so `naturals` is true for −5: `add` would pay as for 5, and `get` with −1 would take the last field. Each test needs `>= 0` | 10–20 | **high**: silent, since both sides ask the same `price` | py |
| `D/plan_runs.py:138`–`157` | prices of the seven | the new rows, floor or truncation spelled out: Python's `divmod` rounds down and is wrong for y < 0 | 45–80 | **high** | py |
| `D/plan_runs.py:47`–`59` | arity 2 for the seven, sharing | unary ones apart. `SHARING` only the binary ones | 5–10 | low | py |
| `D/plan_runs.py:162`–`178`, `D/plan_runs.py:1011`–`1033` | pool, choices, random programs | negatives in the pool, undefined, a site for `iabs` | 20–40 | medium | py |
| `D/plan_runs.py:940`–`974` | what the evaluator said, read once | the same for integers. It is the only outside source of a price here | 30–60 | medium | py, after the evaluator |
| `D/plan_runs.py:1421`, `D/plan_runs.py:1437`–`1452`, `D/plan_runs.py:1455` | counts of the random parts | new counts; E4's must stay, so a seed of its own | 10–20 | low | py |
| `D/a4_compared.py:24`–`66`, `D/a4_compared.json` | 113 + 96 lines: starts, twins, own count of blocks | the same for fourteen rows. `counts` adds the block of undefined in **every** start | 190–290 | medium | image |
| `D/a4_set.py`, `D/a4_set.json` | runs the set of the edition | the trial's set | 90–120 | low | image |
| `D/a4_ends.py`, its JSON | limits, 163 lines | a few ends of the new rows | 50–100 | medium | image |
| `D/a4_descriptor.py:16`–`77` | formulas against counting | the new rows and sets S, also with signs. Works without a descriptor on the tables of PAGE.md | 80–110 | low | py |
| `D/a1_differential.c` (42 lines) and its Python half | add and sub against Python | the new arithmetic against Python, all small numbers and all borders of 32 digits. E4's own arithmetic has nothing like it here | 80–150 | low | **unit** |

Sum: E **120–230**, F **490–770**.

**The descriptor.** `editions/E4/descriptor.json` is one line of 8,110 bytes with `rows`, `digit_ranges`, `widths.S`, `prerequisites` and `row_count` 41. Integers add 14 rows of numbers, undefined among them, and 7 wrong kinds. It needs a new sweep, a new header kind and rules for signs in `when`, which `a4_descriptor.py` must learn to read. The trial has none, so I count no lines.

## 7. Order of work

1. **Decide first:** the name and number of the edition behind the profile, the spelling of a negative in the subject record, a descriptor for the trial or an exemption, and whether undefined is made in every image.
2. The evaluator, with the test set. Without its streams every later test compares the compiler with itself.
3. `R/a4_nat.c` parts (A3, prices) with the differential test. All of it runs on Linux, and it holds the greatest risk.
4. `plan_runs.py`: values and prices, against the evaluator.
5. B: document, names, record. Then a profile that has only negatives in the pool and **old** operations. That tests all of A1, A4's printers and every wrong kind before an operation exists.
6. `iadd`, `isub`, `imul`; then `icompare`; then `ineg` and `iabs`, the first unary rows; `idivmod` last.
7. F, then D, then C. The gate can come last, since it withholds what it doesn't know.
8. On the PC: the two-step build, the reader of the assembly, the launcher, the old images' object code.

**What Linux can't show:** whether the pinned compiler's code for the new C passes the strict reader of the image; the frames and the stack bound; the launcher; that older images keep their object code. `D/a1_offer.py:698` asks for the pinned tools, so the image tests need a stand-in on Linux. The delivery of edition 4 says that it ran them so with gcc; I didn't repeat it.

## 8. What a careless person would miss

1. `R/a1.h:325`: three ranges, and a fourth is written past the end.
2. `R/a1_analysis.h:9` and `R/a1_records.c:349`: an analysis or an **old** operation on −5 prints "natural" or "case". No test of the seven new operations sees it.
3. `R/a1_records.c:991`: −5 in a result prints as an empty tuple.
4. `R/a1_runtime.c:344`: 5 and −5 together in one pool are refused.
5. `R/a4_event.h:244`, `I/p2_receive_e3.py:514`: a second operand that a unary operation doesn't have.
6. `R/a4_event.h:208`: "the price knows c" is taken for "it is a short division".
7. The result 0 of `iadd.difference`, `imul`, `ineg` and of a quotient must have the kind natural. A negative with magnitude 0 would print `-0` and pass every width check.
8. `icompare` at equal widths and unlike signs: `R/a1_order.h:27` would say `digits`.
9. The three built-in choices are written down in five places (`R/a1.h:27`, `R/a1_order.h:3`, `M/choices.py:33`, `M/calls.py:23`, `I/p2_receive_e3.py:21`). A program of `a4-pair` that declares `undefined` must still run.
10. `D/plan_runs.py:119`: a negative counts as a natural.
11. `R/a1_case.h:39`: no room for a field.
12. The parts of the page that no run of today reaches: the gate withholds one site at both operands (`I/p2_receive_e3.py:515`), so `isub` of x and x has no gated run.

## 9. The other design: integers as a kind apart from naturals

Integer 3 ≠ natural 3, and two conversions are priced operations.

| | Against PAGE.md | Lines |
|---|---|---|
| Kind of a result | **cheaper.** Always integer. No 0 that turns into a natural | −10 to −20 |
| Old operations, analysis, patterns | the same: one more kind, and the same `else` traps | 0 |
| Operands of the seven | cheaper in the code: both must have one kind. But a natural 3 in `iadd` is now a wrong kind, which programs meet all the time | −5 to +10 |
| Sign | **dearer.** The sign is no longer the kind. Either two kinds "integer ≥ 0" and "integer < 0", or a mark in the one free byte of the block. Every header and price must show it | +15 to +35 |
| Zero | **dearer.** A second zero: a name for it, or none, and a rule for −0. `["canonical","natural-zero"]` can't serve | +15 to +35 |
| Pool | dearer: integers ≥ 0 need spellings too, and 3 and integer 3 are two contents | +10 to +25 in C, child and gate |
| Two conversions | **dearer:** rows, prices, records, a kind of refusal for a negative going down, twins, planner | +120 to +220 |
| Tests | dearer: each operation with mixed kinds, each conversion, both zeros | +100 to +200 |
| **Sum** | | **+250 to +500, about 15–20 % more** |

It is dearer to run as well: an index or a length needs a conversion that pays and forms a value, where PAGE.md has a step for nothing. It is cheaper in one thing that counts: the kind of each result is known from the operation, before a digit is read. In PAGE.md it is known only after the size pass, and that is trap 7. For the compiler alone I would take PAGE.md's design.

## 10. Limits of this list

- The estimates rest on one yardstick, edition 4, and on reading. A factor of 1.5 either way for a single row would not surprise me; the totals are steadier.
- I counted patches 2 to 9 of the delivery of edition 4. A tenth patch was not in that folder, so its lines aren't counted. The places are those of the tree as it stands.
- Not read in full: `M/reader/production_assembly.py`, `M/launcher.py`, the E3 test runner, and the older development tools (`a1_kinds`, `a1_sparse`, `twins_anchors`). A search for the names of edition 4 found nothing in them that lists operations or kinds of values.
- Found on the way, not checked further: nothing in the tree tests `a4_nat.c` against big integers apart from whole programs. The driver of row F would close that gap for edition 4 too.
