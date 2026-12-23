# Notes on the second implementation

Made from `text/EDITION.md` alone. Nothing else was read.
Run: `python3 second.py [--check] < documents.jsonl`

## 1. Where the text was unclear

A = changes V, R, a check or an end. B = form of the document or of the output. C = wording only.

**A1. A call site used in two places.** "A *jump* is a call that names the definition in which it is written and stands in whole-result position: at the root, … or below it reached only through bodies of lets and through branches and elses". Children are names, so one site may stand in both a last place and an operand ("A child written in both positions of one operation" shows that sharing is allowed). Readings: (a) jump or not is decided for each evaluation, by the path that led there; (b) it is a property of the site, and a site with any other path is never a jump ("only"). Chosen: (a). Program 2.1.

**A2. A subject of the wrong kind when there is an else.** "If the number has none, the else is evaluated. For any other subject the answer is none". Readings: (a) literally: a natural, a tuple or a case of another choice gives none although an else is written; (b) the else catches these too. Chosen: (a). Program 2.2.

**A3. A number without a branch and without an else.** The text gives no answer. Readings: the document isn't admissible; or none. Chosen: none.

**A4. Does a let or an analysis have visits?** "Then the site has its event. A site is *visited* when its children have returned". A let and an analysis have children but no event and no price. Then `after` "before-quote", "hold" and "commit" have no meaning there. Readings: (a) such a visit stops nothing; (b) it stops the run there; (c) such a document isn't admissible. Chosen: (a). Program 2.3.

**A5. Which activation is open after a jump.** "It is *open* from the Commit that starts it until it returns" and "The jump doesn't return to the old activation". By the first sentence the old activation stays open for ever and R grows; by "A jump goes on with the room of the activation that jumps" it doesn't. Chosen: the latter; the new activation takes the place of the old one. The definition of *open* should say "until it returns or jumps". Program 2.4.

**A6. Variables of a rule's head.** "v being the number of variables in the rule's head". A name written twice, `f(x, x)`: one or two? Must the two values be equal? And is a variable that the body never reads counted? Chosen: each written variable counts and is held; a repeated name is taken as not admissible and isn't tested for (the program would count two and read the later one). Program 2.5.

**A7. A site named `entry`.** "The entry has the site `entry` of the entry definition". If that definition has a site of its own called `entry`, are its visits counted together with the entry's? Chosen: together, as the site is the same by name; so its first own event is visit 2. The text should forbid the name. Program 2.6.

**A8. Equal binder names.** Parameter `p` and a let at a site `p` in definition `d` are both `d.p`. The analysis binder `d.s.bn` and the rule variable `d.rn.x` can also meet a site or a parameter with a point in its name. The text doesn't say which one a read means. Chosen: the innermost. It should be forbidden. Program 2.7.

**A9. Count of a choice in a pattern.** An analysis asks for "same name and count", a pattern only for "this choice and number". Chosen: name and count in both. They differ only if a pool case has a count other than the declared one, which is presumably not admissible.

**A10. A refused or stopped formation and k.** "The k-th formation of the run" and a formation is a *committed* event, so a refusal uses up no k. It ends the run anyway. No difference; noted because the program relies on it.

**B1. Form of a natural.** "three members W, C and L, each a natural" and "`pool` maps labels to a numeral". JSON number or string of digits? Accepted: both, the string without leading zeros. A negative number, a fraction, `true`, `null` or other text in the grant is a document error. If a document with `"W":"5"` should be an error, the program is too mild.

**B2. A grant that is both short and wrong**, for example `{"W":1,"M":1}`. "one ground `missing-required-grant`" or "a document error"? Chosen: the document error wins. No `grant` member at all, or `{}`: missing-required-grant. A grant that isn't an object: document error. A key written twice: the text is silent; the last one counts.

**B3. `offered` "has one handle"**: a list of one, an object or a string? All three are accepted (of an object, its one value).

**B4. `["natural",w,s]`**: s may be a string or a list of digits; both are accepted, w isn't compared with s. A leading zero digit (at the end of s) isn't refused, and the width is always taken from the number.

**B5. Containers.** `sites` and `definitions` are taken as JSON objects from name to form or definition, `parameters` as a list of names, "elseOrNull" as null. The text shows none of them. An absent `context`, `schedule` or `declarations` means none.

**B6. Text of a call that fails.** "a failure with the definition and the arguments": taken as the definition called. It isn't said that this holds after a jump too, but there it is the same definition.

**C1. The word *place* and the "one" of a room.** "The *room* of a definition is one, plus the number of places that one open activation of it can need." By L-b the operands are held until "the result has its holder", so a tuple of j fields needs j + 1 places at its Commit, while r gives j. The formula is right only if the "one" pays for that result. Then the sentence should not say "plus the number of places it can need", which already includes it. The program follows the formula.

**C2. Holders inside an event.** The largest amount is measured with operands and result both alive, so A + g is reached exactly at the Commit. "Nothing that happens between two events makes A larger" agrees. No doubt, but the reader must see that operands are released *after* the maximum is taken.

**C3. `selection`** occurs twice in the document with two meanings: the member at the top, and the one in the schedule. The first isn't used.

**C4. Phase tables** speak of WorkHold, SizePass, FullHold and "the usual order" of release, which L-f doesn't explain. None of it changes the results asked for here. The full record of L-e can't be made from this text alone.

**C5. "The none of an analysis"** is a value of the document and counts nothing. This is said once, in L-c, and is easy to miss, as nobody wrote that none in the document.

Nothing in the numbers seemed wrong. r is right for a branch: the subject and the binder are both held for a moment at the selection, and 1 + r(b) ≥ 2 covers it.

## 2. Smallest programs where two readings differ

Written loosely; `main` has one parameter x.

1. A1: `main: case_of x truth {0: j} else tuple(j)`, `j = call main(0)`. Input truth.0: by (a) j is a jump, g = 0, largest 4. By (b) j is an ordinary call, live = [0,4,4], largest 8. Both inputs were run.
2. A2: `main: case_of x truth {0: 1} else 2`, input 5. By (a) `option.0(⟨⟩)`, by (b) `2`.
3. A4: `main: let 1 in x`, schedule [main, the let, 1], "hold". By (a) the run returns, by (b) it is interrupted.
4. A5: `count(n): case_of compare(n,0) order {2: let sub(n,1) in call count(it)} else 0`, input 1, called from main. After the jump R = 8 as chosen, R = 13 if the old activation stayed open.
5. A6: `f(x, x)` with body 0. room(f) = 1+2+2+1 = 6 or 1+2+1+1 = 5.
6. A7: `main: local x` at a site named `entry`. The read is visit 2, or 1.
7. A8: `main(p)`, root is a let at site `p`: `let 1 in local main.p`, input 5. Innermost gives 1, the parameter 5.
8. B2: grant `{"W":1,"M":1}`.

All were run in the chosen reading (program 4 with input 2) and gave what is said here. The other readings were only worked out.

## 3. What was tested

21 small documents, with the end, every [V,R,g] and the largest amount worked out by hand and compared; for some also names and prices. All agree, with and without `--check`:

- a single read; L one too small and just enough
- W and L both too small (work refuses); C and L both too small (construction refuses)
- a loop with the jump under a let and a branch (from 2 down to 0; largest 11)
- one value in two fields, then one field taken out
- a tuple field formed and then dropped by get; the same one kept by get; get past the end
- rules with variables in and beside a pattern (largest 19); a call no rule matches
- an operand that is a let
- the four outcomes at the edge of L: before-quote beats the refusal, the refusal beats hold, hold, commit; also a visit that never comes
- wrong kinds: add of a natural and a tuple, then the analysis of none under another choice
- one call site as operand and as jump (2 documents)

Three grants (one member absent, one too many, a negative number) were looked at, not counted above.

The hand answers were written by the author of the program. They show agreement with one reading of the text, not that the reading is right.

Twelve more documents were run with `--check` and the output then compared with the rules by hand: programs 2, 3, 5, 6, 7 and 8 above; length of a tuple and of a natural; sub; compare of equal numbers; an entry that jumps with formed arguments; a declared choice with nested `con` patterns.

Work checked by hand: add 1+1 = 24, sub 5−2 = 32, compare 2 with 0 = 23 and 1 with 1 = 24, a tuple of three numbers of width 3 = 13, case, length = 3, add and length on a wrong kind. NOT RUN: add, sub and get with very large numbers; wrong kinds of compare, sub and get.

Size, without `--check`: 20,000 jumps 0.7 s; 20,000 jumps that build a list 20,000 deep, then let go of it, 0.8 s; ordinary recursion 5,000 deep 0.2 s, and 20,000 deep 0.8 s; 5,000 nested sites 0.1 s.

`--check` recomputes V and R at every quote and at every step in between. It agreed on all small documents and on loops, lists and recursion of 300. Four faults were planted, each caught: slots not counted when a tuple is formed; room not returned; fields not let go with a dead tuple; bindings of a jump not released.
