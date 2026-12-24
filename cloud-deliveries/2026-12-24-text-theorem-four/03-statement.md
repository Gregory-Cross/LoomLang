# Calls: the statement, before its proof

Written 2026-12-24T19:50:27Z. PROPOSED. [statement/](statement) has `CText.lean` (reader), `Source.lean` (programs, layout), `Assumed.lean` (suppositions; `Right` at its end). No proof of it exists while this is pushed. SOURCE, run here: with this layout `accepts` (compiled) takes the emitter's text for 225 of the 305 programs of our sets, before 173, and for 9 of the shelf's 14, before 3.

> `text_right`: if `accepts D text p` computes to true, then `Right D text p`, for programs of any number of definitions, each with parameters and a body without rules, that call each other and themselves in any way.

**D** is `A1_DEPTH`, the build's largest number of frames. It isn't in the text. So `accepts` gets it, and asks that the four tables have room for every chain of D frames (L15); `Right` speaks of computers whose build has this D.

**The lemma, by the evaluator's steps.** For every definition F, every balance with W work, whatever waits (k): let a function for F stand at the label `body:` with the values vs in its parameters and nothing else in its frame. Then one of three things holds.

1. It comes to the lines behind its body. The value v lies in its last cell, the parameters hold some values, all functions below are as before, the work is no more than W, and `run ⟨.transfer F vs, k, ..⟩ = run ⟨.ret v, k, ..⟩`.
2. It stands behind its own `stop:`, after a limit or after the line that says this run's end.
3. The run is `malformed`, which no admitted start is.

The induction is over W, so **recursion costs nothing of its own**: a call pays 1 before its body begins. For one form, `Form.beside` has an outcome type from the start: *a value*, or *the next call* (the arguments ws lie in the parameters, less work is left, the function is at `body:` again), or the end. Edition 4 would add a third way to hand a call on.

**What is supposed that wasn't** (16 before, 24 now):

- C, two: `c_enter` (the block that calls: `pass` gets the values, the cells are emptied, an empty frame begins) and `c_leave` (the frame below is there again).
- The runtime, six: `r_call` (a call's payment, by `a1_step` and `a1_tail`), `r_open`, `r_receive`, `r_close`, `r_return`, `r_jump`.
- `r_exit` is split into two halves, `r_exit` and `r_done`, and both together ask less than the old one.

Changed:

- **`c_run` asks for less.** Before: the run returns what its lines return. That also said that the lines come to an end. Now: *if* they lead to a return, the run returns just that. The proof shows that they do.
- `r_guard`: before, no text could meet the stop "stack guard". Now: this stop is a limit.
- `Memory` has the frames that wait (`below`); `Machine.At` has the open functions with the lines that each has still to do.
- `first`: two rows are one site if definition *and* occurrence agree. Before, the joined name was compared; with several definitions `a.b`+`c` and `a`+`b.c` would have been one.
