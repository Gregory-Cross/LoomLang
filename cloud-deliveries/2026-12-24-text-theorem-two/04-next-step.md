# 4. The next step, done: step (a) of the road, all of it

Files: [lean/](lean), the same as [E3-text.patch](E3-text.patch), which adds the folder `reference/lean/E3-text` to the base 8ba9ad83 and **takes the place of the patch of the delivery before**. It needs only `reference/lean/E3`. PROPOSED, nothing for main.

## What it says now

> Let T be a text (characters) and p a program with one definition and one parameter, whose body is made of the parameter, literals, `let`, `add`, `sub`, `compare`, `tuple`, `get`, `length` and written cases, one in the other to any depth; one site may stand at both places of a `prim`. Let `accepts T p` compute to true. Then for every computer that has the 13 properties of `Assumed`, every pool with p's literals, every input, allowance and schedule for which the runtime takes the offer: if the image ends with exit 0, its record is that of p's run in `LoomE3`; and unless a limit of the computer is met, it does end with exit 0.

`text_right` in [Right.lean](lean/Text/Right.lean); the statement is `Right` at the end of [Assumed.lean](lean/Text/Assumed.lean). It was pushed without a proof first ([statement/](statement), [03](03-statement.md)). **One thing changed since then:** the text's column `profile` may be `a3a-pair` too (a line in `CText.lean`, a parameter of `Source.tree`), since 178 real documents have it. The suppositions and `Right` are byte for byte those that were pushed.

## What was mended first

| Found in [02](02-reading.md) | Mend |
|---|---|
| Suppositions false in states and for texts that never occur | They speak of a text by the layout and of a state that the text's own lines lead to (`Machine.At`). Weaker suppositions, so a stronger theorem |
| The stack of the machine | `c_run`: the function does its lines, *or a limit is met*. The word `limit` names the stack and the longest line |
| The example machine meets no limit | [Model.lean](lean/Text/Model.lean): for each machine of a family all 13 hold. One never meets a limit and ends with exit 0 on every accepted text (proved). The others meet one before any event you like, in three ways; the third writes a whole record that is another, as the real runtime does when storage is refused |
| Nothing protects `plain` | The audit gives `accepts` the layout's own text for a program with a name that holds a quotation mark, a backslash, a line break, `/*`, `??/` and five more: refused each time |
| `print`'s columns were believed | [panel2.py](tools/panel2.py) with [dump.c](tools/dump.c): GCC compiles the text and prints rows, arrays and image; equal to the characters' for 32 texts, and seen to differ with two columns exchanged |

Of the 22 suppositions 12 were C's meaning. They are now a **definition**, `Machine.line`, 12 cases, each under the C line that it stands for, and one supposition. Still to be believed: that the definition says what C says. On the runtime there are 12, the old ones and `r_bind`: "`a1_bind(r,&f,i)` takes the value of a full cell into the empty cell of the variable, pays nothing, and gives true, or a limit is met". Price and value of one event come from the edition's table (`LoomE3.Op.event`) and are supposed of `a1_step`, not proved.

## How the proof goes

An induction over the body, with a list of operands beside it. Two sentences carry it: *a form finds the cells of its own variables and all cells from its first temporary on empty, and leaves them so, but for its value in its last one*; and *each variable in scope lies in its own cell below*. That the run returns only one thing (`Leads.one`) is proved now, not supposed.

| | before | now |
|---|---|---|
| Lines in `Text/` | 1,252 | 1,997 |
| of them the proof (`Tree`, `Right`) | 440 | 801 |
| Suppositions | 22 | 13, and a definition of 12 cases |
| Build and audit from nothing | 44 s here | 70 s with `leanchecker` ([log](logs/fresh.txt)) |
| Axioms | Lean's three | Lean's three, 337 theorems |

## Four real texts

Written by the emitter, not touched; `accepts` computed by the kernel ([Real.lean](lean/Text/Real.lean)); the audit reads the documents with edition 3's reader and finds these programs.

| | Program | From |
|---|---|---|
| `shelf` | x + 2 | `examples/01-add-and-budget`, **the only one of the shelf that fits** |
| `zero` | let n = 1 − 1 in ⟨compare(n, 1 − 1), 1 + 1⟩ | the frozen `editions/E3/mixed/ZeroSeed.json` |
| `shared` | y + y, y one site: let y = p in c + c, c one site | the frozen tests of edition 3 |
| `whole` | let r = x + x in ⟨get(⟨r, 1⟩, 1), length(⟨⟩), mark.2(r)⟩ | mine: every form at once |

## Measured, not proved ([log](logs/panel.txt))

- 320 random programs of the kind (0 to 13 operations, all forms, sites in random order): `accepts` takes the emitter's text 320 times.
- 36 images (GCC 13.3, Linux; the four real texts twice, so 32 programs) and 1,152 runs under both observers, among them stops of the host at second and third visits of a copied site: every record equals the evaluator's **byte for byte**. 34 of these runs are a report (the selection named a `let`), so they aren't runs of `root`.
- The Lean run of the theorem against the evaluator: 576 starts, 3,750 events, no difference.

## Thirteen changes planted ([log](logs/faults.txt))

Six in a text (a macro on top, the variable filled too late, emptied too early, another alternative, a copy with its own count of visits, `get`'s operands exchanged), two in the reader, one in the layout, two in the statement, two in the suppositions. **13 of 13 noticed where they are due**, among them the two that the delivery before let pass.

## How much of our sets it covers ([log](logs/cover.txt))

Counted are start documents and, in brackets, different programs, of those that the emitter turns into a text.

| Set | with a text | before | now |
|---|---|---|---|
| the shelf, 14 programs | 12 (12) | 1 (1) | 1 (1) |
| `docs/start` | 8 (5) | 2 (1) | 2 (1) |
| edition 3: `tests/documents` | 268 (179) | 60 (16) | 126 (63) |
| edition 3: `mixed`, `prices`, `gaps`, `derived` | 182 (84) | 0 (0) | 168 (70) |
| `contrib/second-set` | 69 (30) | 29 (11) | 64 (26) |
| **all** | **539 (305)** | **92 (28)** | **361 (156)** |

So 67 of 100 documents and 51 of 100 programs. **But of the shelf, the programs that somebody would want to run, one of 12.** Why not the others: more than one definition (9), `case_of` (2). In all sets together: more than one definition 111 documents, `case_of` 52, names with other signs 13, and two that the small reader of `textcheck` doesn't follow. "Covered" means that the compiled `accepts` says yes, not the kernel.
