# Edition 4, blind reading: open questions

Read: E4's EDITION.md, MEMBERS.md, DIVISION-PRICE.md, descriptor.json and WORDS.md in full; E3's page in full; PROGRAM-INPUT.md up to its section on B8. Nothing else.
"L" is a line of E4/EDITION.md unless another file is named. Severity: **must** before the freeze, **should**, **may**. "Unsure" marks what I could not settle.

**Verdict.** I found no place where two honest builds that finish a run could write different record bytes. All arithmetic holds. The one **must** and most shoulds concern how a run with a nonzero exit is judged (E4-e to E4-g).

## A. What the page leaves open

Ranked. A1 to A5 change a verdict or an exit, never a byte of a complete record.

**A1 · must · L224, L230 · An exit 2 that comes from lack of storage, on a start whose expected result is exit 2.**
L230: "For a refused document that is no byte and exit 2." L224: an incomplete run "never counts as agreement", and running out of storage may give exit 2. Take a start whose expected result is no byte and exit 2, and a build that dies of storage while reading: no byte, exit 2. The comparison of L230 says agreement, L224 says never. L224 gives only half of the test: exit 2 without a message "doesn't show that the document was refused". No sentence says that a true refusal has to write a message, so a judge can't decide, and a silent honest refusal is in doubt too.
Tried to refute: L67 and E3-d speak of "the message", which suggests one, but neither requires it.
Proposed, in E4-e: "A build that refuses a start with exit 2 says so outside the record: a document error, several grounds, or the screen. An exit 2 without such a message counts as incomplete, also where exit 2 is expected."

**A2 · should · L230 · What "the output" is, and whether the message is judged.**
"all bytes of the output, and the exit" doesn't say standard output. Diagnostics go elsewhere (PROGRAM-INPUT 68: stderr). L67 fixes which byte a message names, but the comparison of L230 never looks at a message, so nobody knows if a wrong byte is a difference.
Proposed: "all bytes of the standard output, and the exit. What stands outside the record is not compared; the byte that a message names (E4-a) is checked by itself." (Or: "is not judged".)

**A3 · should · L224 · A nonzero exit after a whole, right record.**
A run writes every line, the projection too, and ends with exit 5. L222 demands exit 0, so it is wrong. But a judge who sorts by "exit isn't 0" calls it incomplete, not a difference. The same doubt holds for exit 0 with a short record.
Proposed table for E4-f:

| Exit and output | Verdict |
|---|---|
| exit and all bytes as expected (with a message, if exit 2) | agreement |
| exit neither 0 nor 2, or exit 2 without a message; no whole projection; each whole line equals the expected line at the same place | incomplete, no agreement |
| anything else | difference |

The stop at the bound on open calls would need a line of its own (A5).

**A4 · should · L234 · Exit of a build that lacks a row.**
"It writes no line, its exit isn't 0" allows 2. By L224 a build that can choose takes neither 0 nor 2. With exit 2 this looks exactly like a refused document (A1). Also open: does "a program with an operation" mean written anywhere, or at a live site? And which comes first, this or a document error or a ground?
Proposed: "A build that lacks some of the 41 rows doesn't start a program in which an operation that needs one of them is written, also in a definition that nobody calls. It writes no line and says so outside the record. Its exit is neither 0 nor 2. A document error may be told first."

**A5 · should · L224 (last three sentences) · The stop at the bound on open calls.**
The page fixes that it never counts as agreement and that the lines before it must be right. It doesn't fix the exit, whether a projection follows, or how a judge knows this stop from a wrong line. L222 gives exit 0 to "every run that has a projection". The rest is behind a link in E3-g to CONFORMANCE.md, for which neither page gives a hash. Unsure: that file may answer it; I was not given it.
Proposed: "Its form and its exit are no rule of this edition. The lines from that stop on are compared with nothing."

**A6 · should · L224 · Which limits count.**
"How long a number, how high a price and how long a record may be" reads as a complete list. Time, the number of events, activations or live values, and the size of a document that a build can hold are missing. A judge who stops a run after an hour has no rule, except by stretching "breaks off without a word".
Proposed: "How long a number, how high a price and how long a record may be, how many events and values a run may have, and how much time and storage it may take is the choice of the build". And: "A run that the judge stops is incomplete."

**A7 · may · L30 · Order among E4's own files.** Only "this page before the others, E4's before E3's". If MEMBERS and the descriptor differ, neither wins. I found no such difference. Proposed: "then MEMBERS, then DIVISION, then the descriptor."

**A8 · may · L230 · FREEZE.md** isn't in the table of files and has no hash, and wasn't in my folder. Proposed: "a file FREEZE.md beside this page can name the frozen starts; it adds no rule."

**A9 · may · L60, L67 · Which byte is named for a document that is too long.** PROGRAM-INPUT gives the byte for a text that can't be continued. For the byte count it states only a tool error. No record byte depends on it. Unsure: the frozen bytes of PROGRAM-INPUT differ from my copy (D8).

## B. Sentences with two readings

**B1 · should · L14, L84 with DIVISION 3, 10, 36 · "γ counts the steps of the step schedule".**
Reading 1: a step is what γ counts, one place of one sweep. Reading 2: a step is what DIVISION numbers as a step, "Each round is four steps", each of B actions. DIVISION calls the counted unit an *action*, yet its line 3 says that γ is "the exact count of the steps". By reading 2, γ for 13 ÷ 3 would be far below 73. The formula in E4-b supports reading 1, so no byte depends on it, but the main definition of the price is literally wrong against its own proof.
Proposed at L14, which leaves DIVISION's hash alone: "What DIVISION calls an *action* is one step here; the four parts of a round that it numbers are not."

**B2 · should · L50 · "so does that of every sized row, but for a certified stop (E4-b). The four sentences after it hold for every sized row too."**
Reading 1: the exception covers the four sentences too. Reading 2: they hold for every sized row, also in a certified stop; then `requested` would be [w,null], by E3's first of the four, although w isn't formed. L121 and MEMBERS 53 ([null,null]) support reading 1. Bytes would depend on it, but L121 is explicit.
Proposed: "The four sentences after it hold for every sized row too, again but for a certified stop."

**B3 · may · L224 · "But each whole line that it has written must be that of the expected record".** Reading 1: the line at the same place. Reading 2: some line of the record. "Strict prefix" at L53 supports the first. Proposed: "must be the line at the same place of the expected record".

**B4 · may · L158 · "the step schedule reads every digit from the first to the last".** L14 says that only the schedules of two divisions are written. For the other rows this sentence speaks of something that doesn't exist on paper. Reading 1: the range is the definition. Reading 2: some schedule must exist elsewhere. L14 supports 1. Proposed: add "For a row whose schedule isn't written out, the range itself says what is read."

**B5 · may · L105 · "it is evaluated and paid twice ... a formation gives two names".** A site that is a let has no payment of its own, and a repeated `divmod` gives six names. Proposed: "each evaluation pays and forms anew."

**B6 · may · L32 against L234 · "never lacks a row" / "a build that lacks some of the 41 rows".** The first is about the profile (no `missing-operation-row` ground), the second about a build. Proposed at L32: "and no start under it has the ground `missing-operation-row`".

**B7 · may · L230 · "refused document".** Document errors alone, or also several grounds and the screen (L15)? L15 gives all three exit 2 and no line, so nothing depends on it. Proposed: "for a start that is refused without a report".

**B8 · may · L226 · "The order given above is for the length of a result alone."** "Alone" can go with "length" or with "order". The next sentence supports: only that limit has a fixed order. Proposed: "Only the limit on the length of a result has a fixed order."

## C. Words used before they are said, or never said

| Line | Word | Where it is said | Severity |
|---|---|---|---|
| 44, 46, 50 | "sized row" | L111 to L116. 60 lines later, and in two widths: the far row of `shr` has a line of its own, then "*sized* includes" it. The "nine sized rows" of L44 and the "nine rows" of L46 are different nines | should: at L8 add "*Sized*, *paired* and *work only* are the three kinds of row in E4-b" |
| 50 | "certified stop" | L148, with a pointer to E4-b | may |
| 50, 125, 216 | "fragment" | never on this page; MEMBERS 35 has it as "the phases reached" | may: at L10 "A *fragment* is the object that the record writes for one phase" |
| 158 | "sweep" | here "a word for what the pass does there"; in DIVISION 9 it visits a list of places once each. Two meanings | may |
| 210 | "comparer" | E3-e, heading B08 | may |
| 224, 230 | "agreement", "difference", "incomplete" | "incomplete" is said; the other two never as terms | should, solved by the table of A3 |
| 8, 62 | W, C | L9 says "not the grant"; at L62 and L63 they are the members of the grant | may |
| 212 | `"after":a,"cause":c` | a and c are a width and a construction everywhere else | may: use other letters |
| MEMBERS 1299 | "purchase" | head of E3; E4 says "run" | may |

## D. Contradictions

**The table of changes.** All 16 passages in quotation marks stand literally in E3's page, once each, in the section named. The seventeenth row (L54) is a description and not a quotation; it is right. The "four sentences after it" (L50) are four. E3-b has 25 rows, the descriptor 16 with `row_count` 41: right. I went through E3's head, E3-a to E3-e and the paragraph on frames sentence by sentence for a missing change, and found none that would change a byte.

- **D1 · must** — A1: L224 against L230.
- **D2 · should** — A4: L234 against L224.
- **D3 · should** — B1: "step" in EDITION against "step" and "action" in DIVISION.
- **D4 · may · L34 against E4-b to E4-e.** "hold with exactly the changes of the next table". But the certified stop, the limits of a build (L224) and the buffer (L226) are new rules outside the table, for places where E3 speaks too. L30 settles which wins. Proposed: "with the changes of the next table and what E4-b to E4-e add".
- **D5 · may · DIVISION 3 against L84.** DIVISION gives the standing of its sections 1 and 2 and none of 3. L84 cites section 3 for γ = 1, and DIVISION 127 has a rule ("must be those of E4"). Both repeat E4-b. Proposed at L84: drop the citation.
- **D6 · may · DIVISION letters.** x is the quotient digit in 40, n[k] in 78, a number in 6; the quotient digit is y in 82. s is the buffer's value and 2^(K−1) in 116; u is floor(n/2^K) in 76 and 2^b−1 in E4-b. Each is said where it is used.
- **D7 · may · WORDS 27.** "One division takes three numbers": a division by zero takes one, a wrong kind none. Proposed: "One division by a positive number". WORDS 7, "Work depends only on how many binary digits the operands have": also on the kinds and on whether a divisor is 0. WORDS states no rule and isn't bound by a hash.
- **D8 · may · L27.** The copy of PROGRAM-INPUT.md in my folder has the SHA-256 `b8729ae8...`, not the `628b74ef...` of the table. L27 announces that. So I couldn't check the frozen bytes or that the Git name `c1f40aeb...` gives them. **Somebody should run that command and hash its output before the freeze.** The hashes of E3, MEMBERS, DIVISION and the descriptor match.
- **D9 · may · L238 to L250.** A frozen page describes pages that "go on changing". The table will become untrue. Proposed: "They differed from this page at the freeze in at least these points". I couldn't check its quotations.

No contradiction found between E4-b and the descriptor, E4-b and MEMBERS, E4-c and MEMBERS, or the two examples and MEMBERS.

## E. Arithmetic

Own scripts (chk/a.py, chk/b.py), Python integers, all x and y from 0 to 127 (widths 1 to 7), nine operations, 147,456 cases:

| Claim | Result |
|---|---|
| R ≥ c for the seven operations; also m+1 for `add`, a for `sub` | holds |
| Formulas for c against the real width | hold |
| S of L127 to L140 against the constructions that occur, both directions | equal for every pair of widths, but 7 for `divmod.funded` at a = 3, b = 2 (L146 right) |
| S of the descriptor against S of the page | equal |
| R, p, T, γ, c, w of the descriptor against the table of prices | equal |
| `digit_ranges` of the descriptor against the table of digits read | equal |
| Certified stop: w > 2^(b−1) > W for each b ≥ bits(W)+2 | holds, W to 299, a to 4, b to 13; and by algebra |
| DIVISION's schedule, carried out step by step for n < 512, 0 < d < 256, bits(n) ≥ bits(d) | q, r and both widths right; buffer below d after the load and each round; exactly N actions reserved; exactly 2B(K−ones(q)) skipped; the dividend's digits read a−1 to 0 once per pass; the divisor's b(K+ones(q)) reads per pass |
| N = 6KB+2K+4B+1, w = 2(a+b)+5+8p+N, least number carried out 4KB+2K+4B+1 | hold |
| DIVISION 116, each family of witnesses; (s−2)(t−1)−1; the condition s+t < st | right, by hand |
| The table of eight fields, 13 and 11 | right, by hand |

Worked numbers, all right: 2·2 [56,3], 3·3 [56,4], 1÷2 [45,5], 13 and 6 [34,3], 13÷3 [130,7] with p = 5, R = 8, T = 43, γ = 73. In WORDS 6·7 [82,6], 17÷5 [156,7], 7÷0 [8,3], 2÷9 [58,6], 5 shl 3 [40,6], 40 shr 3 [38,3], 12 xor 5 [36,4]. 1 shl 4 is certified at W = 1 and not at W = 2. In the second example 2^3+1 = 9, 2^4+1−1 = 16, image 8 to 15: right.
Form: the descriptor is sorted, compact and ends with one LF. The two example records are sorted and compact. All tables of MEMBERS are in byte order and no link in it is dead.

NOT RUN: a whole record against an evaluator; widths above 7 for S; the image D by program (read by hand only).

## F. The sentences on incomplete runs (L222 to L234)

| # | Sentence (short) | Clear? | With E3? | Belongs in a frozen page? |
|---|---|---|---|---|
| 1 | "Exit: 0 for every run that has a projection" | yes, but see A5 | yes, "Endings" | yes |
| 2 | "How long a number, how high a price ... choice of the build, and a build names its limits" | list too short (A6); where it names them isn't said | yes, "Size of the answer" | first half yes; "names its limits" is advice |
| 3 | "They are no rule of the edition" | yes | yes | yes |
| 4 | "A run that meets one is incomplete: writes neither the line ... nor any later one" | yes | yes, B08 | yes |
| 5 | "Lines written before stay" | yes | yes. PROGRAM-INPUT 68 voids a prefix at exit 2, but E4 binds that file only for the byte named | yes |
| 6 | "It says outside the record which limit it met, and at which site and visit" | yes | new | yes |
| 7 | "If it has no means left ... incomplete all the same" | yes, but a wrong program that crashes is then "incomplete" too. Harmless, since it never agrees | new | yes |
| 8 | "Its exit isn't 0" | yes | yes | yes |
| 9 | "A build that can still choose it takes neither 0 nor 2" | yes; L234 doesn't follow it (A4) | fits exit 3 of E3-a | yes |
| 10 | "If storage runs out before that, it can be any other than 0, also 2, so an exit 2 without a message ..." | half a rule (A1, must) | E3 is silent | yes, once completed |
| 11 | "never counts as agreement" | yes | yes | yes |
| 12 | "each whole line ... must be that of the expected record, and a line that differs is a difference" | B3 | yes; L53 replaces "only proven output failure" | yes |
| 13 | "A last line that was cut off counts as part of no record" | yes: without its LF a line isn't whole. Holds for incomplete runs only; at exit 0 all bytes are compared | yes, B08 | yes |
| 14 | "A limit on the length of a result comes after every refusal ..." | yes | new; doesn't clash with E3-b | yes |
| 15 | "A limit is never told as a refusal" | yes | yes | yes |
| 16 | "The bound ... on its open calls is judged by E3-g" to "expected record too" | A5 | yes; leans on a file without a hash | the two rules yes, the link is weak |
| 17 | "An image asks for them after the WorkHold ..." | clear, but it reads as an order to every image. A build that divides by words (DIVISION 127) needs no such buffer | yes, E3-b | the permission yes, the description of one build no. Proposed (should): "A build may ask for room for them after the WorkHold, when c isn't known yet. If there is none, ..." |
| 18 | "For any other limit no order is fixed" | yes | yes | yes |
| 19 | E4-f, "An incomplete run is judged by E4-e, also one that ... exit 2 because its storage ran out" | the judge sees the exit and not the cause (A1) | new | yes, once completed |
| 20 | E4-f, "Expected records are made without the build that they judge, and frozen before it runs" | yes | new | yes |
| 21 | E4-g, "It writes no line, its exit isn't 0, and this never counts as agreement" | A4 | new | yes |
| 22 | E4-g, "This page claims no compiled run and no qualification" | yes | as E3-g | may go; harmless |
