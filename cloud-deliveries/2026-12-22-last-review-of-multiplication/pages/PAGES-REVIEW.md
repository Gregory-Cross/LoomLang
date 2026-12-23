# Review of pages/CHANGED-SENTENCES.md, and of descriptor-rows.json

Repository at 724fd4f1. Page names without a folder are in `docs/spec/evaluator/`. SOURCE has a place, INFERENCE is worked out here, PROPOSED is new text. Text of the proposals was read as delivered. `cases/evaluate.py` was not opened.

## Answer to the question of item 5

**The list alone changes nothing. Written into the pages in place, it would change earlier rules.**
- No earlier *record or price* of E1 to E3 changes: nothing that runs reads these pages (SOURCE: a search of all tracked files; `compiler/check_pins.py` checks none of them).
- 25 of the 26 changes would alter what the page says of an earlier **trial** profile: b8-pair (1–17), b9-pair (18–23), b10-pair (24), b1-pair (25). For 18 the kept evidence itself would become wrong.
- Change 26 touches E1–E3's own sources: it stands inside the lines that the descriptors of **E2 and E3** cite.
- The advised line at the top of a page is worse than nothing: it shifts every cited line and says something false.

**Recommendation (PROPOSED).** Leave the pages byte for byte as they are. Keep the 26 changes and the missing ones below as a part of the E4 folder, and let EDITION.md say that it goes before a page. Then the answer to item 5 is a plain no.

## Errors

**P1. The scope sentence is not sufficient, and it is wrong.** (CHANGED-SENTENCES, "Scope")
- "For a4-pair read the sentences marked E4; the others belong to the earlier trials." No new sentence is marked E4. Read as written, *all* unmarked sentences stop holding for a4-pair, so nearly the whole of SHIFT, BITWISE and MUL would be lost.
- "The earlier trials" leaves out E1, E2, E3, which are editions and use WRONG-KIND and B8-RECORDS.
- With "replace" the old sentence is gone, so an a4 reader and a b8 reader find the same text. B8-RECORDS:37 even begins "T0 is the input page's local name for b8-pair. The chosen trial readings are …": after change 17 the page would say that **b8-pair** uses the zero mark and the exact count. That is false (SOURCE: `reference/ocaml/src/program.ml`:3485 `canonical-identity`, :3502 the factor 8a(b+1)).
- One new line at the top moves all lines by one or more. E2 and E3 cite by line: WRONG-KIND 3–14, B8-RECORDS 11 and 13 (SOURCE: `row_sources` of both descriptors; output below). E1 to E3 cite ADD 7–11 and SUB 24–35 in the same way (`editions/E2/EDITION.md`:91,106; `E3/EDITION.md`:53).

*Old:* "Whoever edits a page can say so in one line at its top: "For a4-pair read the sentences marked E4; the others belong to the earlier trials.""
*New:* "No page is edited: the descriptors of E2 and E3 cite lines of WRONG-KIND and B8-RECORDS, and the digests of these pages are recorded. Every sentence of a page holds for a4-pair too, except where this list gives another one. For every other profile, E1 to E3 included, the page holds as it stands."

*And in EDITION.md, old:* "Where this text and E3 differ, this text holds for E4."
*New:* "Where this text and E3, or this text and a page of `docs/spec/evaluator/`, differ, this text holds for a4-pair. [pages/CHANGED-SENTENCES.md](pages/CHANGED-SENTENCES.md) lists the sentences of the pages where that is so."
Without this EDITION.md gives no order between itself and the pages, and AGENTS.md ("Where two of them differ, stop and report it; none silently wins") then stops the work at each missing item.

**P2. Change 26 would alter E2 and the trial b1-pair.** WRONG-KIND:3 speaks for `b1-pair` (:7) and is cited by `add.wrong-kind` and `sub.wrong-kind` of E2 and E3. E2's descriptor also binds the page's SHA-256 (`sources.WK`, `9b6e653b…`, equal to the page today). a2-pair has no row for cases (SOURCE: `reference/ocaml/src/program.ml`:390), so "prices … cases" is false there. The new sentence is right for a4-pair, but the page's own next statement still denies it, see M3.
*New for 26, as an addition of the list and not of the page:* "For a4-pair the row prices obtained naturals, tuples and cases of any choice. It serves add, sub, mul, divmod, shl, shr, and, or, xor."  (`compare` has its own row name `compare.wrong-kind`, and its price is the same.)

**P3. Change 18 would contradict kept evidence of b9-pair.** SOURCE: COVERAGE-GAPS:14: the paper vectors "record low to high", the producer "visited high to low", and "both orders are allowed". Fixing the order is right for a4-pair (EDITION, digits read: b−1 to 0) and wrong for the page. It must stay an addition for a4-pair.

**P4. Four sentences of the pages contradict a4-pair and are missing from the list.** (M1 to M3, M6 below. M4 and M5 are of the same kind but milder.) The list's "Not touched" paragraph is also wrong: TUPLE.md isn't named at all, although its rule for equal contents is exactly what decision 2 replaces; ADD.md never says "already interned" (its search finds nothing); COMPARE.md says "content hit", CASE.md "already held".
*Old:* "ADD, SUB, COMPARE and CASE speak of contents that are "already interned" only to say that the price does not depend on it. That stays true."
*New:* "SUB, COMPARE, CASE, LENGTH, MUL, SHIFT and BITWISE speak of equal contents that are already held only to say that the price does not depend on it. That stays true. TUPLE.md also says which reference such a formation returns; for that see the change on TUPLE.md."

**P5. Change 21 leaves out a member.** "The record shows of the price only a, b and a+b." MEMBERS (`e4_price`) and EDITION (certified stop) also have `route`.
*Old:* "The record shows of the price only a, b and a+b." *New:* "The record shows of the price only a, b, a+b and the name of the row."

**P6. Change 20 uses "line" for a phase.** A *line* is a line of the record (MEMBERS). SizePass is a phase in `fragments`.
*Old:* "shown by the line SizePass. On the header bypass there is no such line, and the quote has the member …" *New:* "shown by the phase SizePass. On the header bypass there is no such phase, and the quote has the member …"

## Missing sentences

Each old text was found exactly once (`check_pages.py`). "After" means: the old sentence stays, and for a4-pair this follows. None should be written into the page (P1).

| | Page:line | Old text | For a4-pair |
|---|---|---|---|
| **M1** | SHIFT.md:76 | "Apply the same cap before writing any deficit endpoint or min D." (just before it: "Otherwise write a one followed by e zeros, then add a and δ by bounded integer arithmetic.") | after: "For a4-pair this decides only the comparison: on a certified stop every endpoint that contains 2^(b−1) or 2^b, and its image if it is above 0, is written as an expression, also if its number would be small." The page writes small ends as numbers; EDITION says "This holds also if C = 0 and also if the number would be small" |
| **M2** | TUPLE.md:21 | "A paid tuple formation whose content equals a node already held commits its full quote and returns that node's reference." | after: "For a4-pair the record names the result as a new value: it takes the next number of the run, also if its content is equal to one already held. That is a rule for names in the record and says nothing about nodes." CASE.md:27 takes the same rule over "unchanged" |
| **M3** | WRONG-KIND.md:7 | "Its argument contribution h is its canonical binary width if natural (zero has width one), or one for a tuple or built-in none." | after: "For a4-pair h is one for every tuple and every case." |
| | SHIFT.md:55 | "request (h(x)+h(n)+1, 0) and return the admitted none, where h is a natural's width and is one for a tuple or the built-in none (D1958, D1965)." | the same |
| | BITWISE.md:56 | "request (h(x)+h(y)+1, 0) and return the admitted none, where h is a natural's width and is one for a tuple or the built-in none (D1958, D1965)." | the same |
| | WRONG-KIND-B8.md:7 | "Let h(v) be its validated natural width or one for either other admitted form." | after: "For a4-pair the row also takes every other case, with h=1." |
| M4 | MUL.md:27, and WRONG-KIND.md:24 | "A checked reference may stand for a field if the checker can recover it at this start." | after: "For a4-pair none does: every member is written out, and reads are written as ranges." Changes 19, 23 and 24 take this freedom away on SHIFT and BITWISE but not here |
| M5 | SHIFT.md:94, BITWISE.md:85 | "**Field map.** Encode each record with these fields, so that independent encodings align field by field." | after: "For a4-pair the members are those of the edition's page MEMBERS.md, and the table is only a list of what they must tell." The table has fields such as "whether the slots alias" and "provenance of c" that no a4 record has |
| M6 | COMPARE.md:19 | "The fixed reference debit includes the scheduled allowance even when a qualified build's witness has fewer inspected positions." (before it: "or a qualified identity proof where applicable") | after: "For a4-pair the record of two equal widths always has the method `digits` and the ranges of the reference schedule, from the top digit down to the first difference or to digit 0, also if a build knows the answer in another way." |

Searched by words (interned, content, hit, identity, canonical, alias, digit) and not all read whole, without finding a contradiction: ADD, SUB, LENGTH, GET, CASE (but for M2), COMPARISON, OBSERVATION, STORE-IDENTITY, LITERAL, RESULT, OWNERSHIP, SPAN, LOCAL, LET, ENTRY, CALL, EVIDENCE, LINKED-EXACT. STORE-IDENTITY speaks of records of a program and not of values of a run. OWNERSHIP:11 already has names that don't depend on the content.

## The 26 changes one by one

"Right" compares the new sentence with EDITION, DIVISION-PRICE and MEMBERS. "Alters" is what a literal replacement would do to an earlier profile. Every old sentence stands exactly once.

| No. | Page:line | New sentence | Alters |
|---|---|---|---|
| 1 | DIVMOD:13 | right | b8: price of G23–G27. Recomputed here: 107→96, 133→100, 167→100, 3649→2756 |
| 2 | DIVMOD:9 | right; add "if it commits" (remark R4) | b8: there equal contents keep a name and a computed zero is canonical (`program.ml`:5241) |
| 3 | DIVMOD:19 | right in content; "at once" hides the order (R5) | b8 schedule |
| 4 | DIVMOD:21 | right: B = 2+(b−1) | b8 schedule |
| 5 | DIVMOD:21 | right: 2(B+K(3B+1)+b)+3 = γ | b8 |
| 6 | DIVMOD:23 | right: γ = 6KB+2K+4B+1, R = K+b+3 | b8 |
| 7 | DIVMOD:31 | right; "the page on the price of division" needs a path | b8: "Trial standing" is b8's |
| 8 | DIVMOD:29 | right | b8: its record has single digits |
| 9 | DIVMOD-ZERO:9 | right; the descriptor rows don't name the constant (R6) | b8: wording only, the name is the same |
| 10, 11, 12 | DIVMOD-ZERO:15, 19, 23 | right | b8: its record says `canonical-identity` |
| 13, 14, 15, 16 | B8-RECORDS:19, 19, 21, 37 | right | b8, as above. The page is b8's own contract |
| 17 | B8-RECORDS:37 | right for a4 only | b8: becomes false, see P1 |
| 18 | SHIFT:61 | right | b9: excludes allowed records, see P3 |
| 19 | SHIFT:61 | right | b9: takes away a permitted form |
| 20 | SHIFT:61 | wrong word, P6 | b9 has no such member |
| 21 | SHIFT:60 | incomplete, P5 | b9 form |
| 22 | SHIFT:72 | right; agrees with EDITION and MEMBERS (`power`, `plus`, `minus`); needs M1 | b9 form |
| 23, 24 | SHIFT:82, BITWISE:73 | right | b9, b10: take away a permitted form |
| 25 | MUL:19 | right for the schedule; "The schedule of each scan reads …" is safer, since EDITION lets an image do without some digits | b1: adds a duty |
| 26 | WRONG-KIND:3 | right for a4, P2 | b1, and the cited source of E2 and E3 |

## Which records and checks rely on the old sentences

SOURCE, from `bindings.py` over all tracked files:
- **Digests of the seven pages.** B21-COVERAGE-REGISTER.md has all seven (lines 2710, 2711, 2722, 2723, 2965, 2966, 3186), IMPORTS.md has MUL (311) and WRONG-KIND (188 and two more), and `editions/E2/descriptor.json` has WRONG-KIND. All equal the pages today. Editing a page makes them old. No program compares them (NOT RUN: `check_pins.py`, it needs the Windows tools; read only). ARTEFACT-MANIFEST and MANIFEST are rule pages and bind none. `reference/ocaml/FIXTURE-KEYS.json` binds case pages and SUB.md, none of the seven.
- **Page and line.** Descriptors of E2 and E3 as above. `docs/about/DESIGN-EXPLAINED.md`:1043,1045 cites DIVMOD-ZERO:7,:15,:23 and WRONG-KIND:7–9,:11,:18; :23 is changed by 12.
- **Kept runs.** The suite b8 of the reference (102 runs, 1,178,170 bytes, `run.py`:319, start file pinned at :1079) relies on changes 1–17. The runs behind b1, b9 and b10 are outside captures, named in COVERAGE-GAPS:9,14,15; the project's evaluator has no rows for them.

## Remarks

- **R1** DIVMOD:21 "At most three additional actions write the tuple header and slots." For an exact count: "Exactly three additional actions write the tuple header and slots."
- **R2** DIVMOD-ZERO:19 "Its fixed terms assume the same bounded identity handling in each implementation." After changes 10 and 11: "… the same bounded handling of headers and references …".
- **R3** B8-RECORDS:31 knows two stops (after_full_hold, after_commit). a4 has `before-quote` too. E3-e covers it.
- **R4** Change 2, *old* "Every value formed by the event takes the next number of the run" *new* "If the event commits, every value formed by it takes the next number of the run".
- **R5** Change 3, *old* "Load the first b−1 digits of the dividend into the rolling remainder s at once: as a number they are below 2^(b−1)≤d" *new* "Load the b−1 highest digits of the dividend, from digit a−1 down to digit K, into the rolling remainder s in one sweep: as a number they are below 2^(b−1)≤d". So the range a−1..0 of change 8 can be seen.
- **R6** Change 9 says "which the descriptor names". No row of descriptor-rows.json names it. Say "whose name is `["canonical","natural-zero"]`", or give the descriptor a member for it.
- **R7** DESIGN 15.2 (line 1867, decided) says node(v) = node(w) exactly if v = w. Decision 2 gives equal values different names. PROPOSED for the end of E4-c: "A name says which event formed a value. It doesn't say that this value is another node than an equal one: DESIGN 15.2 stands, and no operation of this edition compares nodes."
- **R8** DESIGN line 1967 (proposed) forms the pair of x divided by 0 "from the admitted zero". For a4-pair the constant exists without being admitted by the start. One word in the edition that it counts among the built-ins of the starting pool would close this.

# Part 3 · descriptor-rows.json against table E4-b

**It agrees, row by row.** All 16 rows are there with the right operation, page, condition and kind of phases (sized, paired, work only). The prices were evaluated from the file's own formulas and compared with table E4-b, written out again from EDITION.md: 15,582 pairs of operands for the nine natural rows, no difference. 25 + 16 = 41 rows is right.

Remarks. (1) It isn't in the form of E3's descriptor: that has `kind`, `price`, `rule` for each row, and S, S_encoding, profiles, names and more beside them. The sets S of the seven, the certificate and the profile's list of forms must still be written. (2) The certified stop stands inside the price text of `shl.natural`; as data it should be a member of its own. (3) `shr.natural` says "sized" for its far row too. That agrees with EDITION, but the missing SizePass is not told.

# Scripts

| Script | Result | Planted fault |
|---|---|---|
| `check_pages.py` (`check_pages.out`) | 26 old sentences and 14 proposed ones: each found once | a copy of DIVMOD.md with "3R" for "2R" in the price: change 1 found 0 times, exit 1 |
| `check_rows.py` (`check_rows.out`) | no difference | "2(m+2)" in `or.natural`: noticed, exit 1 |
| `bindings.py` | the digests above | none planted; it finds known bindings such as SUB.md in FIXTURE-KEYS.json |

NOT RUN: `changes.py`, the author's checks, the reference evaluator, any compiled program.
