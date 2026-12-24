# 4. The road to calls, choices and rules

**My choice: the second plan, with one change.** Read the C text by a proved reader. Don't prove that the emitter always writes the right text; let the kernel (or the same function, compiled) decide for *each* text whether it is the one that the layout asks for, and prove once that this text is right. The first step of it is done ([05](05-first-step.md)).

Sizes: SOURCE are lines counted here (`wc -l`, comments included); what a plan would need is INFERENCE from them. Measures: the evaluator's core `E3/LoomE3` 3,699 lines, its names of values `Names` 3,115, the shelf's program 09 `Walk` 1,934, program 11 `Planar` 846.

## Plan 1: grow 0619 kind by kind

- **First finished result.** One addition is there. Next a nested sum. Then each kind needs its own macros.
- **Size.** The side of the evaluator is cheap: `LoomE3` has its lemmas already. About 300 lines for `let`, tuples, `get`, `length`, `case`; 1,500 with calls and rules.
- **Still trusted.** That the emitted text means the list of macros. This is the whole question, and it grows with each kind: with choices and calls the macros must say which cell is used again, which frame returns to whom.
- **What would make it fail.** Nothing, and that is the trouble: a wrong emitter disturbs no proof (seen five times in [02](02-what-0619-says.md)). It would be a second account of the evaluator.

## Plan 2: the page's layout proved right, the C text read by a proved reader

- **First finished result.** For a program made of the parameter, literals, `add`, `sub`, `compare`, nested to any depth: a text that the reader accepts writes the run's record. **Done**, about 1,250 lines of Lean, 440 of them the proof.
- **Next, in this order.** (a) `let`, tuples, `get`, `length`, `case`, and one site at both places of a `prim`: the same proof with a list of operands and with variables (L8, L9; L2). About 400 lines. (b) `case_of`: the paths use cells again (L9, L10), so "all cells from n on are empty" becomes "no cell that is still to be filled is full". About 600. (c) Calls: the text gets several functions; C's meaning of a call and of a frame joins the suppositions; the proof goes by the evaluator's steps, no longer by the expression, since a program can call itself. This is the hard piece, 1,000 to 1,500, like `Names/Invariant` with `Faithful` (807). (d) Rules, once calls stand: 400. (e) Edition 4's calls that are handed over (L5 to L7): 600, last.
- **Of the 17 rules of the page** the first step uses L1, L3, L4, L8, L10, L11, L13, L14, L15, each only as far as this kind needs it. 0616 marks most numbers as free. In this plan that costs nothing: another layout is refused, never wrongly accepted.
- **Still trusted.** What C means for the forms used, GCC, and what each runtime function does in one call. All stand by name in one Lean file.
- **What would make it fail.** A supposition that is false of the real runtime. The panel in 05 would show it, not the proof. Or a layout that changes every month: then `Source.tree` must follow each time. The page LAYOUT.md already asks for that order.

## Plan 3: no text; a proved checker compares one run's record with the program

- **First finished result.** A Lean function that prints the whole record of edition 3 (section E3-h: fragments, accesses, waiting operands, frames), and the check "is this file equal to it?". Without calls it is a smaller job than plan 2's step (b): the program of 0562 that prints such records has 180 lines of Python; with the proof that the printed events are those of `Runs`, 800 to 1,200 lines. `LoomE3` gives events and end, nothing of the rest.
- **Still trusted.** Almost nothing: that the definition of the record says what the page says. Not GCC, not the runtime, not the machine.
- **What would make it fail.** Its price: the check is a run of the evaluator, so each compiled run is done twice, the second time slowly. It says nothing of the next input. And 0562 met a record of 182 MB.
- It is the best *test* of the runtime, and it closes the gap that plan 2 leaves on the right side (the members of a line). So it is a good second road, not the first.

## Why plan 2, changed

- Only it speaks of the emitter's text *before* a run, for all inputs, allowances and schedules at once. SOURCE: the text doesn't depend on them (compared; `tools/panel.py` asserts it for each start).
- "Prove the writer right, then prove that the emitter agrees" has a second half that nobody can do: the emitter is Python. Checking each text costs a few seconds in the kernel and milliseconds compiled, and it covers every emitter that there will ever be.
- What the old plan calls "the second writer is right by the page's rules" remains as the theorem: `Source.tree` *is* the page's layout for this kind, and `text_right` says that it is right.
