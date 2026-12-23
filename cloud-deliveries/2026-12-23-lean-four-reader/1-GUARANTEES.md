# 1. What a borrowing command must guarantee

Written from the task text alone, before opening the branch of the author, `Borrow.lean` or `PLACE.patch`. All lines are PROPOSED: requirements and guesses about faults, not findings.

"Old" is the text borrowed from, "new" the module that borrows. "Retype" means that the old declaration is elaborated again (its source text, in the new place), as against sharing the already compiled constant.

## Guarantees

- G1 **Whole or loud.** Every declaration of the old file is either taken, or named as replaced, or named as left out. Nothing vanishes silently.
- G2 **No idle exception.** A name listed as replaced or left out must exist in the old text, and a listed replacement must really be there in the new text. A misspelt or outdated exception stops the build.
- G3 **Same words, intended meaning.** Each identifier in a retyped declaration resolves to the new counterpart if there is one, and otherwise to the old constant only where that is stated. The danger is a reference that silently lands on the old constant and still typechecks.
- G4 **The old text is the reviewed text.** The bytes read are the ones pinned; a change of the old file stops the new build, or is at least reported, and never passes as "nothing changed".
- G5 **The build knows its inputs.** If the command reads a file, the build tool must rebuild the new module when that file changes. A `.olean` made from an older text may not be reused.
- G6 **No error swallowed.** Any elaboration error in a borrowed declaration is an error of the borrowing module: exit code nonzero, no `sorryAx`, no messages dropped, and a parse error does not cut the tail of the file off.
- G7 **Context carried.** `namespace`, `section`, `variable`, `open`, `universe`, `set_option`, `noncomputable`, `mutual`, local notation and local attributes act on the retyped declaration as in the old file.
- G8 **Attributes and instances.** `@[simp]`, `@[inline]`, `deriving`, instances and their priorities exist in the new place on the new constants, and the ones of the old place do not interfere.
- G9 **Nothing brought along.** No axiom, `opaque`, `unsafe`, `implemented_by`, `native_decide` or `sorry` enters by borrowing without being seen by the axiom audit; the audit covers borrowed and generated names, not only written ones.
- G10 **Statements are readable.** A reader can print or generate the whole new text, and there is a check that it equals what Lean elaborated.
- G11 **Order.** Taking part of the old file before and part after a new declaration keeps the dependency order; a replacement placed too late must not leave earlier borrowed users bound to the old meaning.
- G12 **Same everywhere.** Paths, line endings and working directory do not alter the result: CRLF, a missing file or another current directory give the same text or an error.

## Ways it could go wrong, each with the test I will try

| | Fault | Expected of a sound command |
|---|---|---|
| T1 | an old name means something else in the new place (new declaration shadows it, same shape) | stop, or it is the wanted replacement and is named |
| T2 | an old name resolves back to the old constant because the new one is missing | stop |
| T3 | a notation or macro defined differently in the new place | stop or be stated as a limit |
| T4 | an attribute (`@[simp]`, `@[reducible]`) lost or doubled | later proofs stop, or stated |
| T5 | an instance: old one lost, or another one found first | stop, or stated |
| T6 | a declaration silently left out: misspelt exception, new declaration in the old file, end marker missing | stop |
| T7 | an axiom or `sorry` in the old file | the audit stops |
| T8 | stale compiled file: old text changed, only the new module built | rebuild |
| T9 | old text changed so that it still compiles (a price changed by one, a weaker statement) | a pin stops it; the build alone cannot |
| T10 | parse error in the middle of the old file | stop, not a short file |
| T11 | an error inside a borrowed proof | stop with nonzero exit |
| T12 | `private`, `local`, `mutual`, `where`, doc comments, multi-line `open … in` | kept with their declaration |
| T13 | a replacement given whose statement is weaker than the old one | cannot be caught by the command: must be visible to a reader |
| T14 | the same old name replaced twice, or borrowed twice | stop |
| T15 | CRLF text, or another working directory | same result or stop |
| T16 | a substitution of text (if there is one) that hits more or fewer places than meant, or a string or comment | exact count demanded |

A command that shares constants instead of retyping them avoids T1 to T5, but then cannot extend an inductive sort (seven more operations), and every theorem by cases must be proved again. So I expect retyping, and G3, G5 and G9 to be where the risk sits.
