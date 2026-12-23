# Blind reading of EDITION.md (E4) and DIVISION-PRICE.md

EDITION.md read: SHA-256 974935115bd39e754b2ff8f2314972d84c6849b8972287161e47b81130bd0857. The hashes of E3, MEMBERS, DIVISION and descriptor in table E4-a match the files. INPUT, FREEZE.md, CONFORMANCE.md and E3's descriptor were not supplied: NOT CHECKED.

## A. Answers

1. **Neither: incomplete.** "A last line that was cut off counts as part of no record; the lines before it are compared." The five lines are right, so no difference; "An incomplete run never counts as agreement." (E4-f alone would say difference, see C5.)
2. **A difference.** "But each whole line that it has written must be that of the expected record, and a line that differs is a difference." The later limit doesn't excuse it.
3. **Not shown to be refused; it is incomplete.** "If storage runs out before that, it can be any other than 0, also 2, so an exit 2 without a message about the document doesn't show that the document was refused." Naming the limit is the duty ("It says outside the record which limit it met"), but "If it has no means left to say so, it is incomplete all the same."
4. **E3-g judges it (and the CONFORMANCE section it cites), not the paragraph on limits; never agreement.** "The bound of a compiled program on its open calls is judged by E3-g and not by this paragraph: such a run writes a stop of its own at the call that doesn't fit, and never counts as agreement." If the calls are self tail calls, E3-g says the limit is never met.
5. Plain `0`: yes. `["natural",1,"0"]`: yes, the only listed form. Both under two labels: no, document error. "In this form the number 0 is `["natural",1,"0"]` and nothing else; in decimal it is `0`. No two labels hold equal contents, in whatever spelling".
6. `{"W":5}`: a ground (missing-required-grant; alone it gives a report and exit 0). "If one of them or both are missing, that is a ground (E3-d) and no document error." Grant missing: document error, "any that is missing is a document error" (E3-d says the same). `{"W":5,"C":1,"D":0}`: document error, "has no other members than `W` and `C`".
7. | | row | a | b | B | K | p | R | T | γ | w | c |
   |---|---|---|---|---|---|---|---|---|---|---|---|
   | 1÷2 | short | 1 | 2 | – | 1 | bits(10)=4 | 5 | 32 | 5 | 1+2+5+32+5=45 | 5 |
   | 5÷9 | short | 3 | 4 | – | 1 | bits(18)=5 | 7 | 40 | 7 | 3+4+7+40+7=61 | 3+1+3=7 |
   | 9÷5 | funded | 4 | 3 | 4 | 2 | bits(18)=5 | 8 | 4+40=44 | 8+4·13+6+3=69 | 4+3+8+44+69=128 | q=1, r=4: 3+1+3=7 |
8. (9,3): 10..13. (5,5): 5..9. (4,1): 8..8. "interval a+4..a+4 if b = 1, else interval max(5, a−b+4)..R".
9. 12 xor 5 = 9: a=4, b=3, m=R=4, p=5, T=20, γ=5, w=4+3+4+20+5=36, c=4: [36,4].
10. a actions of remainder (places a−1..0 of n), 1 of quotient (digit 0), 3 of the pair: a+4. "No digit of d is read." "These are a+4 = R actions", and γ = R, so equal.
11. "the quotient takes the next number, the remainder the one after it, the tuple the third." 7 ÷ 0: only the tuple takes a number; slots are `["canonical","natural-zero"]` and the name of 7 (its label if it is a pool value); price [8,3]; Stage has no `digit_ranges`.
12. The hold is released and the run is incomplete, without a ConstructionCheck: "So this can come before a refusal for construction". If there is room, it is the ordinary refusal.
13. The bytes with SHA-256 628b74ef…, not what the path holds later. "`git show c1f40aeb40467b6e77f950908966bce31647fa67` prints them: that is Git's name for these bytes, not for a commit". Not run here.
14. Only as the two operands of one `prim`: "Each site is written at one place only, … with one exception: the two operands of one `prim` may be the same site." Two different parents: never.
15. 1. "for `divmod.zero` it is 1 whatever is done"; DIVISION 3: "Its γ is 1 and doesn't count the three cells of the tuple". Not a step count.

## B. Numbers

Own script chk.py, from the page's formulas. No wrong number found.
- 2·2 [56,3], 3·3 [56,4], 1÷2 [45,5], 13 and 6 [34,3], 13÷3 [130,7] with every letter; the balances, holds and ranges of the example line; the certified shift of 1 by 9 and 1 by 4 (certified at W=1; at W=2 price 44, refused).
- S against all operand pairs of widths 1..7, all nine sized rows (shr also a 8..13): equal, but for 7 at a=3, b=2, as stated.
- R ≥ c for the seven operations, same pairs; R+1 steps for and, or, xor.
- Division schedule simulated for n < 512, d < 300: results, noted widths, N reserved, 2B(K−ones(q)) skipped, c cells, no borrow left, buffer < d after each round, and w; short case a+4 actions and cells.
- All witnesses of "Which constructions occur" for b 2..7, a up to 12: every number reached but the one exception. The inequalities, the field table (maxima 13 and 11 < 16) and "The short division" checked by hand: sound.
- Certificate w > 2^(b−1) > W: for W < 200, b ≤ 13.
- E4-a's quotations of E3 are verbatim; counts 41, 16, nine and nine are right. Both example lines are in the key order the page asks for.

## C. Real problems

**C1. A silent exit 2 can pass as an expected refusal.** E4-f: "Compare one fresh run for each observer: all bytes of the output, and the exit."; E4-e: "an exit 2 without a message about the document doesn't show that the document was refused". Expected: document error (no line, exit 2). The image runs out of storage, no line, exit 2. By E4-f agreement; by E4-e incomplete, never agreement. Nothing says that a refusal must give a message.
Replace, after the E4-f sentence: "A refusal with exit 2 must also say outside the record that it refused the document (or, for several grounds or the screen, the start). An exit 2 without this counts as an incomplete run and never as agreement."

**C2. A run that breaks off without naming a limit has no fixed verdict.** E4-e: "If it has no means left to say so, it is incomplete all the same."; E3 B08, which E4-e keeps ("What E3-e says … of the comparer holds"): "Only proven output failure permits a strict prefix, always incomplete." Right lines, then a crash or a non-zero exit without a word: incomplete (E4), or not permitted, so a difference (E3). The same for a number-length limit, which is no output failure.
Add to E4-e: "A run with only right whole lines, no whole projection and an exit other than 0 is judged incomplete, whether or not it names a limit; this holds in place of E3's sentence \"Only proven output failure permits a strict prefix\"."

**C3. E3's rule for older pages tells the reader not to rely on E4.** E3-a, kept by "E3's head and E3-a to E3-e hold": "If another page differs from this one for these two names in any other way, whether it names them or not, report it and rely on neither." E4-h: the older pages "hold for a4-pair in nothing" and differ "in at least these points". For a difference not in E4-h's table: rely on neither page (no verdict), or on E4.
Add a row to E4-a's table for that sentence: "Where a page under `docs/spec/evaluator/` differs from E4, E4 holds. A difference that E4-h doesn't list is reported."

**C4. The verdict on a stack stop hangs on a text without fixed bytes.** E4-e: "The bound of a compiled program on its open calls is judged by E3-g and not by this paragraph". E3-g only refers on to CONFORMANCE.md, "Controlled stack stops", which neither page binds by hash or commit. Open from the frozen texts: is a wrong line before the stop a difference (E4-e's rule for this is in the paragraph switched off), and what is the exit ("0 for every run that has a projection", or not 0)?
Bind the bytes of CONFORMANCE.md in E4-a, or add: "The whole lines before that stop must be those of the expected record, and one that differs is a difference. The stop, what follows it and the exit are not compared." (I haven't seen CONFORMANCE.md; check it says the same.)

**C5. E4-f, read by itself, makes every incomplete run a difference.** Same E4-f sentence against "A last line that was cut off counts as part of no record". A cut sixth line: bytes differ, so difference; or neither.
Add to E4-f: "An incomplete run is judged by E4-e, and one stopped by its bound on open calls by E3-g." (Can be one edit with C1.)

**C6. A build that lacks a row, and a start with a ground.** E4-g: "A build that lacks some of the 41 rows doesn't start a program with an operation that needs one of them. It writes no line, and its exit isn't 0." With exactly one ground E3-d wants one report and exit 0, and the program isn't started anyway: a report, or no line. "isn't 0" also allows 2, which then looks like a refusal.
Replace the second sentence: "It writes no line, also if the start has a ground, its exit is neither 0 nor 2, and this never counts as agreement."

## C, small but factually wrong (no byte or verdict changes)

**C7.** E4-h, column "Here": "from max(5, a−b+4) to R". For b = 1 table S has a+4..a+4, not a+3..a+4. Replace: "S of E4-b".
**C8.** DIVISION, head: "The owner has decided that a division by a positive number costs the exact count of these steps." The cost w also has a+b+R+T, and for a ≥ b the count includes skipped steps. Replace: "The owner has decided that γ of a division by a positive number is the exact number of actions that this schedule reserves."
**C9.** E4-a, descriptor: "the 41 rows as data". The file has 16 rows and names E3's descriptor for the 25 others. Replace: "the sixteen new rows as data, and the hash of E3's descriptor, which has the other 25".
**C10.** E4-f: "FREEZE.md beside this page names the frozen starts." It isn't in the package I had. It must exist when the freeze is recorded; no change of words if so.

## Not problems

"open" in E4-h ("the order … is open") speaks of the old page; "The unit is an assumption" is a disclaimer and changes no number. No other word sounds undecided.
Taste: "If one of them or both are missing" could name W and C, since the grant stands just before it.
