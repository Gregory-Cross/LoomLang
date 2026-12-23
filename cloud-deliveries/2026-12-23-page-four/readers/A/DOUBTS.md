# Doubts of the blind reader

No doubt changed an amount, a phase or a name. In every case below I could settle on one reading. Order: gravest first.

## A. Places with two readings, or a definition that is missing

1. **"live site" is never defined in a file that counts for it.** E4-d: "If **at a live site** one of them … is an analysis, the start gets exit 2 and no line". E3-d also uses "live" ("Follow calls at live sites to a fixed point") without saying what it is. The contract entry 132 in E3's descriptor sends the reader to "REF 1448 to 1533", program text that isn't here. The definition stands in PROGRAM-INPUT.md, line 70 ("In a definition with a root, every site is live"). But E4-a says that INPUT gives "only which byte a refusal of a wrong text names". Reading 1: every site of a definition with a root is live. Reading 2: only a site that the run can reach. I took 1; in start 11 both give exit 2. A start with the analysis in a branch never taken, or in a rule after an all-variable head, hangs on this definition.

2. **Which exit and whose framing for the twelve files.** E4-a: "Spaces, tabs, LF and CR may stand before the document … and after it", then "The standard input of an image keeps its own framing (E3-a)". There: "nonempty UTF-8 JSON followed by LF and EOF … missing LF within bounds … is invalid (2)". Files 01–09, 11 and 12 have no final LF. Reading 1: the evaluator reads them, all are good. Reading 2: an image gets the bytes as they are, and eleven of twelve give exit 2. E4 calls both "a build". I took 1. The page should say in a sentence that the document is the file without the framing LF. For 10, which has white space in front, it is not said outright that an image takes it too.

3. **The exit of a run that returns or fails is only in E3.** E4-e: "A run that ends **so** has exit 0". "So" stands after interruption and refusal alone. For a result (01, 02, 07, 10) and an unmatched call (08) one needs E3-e, "Endings". I took 0.

4. **"The projection of an interruption has in `stop` only the cause, that of a refusal only the axis"** (E4-e). Reading 1: the member `stop` has one member. Reading 2: the projection has nothing else. MEMBERS shows that `selected_debit` and `available` stand beside it for linked-exact. I took 1 (04, 06).

5. **"It differs from the near one in three things only"** (E4-b, the far row of `shr.natural`). Three things in the record are meant. The table gives it another R, another γ and another S as well. Also "`digit_ranges` `[]` in its Stage" is not a mark of the far row alone: the near row has `[]` too if y ≥ a. I read "in the form of its record".

6. **Two words for a refused far shift.** The phase table has "sized by its headers" as a kind of its own, and the first point below it says "*sized* includes the far row". The order WorkHold, ConstructionCheck, Release without a SizePass (03) follows only from "the same without SizePass". It is clear in the end, but one asks oneself whether the size known from the header makes `requested` in the Quote [26,1]. Three places say `null`: E4-b, MEMBERS, and the words "also for `shr.natural` far". I took `null`.

7. **S for a refusal for construction.** S and D are said to be written by "a refused WorkCheck of a sized row". That ConstructionCheck has no `width_evidence` one finds by its absence in the MEMBERS table. I wrote none (03).

8. **The value of `selected_debit`/`available` when the selected event committed and a later one is refused** (04). "what was left right after the selected event's Commit; if it never committed, what is left at the end". Clear for 04: [30,2], which is by chance also the final amount. So start 04 can't tell the two rules apart.

9. **"the admitted none"** (E4-a, Words): "the value option.0(⟨⟩) that every start has (E4-c)", but E4-c first says "if the start uses its own". Two readings of "has": in the pool, or by installation. The names table settles it: `["builtin","none"]` in 08. That its payload is `["builtin","empty-tuple"]` there needs one more look.

10. **The certified stop, rule for D.** The general rule speaks of ends that "become 0", the certified rule of "2^power + plus ≤ minus + C". In this inequality `minus` is that of S, and afterwards "`minus` greater by C" is that of D. I read both from S. With C = 1 the point 1 becomes 0 and the lower end becomes 32: "If only the point becomes 0, they stay two". So D has point 0 and two unwritten ends (05). The example in E4-i shows only the other case, where all become 0. An example with C small would help most here.

11. **`expected` and `observed`** (MEMBERS, `failure` of a rejected rule): "choice, count, number". "Number" is also the name of a form there. Everywhere else this is `alternative`. E3-h says "[choice,count,alternative]". I took the alternative (08).

12. **What `visit` counts for a site whose operand is refused.** MEMBERS: "how often this site has been **reached**". An event is reached after its operands, an analysis before its subject. This stands in the head of E3, not in E4's Words, where "reached" is used in the first line. No start here turns on it, except that the analysis in 04 has visit 1 although its subject never ended.

13. **"`and`, `or` and `xor` pay R+1 steps"** and the other two questions Q1, Q2, Q3: "The page is written as if each were yes". I calculated so: 04 (γ = 5), 02 and 06 (quotient, remainder, tuple). If the owner says no to Q1 or Q2, my answers to these fall.

## B. Words used before they are explained, or not at all

14. "ticket", "O9", "S1", "B13", "O6": in the parts of E3 that E4 keeps. They have nothing to do with the record, but a reader can't know this while reading.
15. E4-a uses "sized rows", "certified stop", "S" and "the nine sized rows" in its table of changes, before E4-b explains them. "Of a wrong kind" is explained in time.
16. "Route" is a member and a value ("the row's name"), and is nowhere explained. The same member has other values for the old operations (`natural-sub`), a short word for `get` (`in-range`) and a row's name for the new ones.
17. "The screen of B14" (E4-d): one learns what it is only from E3-d's last paragraph.
18. "Structural row": "A structural row has no event" is the whole explanation. Which rows these are stands in E3-b's table.
19. "Rejected": in E4-a a member is "rejected", in MEMBERS a rule. In E4-b an event is "refused". The three are different things.
20. L (a member of the division price) and l (of the shifts) are near each other in E4-b, and T, t and "p shown but not used" as well. I nearly mixed up l and L.

## C. Small friction with the files

21. E4-a names `OWNER.patch` and E4-f `FREEZE.md`. Neither is in the table of files, nor in my folder. Not needed.
22. MEMBERS, line `private-structure`: the common members have no table, only a sentence, and the forms of `available` and `committed_prefix` are in brackets. "The record has all of them in one order" means sorted together. It took me a second look before I put `choice` between `batch` and `committed_prefix`.
23. MEMBERS, `pending_construction` "there is at least one", but `pending_primitives` "there is at least one, or the run stops before the quote" and `pending_arguments` always. Three rules for three like members. Correctly said, easy to get wrong.
24. MEMBERS, `holds_reached`: "`[w,0]` if WorkHold was reached, then `[w,c]` if FullHold was reached". For a read this gives `[[1,0]]`, once. For a work-only event with c = 0 one could think of two entries. The phase table settles it.
25. No example of a whole record. E4-i shows one line and one list of fragments, both of a paid or a certified event. There is no example of the entry line (its `activation` is null while its `paid_event` says 1), a read with pending frames, a structure line or a projection. I built these from the tables alone; for the frames E3-h's example (the paid add) confirmed my reading.
26. The backslash remark for `or` (`bits(left|right)`) is good and was needed.

## D. What I found only in E3's page, and with how much trouble

| What | Where in E3 | Needed for | Trouble |
|---|---|---|---|
| prices of `sub`, `tuple.form`, `length.tuple`, `get.inside`, reads, call, and p, m, h, j, s | E3-b, table and the lines before it | all; 02, 07, 08 | little. E4-b doesn't say in the price section that the old prices are in E3-b |
| exit 0 for a result and a failure | E3-e, "Endings" | 01, 02, 07, 08, 10 | some: one paragraph in a long section |
| how binders are written (`d.c.b0`, `f.r0.entry`), forms of the nodes | E3-a | all | much: the paragraph is dense, and mixes old exclusions with rules |
| when a visit is reached, activation 1 for the entry | head of E3, E3-e | all | little for the first, some for the second; MEMBERS repeats the second |
| how the screen peels lets, reached definitions, rule bodies through the first all-variable head | E3-d, last paragraph | 11 | much, see 1 |
| that several grounds or a document error come before the screen | E3-d | 11 | little |
| that an unmatched call skips the operations around it, writes no cut, and exits 0 | E3-c, E3-e | 08 | some |
| the empty `declarations` list and that `option`, `order`, `truth` are always there | E3-a | 04, 08 | little |

Two statements of E3 contradict E4 and one has to know that E4 wins: "Reserve occurrence entry … Preserve PI's name restrictions" against "A definition and a pattern variable may be called `entry`" (10 and 08); and "Reject … divmod" (E3-a) against the operation. E4's table names both, so I found the answer, but only after reading both.

## E. Checks I made of the text itself

- The SHA-256 of all five files in the table of E4-a, and of E3's descriptor, fit.
- DIVISION's γ and the table's γ give the same for (a,b) = (4,2), (4,3), (8,4): 73, 69, 181. The example's 130 is right.
- E4's descriptor and the tables agree in the rows that I used.
- `01.jsonl` to `04.jsonl`: member names of the division line compared with the example; balances, sums and prefixes added up; sorted, no space, LF at each end. I used a throw-away script that only set the common members and printed JSON; each amount, range, frame and phase list was entered by hand.
