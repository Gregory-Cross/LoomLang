# Review of 0379: one notation in several forms, tried with readers

**Verdict: PASS WITH NITS.** COMPACT and NESTED give back the same program for every program document of edition 3 that I tried, apart from very deep ones, which they refuse. The nits:
1. EXPLICIT refuses some valid documents (smallest: a site named `end`).
2. All three forms silently mend some malformed documents.
3. The COMPACT reader takes numbers that are no numerals.
4. The readers never saw half of the notation, so their tries say little about it.

What is reviewed: `notation.py` of the delivery (COMPACT and NESTED) and, for EXPLICIT, the `notation.py` of delivery 0374. The delivery has no EXPLICIT translator of its own. It binds the 0374 file by SHA-256 80ba7b12…, and I used that file with the same digest.

## What one can rely on, and for what
- SOURCE: COMPACT and NESTED are safe as another way to write the `program` member of a valid document: names, order of definitions, rules, arms and operands all come back. Only the order of sites inside a definition is not kept.
- The text is the program alone. Pool, declarations, grant, selection and schedule stay outside it.
- PRICE-CRIB.md states true prices for every priced row of E3-b (table below).
- INFERENCE: the reader trials show that one kind of model can follow the price crib in each form. They rank nothing.

## Is there and back the identity?
`roundtrip_drawn.py 1200`: 1200 own documents (2211 definitions by rules, 2513 analyses, 546 shared operands, patterns three constructors deep, strange names in about two thirds) and 400 of the shared drawing. Compared field by field with my own comparison, and by exit code and record bytes of the evaluator, half with each observer.

| Form | Program the same (of 1600) | Record the same | Not the same |
|---|---|---|---|
| COMPACT | 1600 | 1598 | 2: exit 2 both times, no record, the message names another of two faulty sites |
| NESTED | 1600 | 1598 | the same 2 |
| EXPLICIT | 967 | 967 of 967 | 633 refused at reading, none changed |

- The two message differences come from the order of sites. E3-d leaves open which of several faults is named. Smallest case in `two_errors.py`.
- With only plain names (300 own documents) all three forms gave 300 of 300.
- The check can fail: with a planted fault (operands of `sub` swapped in the COMPACT reader) it reported 54 of 240 own documents changed and 22 records different.

**Strange names** (`attack.py`, part 1: 58 names in 6 places, 348 cases). COMPACT and NESTED: 342 the same, and the same record wherever the evaluator takes the document (282 of 282). The other 6 are a lone surrogate, which is no UTF-8, and are refused. Empty, control bytes, quotes, backslash, newline, dots, brackets, digits, keywords, combining marks, U+2028 and a name of 100,000 letters all come back.

**EXPLICIT refuses valid documents.** The evaluator accepts these 20 cases and the 0374 reader refuses them: a name holding U+0085, U+2028 or U+2029 in any place (it splits the text into lines there), and a site named `end` or `rule`. Smallest:

    def d(p) root end
      end = literal one      <- read as the end of the definition

Changing `word()` alone (quote `end` and `rule`, escape the three characters) made 806 of 806 programs come back (`patched.py`). That file is not in this branch, so there is no patch for it.

**Shapes** (part 2): shared, unreachable, cyclic and missing sites, nested analyses, branch numbers out of order or written twice, number 10^60, empty tuple, empty rule list and rule without pattern: 15 of 15 the same in all forms. Names that read alike stay as written, and the evaluator then judges them.

**Depth** (part 5): a chain of 900 lets comes back, one of 1100 is refused by COMPACT and NESTED with a Python RecursionError. The evaluator runs 3000. EXPLICIT manages 3000. NESTED grows with the square of the depth: 900 lets take 2,454,908 bytes against 20,410 in COMPACT.

## Malformed documents and texts
The evaluator refuses each document below (exit 2). After the way there and back it is accepted and runs.

| Document fault | COMPACT, NESTED | EXPLICIT |
|---|---|---|
| constructor pattern with two subpatterns | second one dropped | dropped |
| extra member in a local, literal or call (memberships of a guarded program) | dropped | dropped |
| extra member in an arm | dropped | refused |
| definition with root and rules, or with `conditions`; extra member in a rule or in the program | dropped | dropped |
| in one tuple, `add` of three operands and then `add` of one | COMPACT regroups to add(b,c), add(a,e); NESTED refuses | refused |

REPORT.md says malformed schemas are outside its domain, so this contradicts no claim. It still matters: a translator that mends a wrong document hides the fault. The command line also takes a repeated JSON member and keeps the last one.

Texts (part 4): wrong mark, wrong operand count, site or definition written twice, missing `end` or bracket and leftover text are refused. Accepted without a word:
- COMPACT: `-1`, `1_0` (read as 10), `+1` and the Arabic digit one as numbers.
- All forms: `007` as 7. COMPACT and NESTED: `%61` as another spelling of `a`.
- NESTED: `!add(!lit(one),&u1)`, where `&u1` names a site that got its name by counting. One more unnamed site before it, and `&u1` means another expression.

## Costs that a text hides
1. **A shared operand.** `&id` has no `!`, yet it evaluates the whole expression again. With n additions, each using the one below twice:

| n | `!` in the text | paid events | paid W/C |
|---|---|---|---|
| 1 | 2 | 4 | 27/2 |
| 4 | 5 | 32 | 444/41 |
| 12 | 13 | 8192 | 127136/12273 |

   The pages say that each position pays, but not that everything below it does. Such programs are valid in edition 3.
2. **Amounts.** A mark says priced or not, never how much. In P1 the same `!sum:+` pays 24/1, 28/2, 56/9 or 440/101 for inputs 0, 2, 255 and 2^100, and 3/0 for a tuple.
3. **The entry** pays 1/0 without a mark. EXPLICIT has no marks at all.
4. **Hold and sizing.** An `add` that is one construction unit short holds its work, reads the digits, and then releases (Quote, WorkCheck, WorkHold, SizePass, ConstructionCheck, Release). It pays 0/0. Neither texts nor crib mention this.
5. Copying: nothing in a text or the crib speaks of it. A formation of content that already exists pays in full, as the crib says.

## Does the crib say the true prices?
`prices.py`: 13 naturals from 0 to 2^100 and 7 other values, all pairs. For each case it tries the exact grant, one work unit less, and one construction unit less. All agree.

| Crib line | Cases with exact grant | Result |
|---|---|---|
| add, sub, compare on naturals | 169 each | agrees |
| add, sub, compare of a wrong kind | 231 each | agrees |
| get inside / outside or wrong kind | 40 / 360 | agrees |
| length of a tuple / of anything else | 3 / 17 | agrees |
| tuple, make | 48, 20 | agrees |
| work-short add and sub: null and deficits | 169 each | agrees with E3-b |
| entry, read, literal, call 1/0; equal content pays again; B14 refusal, and none behind a call | single runs | agrees |

The check can fail: without the crib's `+2m` it reports 21 disagreements. Gaps, no false line:
- "can quote … (null)" leaves the rule open. True: null exactly when more than one width is possible.
- The widths of `sub` are missing, and so is that a call with no matching rule is paid 1/0 before the failure.

## Do the readers support the conclusions?
- **How many:** seven runs of one family of model: two per form, and one that chose its form (COMPACT) as the least liked. No person. The report says so.
- **Tasks:** ten, the same for all, on five programs and one planted fault. All need the crib and arithmetic, and none asks for a translation. Task 8 tells the reader that there is exactly one fault.
- **Score:** by the author, against answers fixed before: 69 full and 1 partial of 70. I read all seven answers and ran the scenarios (`readers.py`). Their results, sites and pairs are right.
- **The one partial is scored unevenly.** N2 lost it for doubting that null is required. The least-liked reader voices the same doubt ("not a justified claim of a unique mandated encoding") and got full marks. By one rule for all it is 70 or at most 68, not 69 (N1 and C2 also call the word "can" uncertain). The crib's "can" causes it, not a form.
- **What no reader saw:** a definition by rules, a shared `&`, a site without a name, `make`, an else arm or an escaped name. The count is 0 of each in all six programs. On P5 (12 definitions) the tasks touch only the first few sites of `check`.
- **Other conclusions fit as well.** Everybody at the ceiling fits "the forms are equal", "the tasks are too easy to tell" and "the crib does the work". Times of 33 to 57 s for a whole batch, two per form, separate nothing.
- **One complaint is about the listing, not the form.** Both EXPLICIT readers disliked the order of the sites. P5 was listed alphabetically (s0, s1, s10, s100 …) because the JSON was sorted. EXPLICIT allows any order. NESTED's length has a like cause: 16,620 of the 33,066 bytes of P5 are leading spaces.
- The report draws no winner, and that is right. Its lists of friction are what these readers wrote, and may be used as questions for a real trial, not as findings.

## Corrections
`corrections.patch` (`git apply --check` passes on the branch): a check before writing that refuses what the text would drop; numerals only in canonical form; no repeated JSON member; crib and two pages completed. The patched file wrote the same text and gave the same program back on 806 programs, and refused 10 of 10 bad documents and 5 of 5 bad numbers (`patched.py`). It leaves the depth limit. The digests in OUTPUT_BINDINGS.json need renewing. The readers' packets are evidence and stay unchanged.

## Inputs that belong into the tests
Site named `end` and `rule`; a name with U+2028; `%`; the empty pool label; pattern with two subpatterns; call with a fourth member; tuple of add(a,b,c) and add(e); `-1`, `1_0`, `007`; 1100 nested lets; twelve nested shared additions; two faulty sites in one definition.

## How to repeat
S as in the brief. Put the 0374 file at `$S/w-0379/old/notation0374.py` (`git show origin/dot/0374-a-text-that-becomes-a-program:dot-deliveries/2026-12-23-DOT-0374-A-TEXT-THAT-BECOMES-A-PROGRAM/notation.py`). Then `S=… python3 -B` with `roundtrip_drawn.py 1200` (54 s), `attack.py`, `prices.py`, `readers.py`, `two_errors.py`, or `patched.py <patched notation.py>`.

## NOT RUN
The author's scripts; the scan of 76 graphs (read only); compiled programs; other profiles than a3a-pair and a3b-pair; new readers; steps of the probe image; the outside pages named in SOURCES.md.

## For the language's designers
Take the graph as the program and treat every text as a view of it: two very different texts carried the same program without loss, so no choice of surface is forced by the semantics, and these trials give no reason to prefer one. Take the mark for priced and unpriced operations too, since it is cheap and the reader can check it, but do not let it stand for a price: it gives no amount, omits the entry, and hides most where it matters most, at a shared operand, where thirteen marks stand for 8192 payments. If sharing stays in the language, a text should show at the second use that everything below is paid again. Names should be written always, or be given by an editor, because a name got by counting changes its meaning when something is inserted before it. A reader of texts must refuse what it cannot carry instead of mending it, and one rule for quoting names should cover keywords and every line separator. Before choosing a surface, test what has not been shown to anybody yet: rules, sharing, constructors and names given by counting, with tasks that some readers fail.

Lessons: a way there and back tested only on good documents misses the faults that the translator mends; feed it documents that the evaluator refuses, and ask whether they are still refused afterwards.

New ideas: let a text print beside each `&` the number of priced sites below it, and let an editor print the paid pair of a chosen run beside each mark (PROPOSED).
