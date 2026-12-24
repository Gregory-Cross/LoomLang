# Remarks on LAYOUT.md after planning three programs by hand

"Affects" says whether an answer in a plan file depends on the assumption. G = I guessed.

## Places where the page is silent, ambiguous or uses an unexplained word

1. **L6, L7 (G, affects plan 1 and plan 2).** The entry is printed as `definition_0` "if any call of the entry is no jump". Must something call it? In programs 1 and 2 nothing calls the entry, so `definition_0` is dead text. In program 1 `group_0` is dead too: nothing waits for `main`, and `done` hands nothing over, so `root` calls `definition_1` directly. I followed the words: both are printed, `group_0` = {0, 1} with the one way [6, 1]. The page should say that this is meant, or restrict the condition.
2. **L7 (G, affects all `ways`).** "Its ways are ... the calls". QUESTIONS.md wants pairs of row and definition, and the page doesn't say which definition. I took the callee, not the definition where the call stands.
3. **L7.** Is a definition that is joined with nothing a group of one, with a driver? The text is "Join any two ...; the definitions that are joined with each other are a group". I assumed not: `f` in program 3 has no driver. Affects plan 3.
4. **L7 with L6.** Row 6 of program 1 is handed over in `definition_0` and waits in `root`. Is it a way? I assumed that it is, because it is handed over in one of the two prints, and that a row that stands in both prints (row 3) is one way, not two.
5. **L7 with L2.** Do both copies of a doubled call count as ways? I assumed yes, since each has its own row (program 3: rows 2 and 6, 4 and 8).
6. **L7 with L12.** Both speak of an array `pass`: the driver's and that of a waiting call. L12 gives "one cell more" to the second only. I assumed that `room` has no extra place, and that the extra cell is not a cell of the frame, so it counts neither in `cells` nor in `tickets`. "In a body with a choice": is that the whole function, also for a waiting call outside the choice? I assumed the whole function. No answer asked for shows it.
7. **L17 (G).** "Put ... on a pile, by numbers": from small to large, so that the largest is on top? Or the smallest on top? I assumed pushing from small to large. In these three programs no two are ever pushed at once, so no answer depends on it.
8. **L17.** Does definition 0 take part in the procedure? "`definition_0` right before `root`" fixes its place, but it can also be a callee that keeps others off the pile (program 3: `h` calls `f`). I assumed that it takes part and that its text is put at the end. In these programs both readings give the same order. It isn't said what "printed" means for it if it comes off the pile early, or if `definition_0` isn't printed at all.
9. **L17.** "Every call counts, jumps too": then a definition that only calls itself isn't "without calls" and can never be put on the pile by its callers, since it is its own unprinted callee. It is printed only when the pile is empty. I read it so (`sum`); the result is the same here.
10. **L10.** Does a site in last place whose call is a jump or is handed over have a cell? Nothing is ever written there. By the words it has that of the site around it, so I gave the cell of the root. QUESTIONS.md asks for "the cell into which the site's value goes", which for such a call is none. Affects the rows of `h` and `g` in plan 1, `next` in plan 2, `q` and `t` in plan 3.
11. **L10.** Does a definition whose only end is such a call still have a cell for its root (`even`, `h`)? By the words yes. I counted it in `cells`, so also in `tickets`.
12. **L10.** "Hands its value on" is defined for the site directly around. For nested cases (`next` in `inner` in `again` in `rules.`) I followed the chain up to the first site that has a cell of its own.
13. **L10.** "The number at which its subject began", if the subject is a `case_of` itself (program 3, `k` around `j`): I took the first number used anywhere in the subject's tree, that of `a1`, not the cell of `j`. For a `case_of` without arms, only with an `else`, I applied the rule unchanged.
14. **L10.** Nowhere is it said outright that a temporary's number isn't used again outside of choices. L9 says so for variables ("Else no cell is used again"). I assumed the same for temporaries.
15. **L11.** The temporaries' `t1` counts from the first temporary, not from cell 0. I assumed so. It is also unsaid what a site's variable is called in `root`. I assumed `def.site` with the entry's own name (`main.r`, `start.w1`, `start.cell.1`), so that only parameter and temporaries differ from `definition_0`.
16. **L11.** Do variables that nobody reads count in "a cell that two or more variables share"? "Words" says that an arm has one, "read or not", so I counted them (`odd.cell.2`, `start.cell.1`).
17. **L9.** An arm's variable is numbered "before the arm", so also before a `let` in the arm. For a rule "in the order of the parameters": inside one pattern with several variables no order is given. No program here has one.
18. **L3.** What does `first` have at row 0? I put 0. "If a site has two copies" I read as: if any site of the program has, else there is no array at all.
19. **L3 with L2.** The site is `rules.`, with a dot at the end (in the sentence it looks like a full stop). I wrote it with the dot. Its operands are the bodies in the written order of the rules. "Operands" in Words doesn't list this form.
20. **L14.** "The largest number of calls on one *way*": *way* is a defined word of L7 with another meaning. I read it as a path in the tree. Is the root itself counted if it is a call? I assumed yes (`h` in program 3: sets 2, positions 3).
21. **L14.** Subjects: a definition by rules has no `case_of`, so the matching of rules counts 0. I assumed this although a choice is defined as either form.
22. **L15.** Is the frame of `root` counted with the same needs as `definition_0`? I assumed so, also with calls that wait in one and are handed over in the other. In `root` the call to `done` waits, so `done` is a possible second frame.
23. **L15.** "Or any definition to which that callee can hand over": in place of the callee, not besides it. I read it so. Do chains shorter than D count? "At most D" says yes. It matters for `subjects` of program 3 at D = 3: 2, from the chain `root`, `g`.
24. **L15.** Why `tickets` has cells + 1 places isn't explained (does ticket 0 mean "empty"?), nor what ticket, set, position and subject are at run time. I just added 1.
25. **L16.** D is at least 64, so the tables for D = 1, 2, 3, 5 can't occur by the page. I applied L15 to them all the same.
26. **L5.** What of a call of another definition in last place in edition 3? It waits ("in edition 3 none is", "any other call waits"). Clear, but it took me a moment. No program here has one.
27. **L4.** "In the order of the document": definitions as written, not as numbered, and within each the sites as members of `sites`, not as the tree goes. I read it so. For a literal with two copies its row is that of the first copy (program 3: 3).
28. **L13.** "Event", "opened" and "goes out" aren't explained in the page. "Event" stands at the head of the edition. "The variables from the inner to the outer" leaves open where an arm's variable stands next to a `let` in it. No question here asks for the steps.
29. **Cited pages.** `a1.h`, `DESIGN.md` and the emitter aren't in the folder, so I couldn't look up the columns of `node`. No answer needed them.

## Rules that I read more than twice

L7 (above all the sentence on ways), L10, L15 and L17. L6 I read again together with L7 because of the dead `group_0`.

## Answers that I am least sure of

- `group_0` in plan 1, and with it the first name in `order` there.
- `definition_0` in plans 1 and 2, which nothing calls.
- The second number in each pair of `ways`.
- The cells given to calls that jump or are handed over.
- Tables of program 3 at D = 64: 481 cells = 32 frames of `f` (10 each) + 31 of `h` (5 each) + `g` (6) as the last; sets 128; positions 192; subjects 2.

The JSON was typed from the hand plan. A script only wrote it out and checked that it is well-formed.
