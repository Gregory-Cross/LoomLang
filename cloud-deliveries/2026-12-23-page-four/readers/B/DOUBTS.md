# Doubts

I read E4/EDITION.md, MEMBERS.md, DIVISION-PRICE.md, both descriptors (of E3's only the entries that mention B14, bare nones or unmatched calls) and E3/EDITION.md. I did not open PROGRAM-INPUT.md, because the page says it fixes only the byte named in a refusal. All hashes of table E4-a match. My printer gives the division line of E4-i byte for byte; that check was made after I had read the example, so it tests the printer more than the page.

I reached one answer for every value. Points A1 to A4 could make two careful readers write different bytes.

## A. Two readings, or words against each other

1. **S and the zero mark** (start 05). E4-b: "S is that set": "which constructions its **headers** leave possible". But "Words" puts the *zero mark* into the header at width 1. In 05 x = 1 has width 1 and its mark says "not 0". So the headers exclude the point 1.
   - Reading 1 (the sentence): S is only the interval 33..64, D is 32..63, the class is `short`.
   - Reading 2 (the table): point 1 and interval, class `undetermined`.
   - I chose 2: "as in this table", the INFERENCE says "operands of these **widths**", and the last example has the point for x = 1. Only the example made me sure. `mul.natural` with min(a,b) = 1 has the same trouble. Remedy: say "its widths" and add that the zero mark is not used here.
2. **"none" in the table of names** (start 08). "the empty tuple, if the start uses **none**" and "the admitted none, if the start uses **none**". The admitted *none* is itself a value.
   - Reading 1: the start uses no value equal to this one.
   - Reading 2: the start uses the value none.
   - I chose 1, because the rows before say "if the start uses its own". It is worst for the empty tuple. Remedy: "if the start uses no such value".
3. **Does a pattern make the start "use" option.0?** (08). The text lists offered, `builtin_pool`, literals and what is inside. A pattern `["con","option",1,…]` is not in the list, so I said no and wrote `["builtin","none"]`. The list looks complete, but doesn't say "only".
4. **`primitive` at a stop at `hold`** (12). MEMBERS: "`add.natural` and `sub.natural` keep their route", all else "unreached". This is clear, but E4-a's "No other member of an old operation changes" and "the seven do so too" made me look for the same with the seven. I followed MEMBERS.
5. **"A *row* is one line of table E3-b or E4-b."** This isn't true of table E4-b: `shr.natural` has two lines, `or` and `xor` share one, seven wrong kinds share one. Counted by lines I get 10, not 16. I took a row to be a name with a dot.
6. **"A run that ends **so** has exit 0"** (E4-e). "So" may mean an interruption, a refusal, or both. For a result and for an unmatched call (01, 02, 07, 08, 10) this page gives no exit at all. I took 0 from E3-e, "Endings". This is the only place, and the exit is what one compares first.
7. **The final line feed of a start.** The twelve files don't all end alike (01 to 09, 11 and 12 end with `}`). E4-a allows this, "may stand … after it". But "The standard input of an image keeps its own framing (E3-a)", and there "missing LF within bounds" is invalid (2). So the same file could give exit 2 with an image and a full record with the evaluator, unless somebody adds the LF. I took the evaluator's side. The page should say who adds the LF.
8. **S and D when the refusal is for construction** (03). S is defined for every sized row, and for a far shift the set is known. But only "A refused WorkCheck of a sized row writes down" it. So `width_evidence` isn't written in 03. I am fairly sure. "it is written in no other fragment" would help.
9. **The last phase of 03 and 12.** The member `phase` is ConstructionCheck or HostStop, the last fragment is Release. MEMBERS is clear. In E4-b "phase" is used for both, and HostStop isn't in the table of phases at all, only in E4-e.
10. **"WorkCheck, passed, and refused for a row that is not sized"** against E3-b's "Check pairs before holding, or work alone for work-only events". Whether a call or a read has WorkCheck or PairCheck follows only from "every other row that has events" in E4-b. It is right, but one arrives there by exclusion.
11. **`deficits` in a certified stop** (05). The list says "[`null`, d] with the same d", and d is `null` if D has more than one number, so [null,null]. The example shows only [·,0] in its evidence, and its event line isn't printed. No example shows a certified stop with D in two pieces, which is the harder case: I had to build `{"minus":1,"plus":1,"power":5}` from the words. The words sufficed. "This holds … also if the number would be small" was needed.
12. **`minimum`** (05, 04). "the least number of D" and, for the certified stop, "the point of D if there is one". Both give 0. No conflict.
13. **`K` for `divmod.short`** (06). Table E4-b defines K only "For a funded division", as a−b+1, which would be −1 here. The record's K is another one, `max(1, a−b+1)`, given in one sentence after the table. The same letter has two definitions; for a short division I took 1.
14. **`p` for `divmod.zero`** (07): "shown but not used". Clear.
15. **`L`** is shown in the record and used nowhere. I looked for a use and found none.
16. **"Else a committed event forms its values anew"** (E4-b) with "In ⟨0, x⟩ of a division by zero the first slot is the standing zero" (E4-c). Read alone, the first could mean that the zero in ⟨0, x⟩ is formed too. E4-c settles it: one value, one number. In 07 I hold on to that. Then `["canonical","natural-zero"]` stands in a record whose `start_context` has no `canonical_zero`. The page says so, and without that sentence I should have doubted it.
17. **"at a live site"** (11). "Live" is not defined in E4 nor in E3's words. E3-d describes it by a procedure ("Follow calls at live sites to a fixed point"), and contract 132 refers to lines of REF, which I don't have. In 11 the site is the root, so there is no doubt here. For a site in a branch that is never taken I should have to rely on "regardless of predicted outcomes".
18. **What exit 2 of 11 is.** The screen is neither a document error nor a ground, but gives the same exit and no line. What is said outside the record isn't fixed for it.
19. **`entry` as a name** (08, 10). E4-a allows it in bold for a definition and a pattern variable. E3-a says "none of them `entry`" only of parameters. So there is no conflict, but one must check that E3 forbids nothing. In 10 the site of the first event is `entry.entry`, and MEMBERS does not mention that this can occur.
20. **`available` and `selected_debit` when the selected visit is the second of a site** (04). "right after the selected event's Commit": [30,2]. Clear.
21. **Selection under ordinary.** It is echoed in `start_context` "under both observers". Clear, but I looked for it a while.
22. **The frame of a site used twice** (04, 07). `child` is the same text for both positions, and only `position` tells them apart. This follows from the tables; no example shows it.
23. **`pending_*` in the event's own line** (06, 08). "The event itself is never among them". Clear. That `pending_primitives` is left out if empty, while `pending_arguments` is always there as `[]`, is easy to get wrong. The column "When" says it.
24. **E4-i against the rules.** I found no difference in the values that I recalculated.

## B. Words used before they are explained, or not explained

- "*h(v)*" is explained in "Words", but the prices s+j+1 and h(v)+2 stand only in E3-b.
- "*committed event*" and "*formation*": formation is defined in E3-c, though "Words" uses "form" in the entry on names ("the value option.0(⟨⟩) that every start has").
- "*bare none*" is used in E4-c ("not as a bare none") and is defined only in MEMBERS under `origin`.
- "*purchase*" in MEMBERS under pre-entry is from E3's first paragraph.
- "*activation*", "*visit*", "*priced site*" are only in E3's first paragraph.
- "*screen of B14*" in E4-d is the name of an entry of E3's descriptor. The three sentences after it say what matters.
- "*ground*" is used in E4-a and explained nowhere in a sentence; E3-d's table shows what it is.
- "*step schedule*", "*schedule*", "*price*" are well kept apart.
- MEMBERS uses "supplied", "obtained" and "paid" for the same step. I read "obtained" as "its value has returned".

## C. Found only in E3's page (or nowhere in E4), and the trouble

| What I needed | Where in E3 | Trouble |
|---|---|---|
| Prices of entry, literal, local, call (1/0), tuple (s+j+1 / j+1), length (1+bits(j) / bits(j)), get.inside (2+bits(i) / 0), sub | table E3-b | little: one table. But E4-b never says "the prices of the 25 old rows stand in table E3-b" at its own table; E4-a says only that they are kept |
| p, m, s, j, R and T of the old rows | the paragraph above the table and in its last column | some: they are scattered; "+2(m+1)" of `sub` has no name in the record |
| Syntax of sites and binder names (d.p, d.l, d.c.b0, f.r0.x) | the middle of the long second paragraph of E3-a | much: about 40 sentences without a list, with rules that E4-a has replaced standing among them |
| Exit 0 for a result and for a failure | "Endings" in E3-e | some, see A6 |
| Coverage of `case_of` with no branch and with else (11) | E3-d, "If resolved and without else" | some; needed to be sure that 11 has no ground, otherwise its answer is one pre-entry line and exit 0 |
| Order: document, grounds, screen | E3-d; E4-d repeats it | none |
| "peeling any sequence of let bodies" | E3-d; E4-d repeats it | none |
| A visit of a site reached inside its own operands | first paragraph of E3 | little, not needed here |
| That a call pays before its rules are tried, and has no second entry | table E3-b and E3-c | little; MEMBERS' order of lines says the same |

Hardest to use: E4-a's table of changes. It quotes sentences of E3 that one must find in paragraphs of 30 to 50 sentences. I followed it only in part, and trusted that MEMBERS replaces the rest. E3-e still holds beside MEMBERS where the table doesn't name it (for example the paragraph "Use [work,construction] for all pairs"). So the same thing is said twice, and a reader can't tell without comparing whether both agree. Several of these paragraphs cite lines of REF that I can't see. I needed none of them.

## D. What I didn't check

The answers for 01–04, 07 and 10–12 are values only, not whole lines. Of the rules for texts and names (E4-a) I checked only what the twelve starts use. I did not compare E4's descriptor with the page row by row; the rows that I used agree.
