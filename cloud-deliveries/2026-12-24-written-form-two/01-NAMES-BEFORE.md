# Two rules for names nobody writes, from before the design was opened

PROPOSED. Written at 8ba9ad83 from `docs/start` (WRITE, RECORD, SHEET) only; the delivery under review had been listed by file name, and none of it read. The next commit is the first after reading it.

A part's name matters in three places: a stop says `main.sum`, a record line says `site`, and a proof about a run speaks of both. The price doesn't depend on it. So a name should be findable by a person, and should change only when the part it names changes.

**Rule P, the place.** Go up from the part to the nearest one the writer named, or to the definition. The name is that name followed by the way down: `total.left`, `total.right.arg2`. The way uses the roles that the grammar already has (left, right, arg, subject, branch, else, value, body, field).

**Rule K, the kind and the count.** The name says what the part does, and counts: `add`, `add2`, `read-n`, `read-n2`, `call-times`. The count goes through the definition in the order written.

| Edit | Rule P | Rule K |
|---|---|---|
| Insert an argument, field or branch | later neighbours and all below them shift | later parts of the same kind shift, in the whole definition |
| Move a part | it and all below it get new names; the rest stays | its own kind may be recounted between the old and the new place |
| Wrap a part in another | the part and all below it get longer names; the rest stays | only parts of the wrapper's kind that come later |
| Rename a parameter | nothing | every read of it |
| Name a part that had no name | all below it, down to the next names | later parts of its kind |
| Rename a definition | only the definition's half of the name | the same, and every call of it |
| Edit in another definition | nothing | nothing, save calls if the definition was renamed |

Where they differ: P breaks downwards, K breaks sideways. A person can stop P's break by giving one name, and then everything below hangs on that; nothing but naming each part stops K's. After an edit P's old names mostly cease to exist, which one notices; K's old names mostly still exist and mean *another* part, which one doesn't. That silent shift is what I would fear most for a proof. P has it as well, but only among the arguments of one call, fields of one tuple or branches of one choice. K is the nicer one to read: `read-n2` says something, `right.arg2.left` doesn't.

A third, left out: a digest of the part's content. It survives moves and wraps, but every change inside renames all the parts around it, two equal parts still need a count, and nobody can read it.

**My lean before reading: P**, with the names readable by their roles, and with a mark in them that a writer can't type, so that the two kinds of name can never meet. The writer's cure for a long name is to name the part.
