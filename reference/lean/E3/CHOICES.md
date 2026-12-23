# Where the pages left a choice, and what this text leaves out

A line marked SOURCE is copied from the page it names; `checks/quotes.py` looks each one up. What the text does with it is PROPOSED unless an entry says *settled*, which means that the pages at the pinned digests decide it. The Lean files refer to entries by number.

| | Matter | Standing |
|---|---|---|
| 1 | The rule for names, and the labels K0 and H0 | settled |
| 2 | Names of binders | PROPOSED, no run differs |
| 3 | Shared sites | settled; `Program` can say more than a document |
| 4 | Ends of a physical run | left out |
| 5 | Document errors and reports before entry | partly left out |
| 6 | The evidence that arguments were paid for | left out, INFERENCE that no run differs |
| 7 | A refused `get` doesn't tell its route | settled |
| 8 | What a visit counts | settled |
| 9 | Interruption: which instant, which balances | settled |
| 10 | Else for a subject outside the choice | settled by the edition |
| 11 | A bare none as a written call argument | settled |
| 12 | Failure inside an operand | settled |
| 13 | A case as operand, field or payload counts one | settled by the edition |
| 14 | The screen before entry | settled, stands beside the run |
| 15 | Bounds of the construction in a refusal | settled |
| 16 | The whole record (E3-h) | left out |
| 17 | Limits of the reader and of `e3run` | bounds settled, the program is narrower |
| 18 | Unreached sites, definitions without parameters | settled |
| 19 | Where the free steps are cut | PROPOSED, no run differs |
| 20 | Unpublished sources; binding of the descriptor | sources open; binding settled, left out |

## Settled by the pages

**1 · Names.** The k-th value formed in a run is value k, without exception.
SOURCE compiler/m2/editions/E3/EDITION.md: "The k-th value that a run forms is called ["formed",k]. A formation is a committed event of add.natural, sub.natural, length.tuple, tuple.form, case.form, compare.same-width or compare.different-width. It makes one value and takes the next number of one counter, which starts at 1. It does so whatever the contents are, so also if an equal value is alive, has died or stands in the catalogue, and also for a zero, an empty tuple and a none. Nothing else moves the counter."
SOURCE compiler/m2/editions/E3/EDITION.md: "An event that is refused, stopped before its quote or under its hold, or without storage for its records takes no number. A stop after Commit leaves the number given."
SOURCE compiler/m2/editions/E3/EDITION.md: "No line of this edition has a member `interned`."
SOURCE compiler/m2/editions/E3/EDITION.md: "The label `canonical` is K0 and the label `hash` is H0. Any other text there is a document error."
The empty tuple inside the answer of `compare` is the admitted one, since no event forms it. Events without storage are not in this text (4).
Editions 1 and 2 give an equal content its old name again, and edition 3 did so in its first pages. `Names/Old.lean` has that earlier rule, `Names/Compare.lean` proves that the two runs differ in names only, and `e3run --earlier` prints the earlier names for comparison.

**7 · A refused `get`.**
SOURCE docs/spec/evaluator/GET.md: "A refused get has not established its route, so its two fragments are the same on every route."
SOURCE compiler/m2/editions/E3/EDITION.md: "For get, fund the common request before deciding the position."
A refusal carries the list of rows that are still possible, for a tuple and a natural both `get.inside` and `get.outside`. `get_route_hidden` proves that the request is the same too. The refusal also keeps the operands as values, so that its exact construction can be recomputed. The desk predictions in `checks.json` name one of the two rows for refused starts; read them as either.

**8 · What a visit counts.**
SOURCE compiler/m2/editions/E3/EDITION.md: "A priced site is reached when its operands have returned, just before its quote, also when a stop comes there. So where a site is reached again inside its own operands, the inner event has the lower number."
This is line 3 of the edition, and `visitOf` does it. It decides where a scheduled stop falls and what linked-exact samples. An analysis is counted when it starts; since it has no event, this text doesn't number it (16).

**3 · Shared sites.**
SOURCE compiler/m2/editions/E3/EDITION.md: "Keep PI 53’s tree and scope rule except that the two positions of one prim argument list may name the same child."
The text writes such a subtree twice with the same sites, so its visits count together. An `Expr` can share sites elsewhere too. The reader refuses such a document, `Program.admitted` does not look: it assumes that sites are distinct. No theorem needs that, but without it a visit number doesn't tell two places apart. The same holds for the names of definitions, which are part of a site.

**9 · Interruption.**
SOURCE compiler/m2/editions/E3/EDITION.md: "These denote before Quote, after full hold and after Commit respectively."
SOURCE compiler/m2/editions/E3/EDITION.md: "outstanding_at_stop is the reservation before any release."
An event that is refused never reaches the instants `hold` and `commit`, so there the refusal wins. A stop after the last commit wins over the return.

**10 · Else outside the choice.**
SOURCE compiler/m2/editions/E3/EDITION.md: "Any other subject yields structural none and skips else."
An older page calls this open. The edition's own rule holds for its two profiles.

**11, 12 · A bare none as argument, and failures in operands.**
SOURCE compiler/m2/editions/E3/EDITION.md: "An operand that ends in an unmatched call passes the failure on, and no start is refused before entry for it. A bare none may be a written call argument, and the payment of the outside subject supplies it."

**13 · A case as operand, field or payload.**
SOURCE compiler/m2/editions/E3/EDITION.md: "Every case contributes one."
Pages of earlier profiles still call such an operand an absent row.

**14 · The screen before entry.**
SOURCE compiler/m2/editions/E3/EDITION.md: "A resulting analysis gives exit 2 and no records even with zero work."
The run would be defined without it. `Program.screened` stands beside the run, and no theorem needs it.

**15 · Bounds in a refusal.**
SOURCE compiler/m2/editions/E3/EDITION.md: "Possible construction widths S for Add are {a+1} if a=b≥2, otherwise {m,m+1}."
The text keeps the two ends of S. Every S of the table is an interval, so nothing is lost; `Width.lean` proves the ends true and attained.

**18 · Unreached sites, definitions without parameters.**
SOURCE compiler/m2/editions/E3/EDITION.md: "A site on no such path is a document error."
SOURCE compiler/m2/editions/E3/EDITION.md: "A definition other than the entry may have an empty parameter list."

## Choices of this text

**2 · Binders.** A binder is a position in the environment: the innermost let or branch first, then outward, then parameters or rule variables in written order.
SOURCE compiler/m2/editions/E3/EDITION.md: "Bind by resolved identity thereafter."

**19 · Free steps.** The pages give rules for whole expressions. The text runs by small steps with a list of waiting frames. How many free steps lie between two events is a matter of this text. `Rules.lean` has the shape of the pages again.

## Left out

**4 · Ends of a physical run.** A run here returns, fails, is refused or is interrupted. Failures of storage and delivery, the depth guard of a compiled image and overflow of tickets and counters are facts of a machine; here naturals and depth have no bound.
SOURCE compiler/m2/editions/E3/EDITION.md: "The reference has no limit on frames. A compiled program has one (contract 114)."

**5 · Before entry.** `Program.enters` says whether a resolved program begins. The reader in `Decode.lean` finds document errors and the causes of all grounds, and counts them; that count is compared, not proved. Left out: which byte a message names, and category, locus and extras of a report.

**6 · Paid arguments.**
SOURCE compiler/m2/editions/E3/EDITION.md: "Each quoted position needs a distinct earlier paid event across the run, including at a refused quote."
The text has no such check. INFERENCE: it never refuses a call, since every argument ends in a read, an event or a call of its own, or, for a bare none, has the paid event of its subject, and these differ from position to position. Not proved.

**16 · The whole record.** Section E3-h of the edition describes every member of every line. This text defines none of these lines: it has the committed events, the end and the sample. It has no activations; no lines between the events (`let-extension`, `analysis-enter`, `analysis-select`, `analysis-subject-cut`, `rule-selection`) and so no visit of an analysis and no rejected heads; no origins, payments and `bound_at_prefix` of operands; no fragments, holds and digit reads; no pending frames; no start context, meaning manifest and envelope. So one sentence of the pages has no counterpart here:
SOURCE compiler/m2/editions/E3/EDITION.md: "Only its number may still stand in a line: the evidence of a branch binder names in `subject_reference` the case that the binder's value was taken from, also after that case has died."
`dead_stays_dead` speaks of the events and the end that this text has, not of such evidence.

**17 · Limits of the reader and of `e3run`.** The three walk bounds are kept; the text reads as many bytes as it gets.
SOURCE compiler/m2/editions/E3/EDITION.md: "The bounds stand in contract 36: 100,000 visits for the offered and literal roots together, with repetitions, and for the reserved roots 100,000 labels, each counted once, and separately 100,000 grounds."
`e3run` differs from the reference as a tool in three ways, and none is a difference of definitions:
- It takes one document per line, so a document written over several lines must first be put on one, and an empty line is skipped.
- A file with bytes that are not UTF-8 stops it as a whole, instead of being refused as one document.
- Values are trees, and a value shared n times is walked n times. So a small document with 40 nested pairs of one shared value, which the pages allow and the reference runs at once, gets no answer in useful time. A store of names would mend it; that is due when a start of the fixed file needs it.

**20 · Unpublished sources, and the descriptor.**
SOURCE compiler/m2/editions/E3/EDITION.md: "S3 R3 is not published as a file. Its rules for this edition, A01 to A14 and B01 to B14, are in the descriptor's `contract`, each under its line number there."
PRICE.md and row-audit.json are not published either. The price table here follows the one in the edition. The text has that one table and takes no descriptor, so the binding check is left out:
SOURCE compiler/m2/editions/E3/EDITION.md: "Reject an absent, extra or changed row, unknown rule, changed condition, prerequisite or edition digest at the binding check, even at identical prices."
