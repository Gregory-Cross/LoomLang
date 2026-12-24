# 3. The next step: the statement, before its proof

PROPOSED. The Lean text is in [statement/](statement): `CText.lean` (reader), `Source.lean` (programs, layout, `accepts`), `Assumed.lean` (suppositions, and at its end `Right`, the statement). When this was pushed no proof existed.

**All of step (a) of the road:** `let`, `tuple`, `get`, `length`, `case`, and one site at both places of a `prim`; written cases of declared choices too.

> `text_right`: for every text and every program p of the larger kind, if `accepts` computes to true, then `Right text p`.

What changed besides the kind:

- **The suppositions speak only of what occurs** (`Machine.At`): a text by the layout for some program, an offer taken, and a state to which the text's own lines have led from the empty frame. This takes the falsehoods away that [02](02-reading.md) found.
- **C's meaning is a definition now, not eleven suppositions.** `Machine.line` says, line by line, what comes next; one supposition, `c_run`, says that the compiled function does this, *or breaks off at a limit* (the stack among them).
- **One new sentence on the runtime:** `r_bind`, the move into the variable of a `let`. The other new forms need none: `r_step` takes price and value of one event from the edition's own table (`LoomE3.Op.event`).
- So 13 suppositions instead of 22, and a definition of 11 lines to be read beside `Stmt.print`.
- **The first copy.** A site at both places of a `prim` has two rows. The runtime counts its visits by the array `first`, the evaluator by the site's name. `Source.tree` demands that `first` gives for each row the first one with the same place, so the two counts agree.
