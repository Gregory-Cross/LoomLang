# Questions about the event record

For Gregory. While I wrote the event record I noted eight places where the pages seemed to leave a
choice, and a review of it added the last two. The pages answer six of the ten. In 4, 8, 9 and 10
something stays open for edition 3. The pages of edition 4 answer these four.

A *record* is the lines of JSON that an evaluator writes for one start and one observer. A *root* is
the offered value, a literal of the program or a label of `builtin_pool`. E3 is
`compiler/m2/editions/E3/EDITION.md`, PI is `reference/ocaml/PROGRAM-INPUT.md`, and the number is the
line, the same at the freeze (`9ea8072cd197`) and at `8ba9ad834246`. `FREEZE.md` and
`docs/start/CHECK-A-RECORD.md` are newer than the freeze commit, so their lines are those of
`8ba9ad834246`. On main at `24500252`, PI 143, 147, 230 and 232 stand ten lines lower. *Contract n* is
the entry *n* of `contract` in `descriptor.json`, and *README* is that of the tests. The other words
are those of E3. A quote is SOURCE, the answer drawn from it is INFERENCE, and PROPOSED is my
suggestion.

| # | What it was | Where the pages answer it | What stays open |
|---|---|---|---|
| 1 | What `admitted_input` is. E3 148 calls it a "translated logical name". | The label in the pool, or the one name of a zero. E3 65: "Use pool labels except that any catalogue zero has only `["canonical","natural-zero"]`". | Nothing. |
| 2 | Whether `canonical_zero` (E3 130) is there for a zero that no root reaches. | Yes. Contract 44: "seed every catalogue natural, including unrooted ones". | Nothing. |
| 3 | Whether `meaning_manifest` (E3 130 and 148) is there without definitions by rules, and whether it names those that no call reaches. | Yes to both. PI 126: it is there "always", "with an empty `head_coverage` when no definition has rules". PI 147: it "gives each definition by rules its head coverage". | Nothing. |
| 4 | How an evaluator ends a run whose record it can't finish (E3 134), and whether lines of it may stand on standard output by then. | The lines: E3 152, "Only proven output failure permits a strict prefix, always incomplete". And with any exit but 0 there is no answer: PI 68 and 232. | Which exit it is. PI 232 gives 3, 4 and 5 for the reference alone. |
| 5 | Which constants are "rooted" (E3 65). | Those that a root reaches. `names.seed` in `descriptor.json`: "offered, literal and reserved compound closure". Contract 34: "including unused definitions". | Nothing. |
| 6 | Which accesses the projection of a cut has (E3 130). | None. PI 230: "On a controlled cut or interruption" it has "the axis or cause once without traversing a value". | Nothing. |
| 7 | Whether the `position` of a chosen branch (E3 164) counts from zero. | Yes. Contract 58: "Number written branches and rules from zero in maps, resolved binders, diagnostics and records". | Nothing. |
| 8 | What the refusal of an analysis as an operand has to say. | No words are fixed: README 64, "refuse in your own". But the runner also looks for "analysis as a live primitive operand", and only `docs/start/CHECK-A-RECORD.md` says so (line 11). | README 64 has "The kind shows in two numbers" and does not name these words. |
| 9 | Whether a head without patterns "consists solely of variables" (E3 148). A definition by rules has such heads if it has no parameters. | Yes. PI 70: an unconditional head "has one variable pattern for each parameter", so here it has none. | The words of E3 148 and PI 147 can be read either way. |
| 10 | Whether an entry with a constant's content, such as an empty tuple, is that constant if it is only a part of a root. PI 143 has "a root that holds a constant's content is that constant", and a root is only "a starting reference" (PI 14). | Yes. E3 65: "the rooted compound closure". PI 116: "Reuse the rooted empty tuple and option.0 of it wherever present". | The words of PI 143. E3 9 asks to report such a difference. |

What this evaluator does in the open points:

- **4.** It ends with exit code 3, a reason on standard error and nothing on standard output, if the
  record would have more than 1,073,741,824 bytes or if the memory is too small for it. The limit is
  its own, since the edition claims none "on the size of a record" (`FREEZE.md`, line 32).
- **8.** It refuses in its own words. The runner says PASS, and counts "40 refusals that don't show
  their kind".
- **9 and 10.** It follows the table, as the reference does. The documents of the tests have no head
  without patterns, so `compare/record.py` has one.

PROPOSED sentences:

- **4**, below the table of the exits (README, line 58): "An evaluator other than the reference that
  can't finish a record ends with an exit other than 0 and 2."
- **8**, after the two numbers (README, line 64): "For an analysis as an operand it shows in the words
  'analysis as a live primitive operand'."
- **9**, after the first sentence on `head_coverage` (E3 148): "A head without patterns counts as one."
- **10**, in place of the words quoted above (PI 143): "an entry that a root reaches and that has a
  constant's content is that constant".

Each of them needs the owner's yes. E3, its descriptor and the tests are frozen, and for edition 3 the
bytes of PI at the freeze count (`FREEZE.md`, lines 25 and 26).
