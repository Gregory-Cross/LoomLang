# Remarks on LAYOUT.md after planning programs 4 and 5 by hand

No rule stopped me. Everything below is a gap, a double reading or an unexplained word. **Guess** marks a place where the page didn't settle it for me. **Settled** marks one where the page decides it, but only after thought or against its own wording.

## Questions that touch the two plans

1. **L5, what a jump is.** "A call in last place of the definition in which it stands is a jump" says, read literally, that every call in last place is a jump, whatever it calls. Then nothing would be left to hand over. I read: a call *of the definition in which it stands*, in last place. The next sentence ("every call of another definition") and E3-c ("Jump only to self") support this. Settled. It touches row 11 of program 4 and rows 4, 19, 24 of program 5.
2. **L15, "to which it can hand over".** Is "it" the callee that is replaced, the frame before it, or the waiting call? I took the callee, and "in several steps" as any path of handed-over calls. So behind `root` in program 4 can come b, c or `definition_0`, and the same three behind d. **Guess**, but the only reading that made sense to me. All tables of program 4 from D = 2 on depend on it.
3. **L15, does the entry count as a chain member again?** I let `definition_0` follow as an ordinary frame, with the numbers of `root` (L14 says they are equal), but with no successor, since its only call besides the jump is handed over. `root` itself does have a successor by the same row. The page doesn't say that the successors of `root` and `definition_0` differ; I took it from L6. Settled.
4. **L10, does the root have a temporary?** "Each site that doesn't hand its value on has one." The root has no site around it, so I gave it one of its own. The same for `rules.`. L13 ("the root's value goes out") fits. Settled, but one clause would help.
5. **L10, a choice that hands its value on inside another choice** (u in m; y and y2 under `rules.`). "The cell of the choice comes after the largest number..." sounds as if each choice gets a new cell. I took it for the outermost one only; the inner ones have that same cell, and only their largest number is passed outwards. **Guess** in how the two sentences fit together.
6. **L10, where paths of an inner choice begin.** "The next one before the subject": before the subject of the inner choice, not of the outer. In both programs the two numbers are equal (4; 5), so the plans don't test my reading.
7. **L10, "under rules with the first of all".** First temporary, not first cell of the frame. **Guess**, supported by L8.
8. **L10, what follows a choice.** I'd take the cell of the choice + 1. L9 says this for the variables, L10 doesn't for the temporaries. It doesn't occur here.
9. **L9, the variables of the subject.** g is a `let` in the subject of u, so its cell 2 stays taken and u.b0 gets 3. The bracket says it. But temporaries of the subject *are* used again by the paths and variables aren't. This contrast is easy to miss; one sentence should say it.
10. **L9, a pattern without a variable.** `con order 2 []` gives an empty list and takes no cell. Is a cell kept per parameter? I assumed not. Settled by "at most one in each pattern".
11. **L11, shared cells in `root`.** Is the name `top.cell.1` or `cell.1` in `root`, whose temporaries lose the prefix? I took `top.cell.1`: only the parameter and the temporaries are excepted. "In both prints of the entry `def` is its own name" supports it: "its own" I read as the definition's (`top`), not as `definition_0`. Settled.
12. **L11, the N of `def.cell.N`.** From 0 over the whole frame, parameters included, by L8. The numbering of temporaries starts at 1 instead. Settled.
13. **L11, does an arm variable that nobody reads count as sharing?** I said yes, since the Words give a variable to each arm, read or not.
14. **L7, the ways.** Is row 6 (waits in `root`, handed over in `definition_0`) one way? Yes, by the last clause of that sentence. It took thought, since "handed over" is a property of a print and not of a row. The page could say: a row counts as handed over if any print hands it over.
15. **L7, a waiting call from outside a group.** d is in no group, yet its call (row 22) is a way, because "anywhere in the program" goes by the callee. Row 17 calls d, which hands nothing over: directly `definition_3`. Settled.
16. **L7 and L12, `room`.** I read "none more" as 2 in program 4, without the additional empty cell of L12. L12 speaks only of the `pass` of waiting calls. Whether a waiting call that calls the driver also gets the cell of L12, and how the driver then takes it, isn't said. It appears in no answer.
17. **L7, driver of edition 3.** I assumed `{}` because nothing is handed over. Settled.
18. **L14, the lines.** "Number of times that a line goes from a `case_of` into its subject": does choosing a rule count as well? I assumed not: `rules.` is no `case_of`. **Guess** of low risk. An operand that is a leaf ends the line; a call on the way counts with all its arguments, not with the one that the line passes through. The latter is also my reading of "sum of the numbers of arguments".
19. **L15, D larger than the longest chain, and D = 1.** "At most D frames", so shorter chains count. D = 1 is `root` alone. For the subjects of program 4 the best chain is `root`, `definition_0`, which is short, so the maximum isn't at the longest chain. Settled.
20. **L17, the pile.** (a) I took "no unprinted callee left" to include the definition itself, so top and two wait for the empty pile. (b) "Go through its callers": those already printed are left out; the page doesn't say so (d calls c, and d was printed first). (c) "Largest number that isn't printed" can take a definition whose callees aren't printed (d in program 4). (d) A caller that calls twice counts once. (b) and (d) are **guesses**.
21. **L17, "from the smallest number to the largest, which so is on top".** In program 5 the pile is leaf, one, with one on top. Settled.
22. **L3 and L4.** `first` is about sites with two copies; neither program has one, so `null`. For `written` I took the order of the members in the file ("order of the document"): c, top, b, d. Settled.
23. **L1, "The others follow in the order of the code points of their names".** Clear.
24. **Words, operands of `get`.** "The one or two operands of any other form": E3-a writes `["get",t,i]`; the plan needs that i is a site and not a number. I took it from the program.
25. **A `case_of` without an `else`** (`null`). Neither the page nor QUESTIONS.md says whether `variables` then has an empty list for it. I left it out: y2 has two lists. **Guess.**
26. **L10 with a call that never gives a value.** I gave the jump and the handed-over calls the cell of the site around them, or as a root (t in b, e in c) a cell of their own that counts. The page says so.

## Not explained, and not needed for the answers

- *Ticket*, *set*, *position*, `loom_a1_projection`, *event*, *open a call*, *empty a cell*, *move*: used in L12 to L15 without an explanation. E3 and E4 explain only some.
- [a1.h](../runtime/a1.h) and DESIGN.md, "Self tail calls", are cited and weren't in the folder, so I could not check the columns of a row or that claim.
- L12: "a function of the text has a choice anywhere": does `rules.` count? By the Words yes ("a form with paths is a choice"). Is it the function that holds the call that must have the choice? I'd think so.
- L16: the measured bytes come from a build, so D can't be planned from the page. That the exercise gives D made this harmless.
- L11: with two copies of a `let` (L2) two cells would have the same name. Not said whether that is intended.

## Read more than twice

L10 (most often, for the inner choices), L15 (with the second half of its first sentence), L7 (the sentence on the ways). L5 twice, because of its first sentence.

## Least sure of

1. The tables of program 4 for D = 4 and D = 64. They rest on remark 2, and I assumed the chain `root`, then b and d in turn, and at the end `definition_0` for cells and positions (b is as good for positions, and needed for sets).
2. The cells of the inner choices and with them the number of cells: 8 for top and 8 for two (remarks 5 to 7).
3. The order of the functions of program 4, where the pile is empty from the start (remark 20).
4. The two lists of y2 (remark 25).
