# Where the pages left a choice

A line marked SOURCE is copied from the page it names, and `scripts/check_quotes.py` looks each one up. What the model does with it is PROPOSED. The words "ran" and "read" say how the point was established. Entries 1 to 9 are named by number in the Lean files. The last column of the overview says whether another reading could change a price or a result.

| | Matter | Changes a price or a result? |
|---|---|---|
| 1 | Names of nodes | no |
| 2 | Names of binders | no |
| 3 | One child at both positions of a `prim` | no |
| 4 | Ends of a physical run: storage, delivery, depth, counters | adds ends |
| 5 | Faults of names, and counting faults | no run differs |
| 6 | The evidence that arguments were paid for | could refuse a call |
| 7 | The row of a refused `get` | record only |
| 8 | **What a visit number counts** | **yes: scheduled stops, samples, records** |
| 9 | Interruption: which instant, which balances | record only |
| 10 | Else for a subject outside the choice | yes |
| 11 | A bare none as a written call argument | yes |
| 12 | Failure inside an operand of a primitive | yes |
| 13 | A case other than none as operand, field or payload | yes, on the older pages |
| 14 | The screen before entry for operands that end in an analysis | yes |
| 15 | Which bound a refused subtraction or addition reports | record only |
| 16 | What the exact observer buys at a refusal | record only |
| 17 | Which roots admission checks, and reader limits | whether a run begins |
| 18 | Unreachable sites and definitions without parameters | whether a run begins |
| 19 | Where the free steps are cut | no |
| 20 | Pages that a reader cannot open | unknown |

## Questions that need an owner


**8 · What a visit number counts.** (ran)
SOURCE docs/spec/evaluator/ENTRY.md: "a *visit* numbers the arrivals at one site within a run, from 1"
SOURCE docs/spec/evaluator/CALL.md: "A *visit* counts reaches of the event at that site within the run, starting at one."
SOURCE compiler/m2/editions/E3/EDITION.md: "A visit counts reaches of one site across the run."
A site can be numbered when its evaluation starts, or when its event is ready after its children. The two part when a site is reached again inside its own children. Take f with the rules `a.0(x) => tuple(f(x))` and `y => y`, on input `a.0(a.0(0))`: in the second reading visit 1 of the tuple is the inner one, in the first the outer one. Analyses are numbered in the first way. The model numbers events in the second way, as the reference evaluator does. The choice decides where a scheduled interruption falls and which event an exact observer sees. It changes no price and no result of a run without an interruption.

**7 · The row of a refused `get`.** (ran)
SOURCE docs/spec/evaluator/GET.md: "A refused get has not established its route, so its two fragments are the same on every route."
SOURCE compiler/m2/editions/E3/EDITION.md: "For get, fund the common request before deciding the position."
Against this, `checks.json` names the rows `get.inside` and `get.outside` also for refused starts. The model's record names the row that payment would have reached. A consumer that must not learn the route should read all rows of a refused `get` as one. The request is the same on both routes, 2 + bits(i), so nothing else depends on it.

**10 · Else for a subject outside the choice.** (read)
SOURCE compiler/m2/editions/E3/EDITION.md: "Any other subject yields structural none and skips else."
SOURCE docs/spec/evaluator/ANALYSIS.md: "Whether else should also take subjects outside the choice is open and returns to the owner (R11)."
The model follows the edition. In the other reading `case 0 of a { else => 1 }` returns 1 and pays one read more.

**20 · Pages that a reader cannot open.** (searched the repository)
SOURCE compiler/m2/editions/E3/EDITION.md: "S3 R3 A01–05, B01–04 and B14 govern."
The edition names SPEC-A3-R3.md, PRICE.md and row-audit.json as its sources. They are not in the repository; `descriptor.json` holds extracts. No conflict between the extracts and the model was found, but the full tables could not be compared.

## Choices where the edition decides, or where the readings agree on runs

**1 · Names of nodes.** (ran)
SOURCE compiler/m2/editions/E3/EDITION.md: "One counter from 1 advances only on committed misses."
SOURCE docs/spec/evaluator/TUPLE.md: "No observer at export b distinguishes a fresh node from an interned one."
Values are contents. The names `["formed",k]`, the two names a zero can have, and hits and misses are left out, since a hit pays in full and names never reach a price or a result. So the starts ZeroSeed and ZeroNew, made to tell the two zeros apart, look alike here.

**2 · Names of binders.** (ran)
SOURCE compiler/m2/editions/E3/EDITION.md: "Bind by resolved identity thereafter."
A binder is a position in the environment. The binder of the innermost let or branch comes first, then the outer ones, then the parameters or rule variables in written order. Two binders with one name cannot be confused, because there are no names.

**3 · One child at both positions of a `prim`.** (ran)
SOURCE compiler/m2/editions/E3/EDITION.md: "Keep PI 53’s tree and scope rule except that the two positions of one prim argument list may name the same child."
SOURCE compiler/m2/editions/E3/EDITION.md: "Check that subtree in its written scope, count each written site once for admission and evaluate each reached position separately."
The model writes the subtree twice with the same sites, so visits still count together. An `Expr` can also share sites in places where the edition forbids it, for example the two children of `get`; the decoder refuses such a document, `Program.admitted` does not. For `get` the reference evaluator refuses sharing too.

**4 · Ends of a physical run.** (read)
SOURCE compiler/m2/editions/E3/EDITION.md: "Storage failure releases that hold once, sends no event, runs O9 then checks zero at S1."
SOURCE reference/ocaml/PROGRAM-INPUT.md: "These are incomplete runs."
The model ends in one of four ways: returned, failed, refused, interrupted by the schedule. Storage and delivery failures, the depth guard of a built image, and overflow of tickets and counters are facts of a machine. They are left out: here naturals and depth have no bound.

**5 · Faults of names, and counting faults.** (ran)
SOURCE compiler/m2/editions/E3/EDITION.md: "Several produce an exact-count diagnostic, exit 2, void prefix."
SOURCE docs/spec/evaluator/ENTRY.md: "A start with both faults would need that order, and this page does not supply it."
`Program` has no names of parameters, labels or handles, so unknown and repeated names belong to the decoder. `Program.enters` says whether a run begins. It does not count the faults or write the located report. A missing W or C, an unadmitted handle and the selection of the observer are not modelled as reports.

**6 · The evidence that arguments were paid for.** (read)
SOURCE compiler/m2/editions/E3/EDITION.md: "Each quoted position needs a distinct earlier paid event across the run, including at a refused quote."
The model has no such check. INFERENCE: it can never refuse a call, because each argument ends in a read, an event or a call of its own, or, for a bare none, has the paid event of its subject, and these differ from position to position. This is not proved.

**9 · Interruption.** (ran)
SOURCE compiler/m2/editions/E3/EDITION.md: "These denote before Quote, after full hold and after Commit respectively."
SOURCE compiler/m2/editions/E3/EDITION.md: "outstanding_at_stop is the reservation before any release."
The page of addition puts its stop after staging, the edition after the full hold; the balances are the same. The outcome of a stop at `hold` has the outstanding pair and, after release, the balances from before the event. An event that is not affordable is refused before the instants `hold` and `commit` are reached, so there the refusal wins. A stop after the last commit wins over the return.

**11 · A bare none as a written call argument.** (ran in the model only)
SOURCE compiler/m2/editions/E3/EDITION.md: "Accept bare none in fields, payloads, subjects and written call arguments."
SOURCE compiler/m2/editions/E3/EDITION.md: "A written call argument stays inside the check."
The edition cites the second sentence as an older text and replaces it. The start BareArg has a result only in the edition's reading.

**12 · Failure inside an operand of a primitive.** (ran in the model only)
SOURCE docs/spec/evaluator/UNMATCHED.md: "In A-3, if an operand ends in a committed unmatched failure, propagate that failure unchanged with all earlier payments intact."
SOURCE reference/ocaml/PROGRAM-INPUT.md: "The pages give no propagation rule for those positions."
The second sentence is older than the first. The model lets the failure pass outward from every position.

**13 · A case other than none as operand, field or payload.** (ran)
SOURCE compiler/m2/editions/E3/EDITION.md: "Every case contributes one."
SOURCE docs/spec/evaluator/CASE.md: "Any other case, including another choice's alternative zero holding an empty tuple, has no argument contribution in this descriptor."
The second sentence is of an earlier profile. The model follows the edition, also for `length` and `get`, whose pages still call such an operand an absent row.

**14 · The screen before entry.** (ran)
SOURCE compiler/m2/editions/E3/EDITION.md: "A resulting analysis gives exit 2 and no records even with zero work."
An operand of add, sub, compare, length or get may not end in an analysis, though the same analysis passed through a call may. The model can run such a program without trouble. The screen stands beside the run as `Program.screened`, and the theorems need no such premise.

**15 · Bounds of the construction in a refusal.** (ran, and proved)
SOURCE compiler/m2/editions/E3/EDITION.md: "Possible construction widths S for Add are {a+1} if a=b≥2, otherwise {m,m+1}."
The model keeps the two ends of S. Every S of the table is an interval, so nothing is lost. For a = b = 1 the table gives {1,2} although a = b, and that is right, since 0 has width one.

**16 · What the exact observer buys at a refusal.** (read)
SOURCE docs/spec/evaluator/ADD.md: "At a work refusal also publish the work deficit, construction deficit image, status and bound expression."
SOURCE compiler/m2/editions/E3/EDITION.md: "Only the linked projection adds selected_debit and available."
The edition decides. The program `e3run` prints both the full record and these two fields.

**17 · Roots and limits.** (read; the reference evaluator ran)
SOURCE docs/spec/evaluator/CHOICE.md: "The roots here are the program's literals, the admitted input and the starting state."
SOURCE compiler/m2/editions/E3/EDITION.md: "Check each offered and literal path and each builtin_pool path as A04, retaining path multiplicity."
A faulty case that stands only in `builtin_pool` refuses a program that never uses it. `Program` has no such list; it would belong to the decoder. The limits on bytes, open containers and walked roots are left out: they are limits of a tool.

**18 · Unreachable sites, definitions without parameters.** (the reference evaluator ran)
SOURCE compiler/m2/editions/E3/EDITION.md: "Do not prune a disconnected site or enable arbitrary sharing."
SOURCE reference/ocaml/PROGRAM-INPUT.md: "Each site has exactly one path from one such root."
A site that no root reaches could be kept with its faults counted, or be an error of the document. The reference evaluator takes it as an error, and `Program` cannot express it. A definition without parameters that nobody calls is not mentioned by the edition; the model and the reference evaluator admit it.

**19 · Where the free steps are cut.** (read)
SOURCE docs/spec/evaluator/ANALYSIS.md: "Case analysis reaches no event of its own."
The pages speak of runs by rules for whole expressions. The model runs by small steps with a list of waiting frames. How many free steps lie between two events is a matter of this model. The rules in `Rules.lean` have the shape of the pages again.
