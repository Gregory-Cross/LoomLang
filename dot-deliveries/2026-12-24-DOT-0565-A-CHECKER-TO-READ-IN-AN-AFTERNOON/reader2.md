# Independent reader 2 — RETURN (conditional functional counterexample)

Read only delivery/checker.py (SHA256 3308b3e85c31718db33f082d4b3433142029e5c1e79e359ada0e74e2548057fb), no other source, author tests, results or helpers. Python standard-library probe reader2-probe.py constructs its own synthetic start and two token-template images; neither text is executed, and authoritative admission is NOT RUN.

## What YES means

examine (779–790 approximately) requires supplied bytes, a dictionary, observer ordinary or linked-exact; parses closed token templates, binds source rows and a recomputed P2-2 digest, checks body template and resource capacities, and executes a bounded Python abstract machine. A successful run emits a predicted private trace and public projection. It does not execute the C, validate admission, prove runtime helper semantics, account for actual C ABI/host/platform behavior, or compare emitted records against native output. NO is a broad refusal, not a proof of wrong text: exceptions from unsupported forms, capacity, bounded execution, malformed input etc. are included.

The hardest locus is the handoff between written lexical identities, copied occurrence rows, live frame cells and branch-specific control. The row tree parent/position, source digest, template and dynamic ticket bijection can all be correct individually while the local row points at a different copy's binder. Neither source digest nor live ticket invariant guarantees correct lexical binding on the taken branch.

## Discriminating ordinary functional pair

Synthetic source (one formal x=9):
- literal s = truth alt0, payload empty tuple;
- case_of s : truth, branches alt0 and alt1 both reference the SAME written let occurrence l;
- l = let initializer literal v=2, then use = local main.l;
- ordinary expected result 2, regardless of branch; grant (1000,1000), no scheduled cut.

The physical row tree duplicates l and its children for the two branches:
- row 4 (taken LET) initializer row2, local row3, binding cell3, body result cell4;
- row 7 (untaken LET) initializer row5, local row6, binding cell3 in control;
- row8 analysis, children [1,4,7]; both arms use payload cell1 and same result slot4;
- entry parameter occupies cell0. FIRST maps duplicate rows 5,6,7 to 2,3,4.

Control row3 binder4/binding3, row6 binder7/binding3. Wrong image changes row7 binding to0, row6 binding to0, row3 binder to7/binding to0, and the untaken branch release to0 to maintain body template. Same source digest, source and offered input. Taken row4 still binds 2 in cell3; row3 now reads parameter cell0 (9), releases actual let binding3, releases branch payload1, returns cell4. No holder collision or ticket leak occurs on taken path. Untaken row7 would collide with live parameter, but runtime is tested only on selected branch.

Exact reproduction: python -B q0565/reader2-probe.py
- control text SHA256 9f169bd8d0ee1928eec56f2f638c29b63d272099700999106193f50c38711770: YES, public result 2
- changed text SHA256 b2866d2c1444268487df2b68b1053e67489550b5d509d1050d04da47a5c9e863: YES, public result 9

No private records saved/exported; probe prints only boolean and public projection. This is an ordinary functional difference from the written program, not solely a record metadata or diagnostic change.

## Why allowed

bind_source lines 156–201 groups all physical rows by written occurrence. For a local resolved to a let, line179 checks that the local's binder belongs to *some* row in srows[site] and that its binding cell equals that row's binding cell. It never requires that this binder instance is the lexical ancestor of that physical local. The analogous arm check line180 has the same lack of physical-instance binding. Source digest encodes written lexical index, not physical copy; source identity remains unchanged (lines181–219). Parent checks lines102–106 constrain child edges but never binder ancestry. Body generator lines251–259 regenerates each branch using that branch's mutable binding-cell metadata, so altered branch-release syntax is accepted. Capacity checks lines318–343 use maxima, unchanged here.

Machine run lines693 and724 read local cell and bind let respectively; inv lines595–612 tests ownership/activation, not source lexical origin. Printer lines438–448 uses the ticket's actual role; wrong row3 produces a parameter source instead of a let source without refusal.

Repair criterion: walk each physical row tree from its root with a physical lexical environment, push the exact LET row only for body child and exact ANALYSIS row/arm for that child, and require each local's binder identity and binding cell match that environment, not merely any row with matching written occurrence. Preserve written digest as independent check. Validate cell plans against reference scope even across unselected paths, separately from one-run ticket checks. Add control with duplicated sibling occurrences and the altered unseen binder as above.

## Boundary

The synthetic start is deliberately only derived from checker.py. The authoritative edition admission/schema might exclude this particular shared written-site shape or demand additional context fields; this reader was forbidden to inspect those and does not establish admission. If indeed excluded, this counterexample is outside the promised admitted domain and does not by itself refute the checker contract on that domain. Check authoritatively whether the shared occurrence is admitted before calling this a full-contract false YES. Independent native compilation/helper and actual record equality also NOT RUN. The concrete source-to-abstract-result discrepancy and missing binding-instance check in the standalone checker are established.
