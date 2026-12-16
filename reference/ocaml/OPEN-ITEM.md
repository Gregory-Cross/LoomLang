# I3b open item — staged probe source coverage

This record travels with the evaluator. Evidence paths refer to the review package 2026-12-02-CODEX-Y-TEXT-FIRST-I3B-R17. Its original OPEN-ITEM.md has SHA-256 1032cceb46439a152a95746c71befe924f42f2b84f352d94031f73ec615ef4ab.

OPEN. A finding records a source location and the evidence path that makes it a candidate. A scope exclusion identifies a source interval outside the obligation. A staged source is the exact text the compiler consumed after profile-specific rewriting.

SOURCE. The owner selected the hybrid route at 2026-12-02T13:49:21.340Z. The exception permits a PARTIAL I3b milestone to carry unproven probe-source candidates after confirmed defects are fixed and reviewed. Required canonical-output checks, source and account review and measurement still apply. From I4 onward the staged source gate must find zero in-scope entries in new or changed evaluator code. Close the inherited I3b backlog area by area before I10. Decision and original-line bindings (`INPUT_BINDINGS.json`) · Verification (`INTAKE.json`)

**R17 gate on the R12 staged evaluator.** The full scan retains **10,704** of 10,870 candidates after 166 scope exclusions. R12 against R11 retains **4,854**. R12 against itself retains zero. The indirect-reference rule adds 12 full findings and 2 changed findings. All three reports reproduce the R16 bytes after removing the new rows and their tallies. R12 output (`evidence/r12-full.json`) · R12 against R11 (`evidence/r12-vs-r11.json`) · R11 output (`../2026-12-02-CODEX-Y-TEXT-FIRST-I3B-R12/evidence/source-gate/r11-full.json`) · Same-edition control (`evidence/r12-self.json`)

| Candidate kind | All R12 | Scope exclusions | Retained R12 | Retained in changed mode |
| --- | --- | --- | --- | --- |
| reporter-access | 143 | 0 | 143 | 35 |
| reporter-callee-access | 5710 | 0 | 5710 | 2810 |
| reporter-callee-pattern | 590 | 0 | 590 | 340 |
| reporter-dynamic-callee | 12 | 0 | 12 | 0 |
| reporter-only-binding-access | 552 | 0 | 552 | 367 |
| unclassified-condition | 244 | 3 | 241 | 130 |
| uncovered-comparison-helper-call | 581 | 32 | 549 | 135 |
| uncovered-pattern-arm | 949 | 25 | 924 | 290 |
| uncovered-pattern-selector | 352 | 8 | 344 | 105 |
| uncovered-pattern-test | 921 | 20 | 901 | 307 |
| uncovered-primitive | 377 | 48 | 329 | 114 |
| uncovered-short-circuit-operand | 310 | 30 | 280 | 149 |
| unproven-guard-consumer | 117 | 0 | 117 | 70 |
| indirect-guard-reference | 12 | 0 | 12 | 2 |

INFERENCE. Counts are candidate rows. A single semantic decision can occur in several reporter paths. Changed mode compares lexical owners, operands, effect paths and interfaces. It carries 4,429 findings for an edited owner or evidence path and 425 new or reopened findings. Resolution still requires the actual callers and reached branches. The I4 zero rule applies to the next increment. R12 serves here as its first real base comparison. [Counting method and reviewer entry point](tools/source-gate/README.md) · Source account (`../2026-12-02-CODEX-Y-TEXT-FIRST-I3B-R12/evidence/source-gate/SCOPE-ACCOUNT.json`)

INFERENCE. A probe row establishes the event and payload the probe emitted. It serves as evidence of a supplied read or comparison when it is tied to the reached regular operation, its operands or absence, and their order. A decoded value or a field printed for context establishes only what was decoded or displayed. For example, the missing-binder witness gives the key and the failed lookup. The displayed binding values describe the earlier resolved environment. To claim a read was skipped, show the controlling branch or short circuit. An unresolved source candidate can represent an extra observation, a missing one, or an effect outside the obligation. Canonical replay establishes record and exit agreement on the observed purchases. A same-edition zero exercises change detection.

### Indirect guard references

The gate checks honest staged source alongside a source reviewer. A direct, full application of the compiler-resolved `Probe_switch.Guard.test` passes the guard check only when its answer provably selects a branch. The ordinary sort and relation constructors in that application are its operands. Every other reference to the guard module or its functions is an `indirect-guard-reference` at the reference, including a module alias, package, functor argument, partial application or function value. This rule flags the point where indirect use begins, even when a later dynamic target has no statically recoverable identity.

SOURCE. A variable or alias binding the boolean in a match arm carries the scrutinee into that arm. The checker verifies each read of the bound value, including reads in the arm condition. An arm that discards the bound boolean reopens the originating guard. Typed controls (`GATE.md`)

SOURCE. The 12 inherited indirect references below join the hybrid backlog. Every retained location and expression is recorded in both modes. Indirect reference inventory (`evidence/indirect-references.json`)

| Staged unit | Full | Changed |
| --- | ---: | ---: |
| admission.ml | 3 | 2 |
| driver.ml | 6 | 0 |
| probe_switch.ml | 3 | 0 |

SOURCE. The three `admission.ml` entries open the containing `Probe_switch` unit. This conservatively exposes its Guard submodule. The six driver entries and three `probe_switch.ml` entries use listener, field or cleanup functions. Exact expressions (`evidence/indirect-references.json`)

### Guard answers without a branch proof

SOURCE. A clean result requires a typed branch consumer. The checker accepts the condition of an `if` or `while`, a case’s `when` condition, and a boolean match that distinguishes constructors. Built-in boolean operands inherit the consumer of the operation’s result. A local immutable binding requires a nonempty set of known readers, every one traced to a permitted branch. Passing the answer to an ordinary function leaves it open even when the function really branches on its argument. In both full and changed mode a definite discard also retains its earlier finding. [Rule, proofs and examples](tools/source-gate/README.md)

SOURCE. R16 located the same 231 fully applied guards as R15. 114 meet the local proof and 117 remain unproven on this evaluator. The latter include 70 ordinary function arguments, 7 initializers with an unproven read, and 40 other expression results. Each finding records the guard’s exact source line, token and column. Changed mode retained 70 of these. Every unproven guard, full and changed (`evidence/unproven-guards.json`) · Compiler locations (`evidence/compiler-sites.json`) · R16 comparison with R15 (`../2026-12-02-CODEX-Y-TEXT-FIRST-I3B-R16/evidence/report-comparison.json`)

| Staged unit | Full | Changed |
| --- | ---: | ---: |
| admission.ml | 35 | 29 |
| core.ml | 3 | 0 |
| driver.ml | 15 | 0 |
| program.ml | 60 | 41 |
| resolved_graph.ml | 4 | 0 |

INFERENCE. These are unproven source uses under the owner’s hybrid decision. A semantic judgment about a forwarded answer requires the actual consuming expression and the reached execution. A direct branch can satisfy the source gate while its body remains unreachable on a particular purchase. The R15 review’s inferred forwarder, its direct alias and its genuinely branching function are all open at the guard under R16. Prior independent finding (`../2026-12-02-CODEX-C-TEXT-FIRST-I3B-R15-SOURCE-RECHECK/REVIEW.md`) · Controls and comparisons (`GATE.md`)

PROPOSED. Work each unit’s guard list alongside its existing source findings. Where the answer selects a regular operation, identify that branch and its operands. A claim that an emitted record is wrong requires evidence of the actual regular operation. Keep unproven cases on the backlog through review.

### Scope exclusions

SOURCE. A rule applies only to its witnessed interval while its bound dependencies match. The first affordability test and every caller outside the pinned continuation stay in scope. The JSON and decimal decoder exclusions cover their internal source intervals. Wire-format exclusions require the specified scalar or constructor-tag formatter. The table uses inclusive staged lines. A rule with changed dependencies excludes zero rows by default.

| Rule | Staged unit | Default interval | Default excluded | Proposed R12 interval | Proposed excluded |
| --- | --- | --- | --- | --- | --- |
| design-e-nat | nat.ml | 115–157 | 26 | 115–157 | 26 |
| design-e-json-reader | json_in.ml | 27–156 | 126 | 27–156 | 126 |
| wire-serializer-scalars | json.ml | 14–24 | 8 | 14–24 | 8 |
| wire-serializer-identity | json.ml | 36–40 | 6 | 36–40 | 6 |
| wire-guard-operands | probe_switch.ml | Dependency changed | 0 | 27–46 | 37 |
| wire-seen-value | probe_switch.ml | Dependency changed | 0 | 90–96 | 15 |
| post-first-add | arithmetic.ml | Dependency changed | 0 | 96–149 | 4 |
| post-first-add-private | arithmetic.ml | Dependency changed | 0 | 27–81 | 30 |
| post-first-sub | arithmetic.ml | Dependency changed | 0 | 239–285 | 3 |
| post-first-sub-private | arithmetic.ml | Dependency changed | 0 | 160–223 | 31 |
| post-first-positional-reference | driver.ml | Dependency changed | 0 | 211–225 | 1 |
| post-first-program-event | program.ml | Dependency changed | 0 | 2476–2536 | 35 |

PROPOSED. Eight rule renewals bind current source anchors, whole-file dependencies and private-helper occurrences. The historical R12 author demonstration added 156 exact exclusions and reported 10,419 retained full and 4,626 changed before the R16 rule. The R12 reviews reproduced the demonstration totals. The bundled rules govern this handoff. [Bundled rules and rationales](tools/source-gate/scope-rules.json) · Proposed renewals (`../2026-12-02-CODEX-Y-TEXT-FIRST-I3B-R12/evidence/SCOPE-RULES.json`) · Full demonstration (`../2026-12-02-CODEX-Y-TEXT-FIRST-I3B-R12/evidence/source-gate/proposal-full.json`) · Changed demonstration (`../2026-12-02-CODEX-Y-TEXT-FIRST-I3B-R12/evidence/source-gate/proposal-changed.json`)

### Closure order

PROPOSED. Start with **Admission** (3,225 root findings) and **Program intake** (3,271). Trace actual JSON field reads to scalar witnesses and retire duplicate producer and consumer paths. The prior 690 Program questions have current byte spans and expression digests. The list can overlap the lexical and new guard inventories. Admission.fault still accepts assembled facts. Its signature and the fact that a caller passes a derived value are insufficient to decide whether each fact reads unconsumed data. Site queue and root counts (`../2026-12-02-CODEX-Y-TEXT-FIRST-I3B-R12/evidence/source-gate/AREA-COUNTS.json`) · Eleven fault applications (`../2026-12-02-CODEX-Y-TEXT-FIRST-I3B-R12/evidence/CONFIRMED-SOURCES.json`)

PROPOSED. Next trace **Driver and resolved graph** (3,308 Driver roots and 71 graph roots). Trace each graph or input decision through its caller. Carry design E only across the bound decoder internals. Then close **Core, arithmetic, probe emission and shared effects**. Revalidate every used call path when its implementation changes. Finish with a full staged scan and independent source and account review before I10. All area counts (`../2026-12-02-CODEX-Y-TEXT-FIRST-I3B-R12/evidence/source-gate/AREA-COUNTS.json`)

### Hours remaining

PROPOSED. These ranges assume the same reporter family can reuse a proven caller analysis and the final source can be measured once. The upper estimate allows for additional effects reached through callbacks. These are the earlier author estimates for the existing backlog. The additional R16 guard sites have been counted by unit. Their incremental effort remains unpriced until duplicated consumer paths are identified.

| Kind of work | Author hours | Basis and completion evidence |
| --- | --- | --- |
| Reporter reads and provenance at the consuming expression | 2.5–4.5 | 143 direct reporter-access candidates. Reconcile the 690 inherited Program consumer questions using the bound site IDs and actual inputs to each reporter. |
| Structural decisions, patterns and higher-order comparisons | 3–5 | Resolve matched constructors and aliases at their semantic callers. Demonstrate both a reached operand and a skipped operand where a short circuit applies. |
| Caller effects and exclusions shared across areas | 2–4 | Resolve callback arguments and shared callees once for each distinct use. Rebind source intervals and verify the first affordability boundary and decoder callers. |
| Remeasurement and packaging | 0.5–1 | One final measurement and exact replay after the backlog is closed. Repeated independent review or queue delay will add elapsed time. |
| Total | 8–14.5 | Earlier estimated author effort, before pricing the R16 guard sites. Independent source and account reviews are additional. |

The source gate tool is not installed in this commit. It remains under separate review in Codex C's R17 recheck (2026-12-02-CODEX-C-TEXT-FIRST-I3B-R17-SOURCE-RECHECK/REVIEW.md) and must clear before I4 code is judged against it.

## R18 staged source-gate inventory

SOURCE. Full mode on the 18 probe sources staged from the installed I3b evaluator at f8f4ae694950d4d25ac09b51eccba11c028e91f2 retained 10,704 candidates. The table counts findings by kind. Multiple findings may refer to the same source expression. The full machine-readable candidate list and source coordinates are in the review packet 2026-12-02-CODEX-Y-TEXT-FIRST-GATE-R18, evidence/v6-full.json.gz.

| Candidate kind | Count |
| --- | ---: |
| indirect-guard-reference | 12 |
| reporter-access | 143 |
| reporter-callee-access | 5710 |
| reporter-callee-pattern | 590 |
| reporter-dynamic-callee | 12 |
| reporter-only-binding-access | 552 |
| unclassified-condition | 241 |
| uncovered-comparison-helper-call | 549 |
| uncovered-pattern-arm | 924 |
| uncovered-pattern-selector | 344 |
| uncovered-pattern-test | 901 |
| uncovered-primitive | 329 |
| uncovered-short-circuit-operand | 280 |
| unproven-guard-consumer | 117 |

SOURCE. Changed mode against the same edition returned zero. Replaying the earlier installed-source staging baseline also returned zero. These comparisons do not discharge the full-mode candidates. Resolve their consuming expressions and source dependencies area by area before I10 under the existing hybrid decision. Independent review of this gate is still required before I4 code is judged against it.

## R19 staged source gate

SOURCE. The probe sources restaged from installed I3b at f8f4ae694950d4d25ac09b51eccba11c028e91f2 retain 10,704 full-mode candidates. Changed mode against the identical edition retains zero. The table compares full inventories on these installed sources. Multiple findings may refer to one expression.

| Finding | R18 | R19 |
| --- | ---: | ---: |
| indirect-guard-reference | 12 | 12 |
| reporter-access | 143 | 143 |
| reporter-callee-access | 5710 | 5710 |
| reporter-callee-pattern | 590 | 590 |
| reporter-dynamic-callee | 12 | 12 |
| reporter-only-binding-access | 552 | 552 |
| unclassified-condition | 241 | 241 |
| uncovered-comparison-helper-call | 549 | 549 |
| uncovered-pattern-arm | 924 | 924 |
| uncovered-pattern-selector | 344 | 344 |
| uncovered-pattern-test | 901 | 901 |
| uncovered-primitive | 329 | 329 |
| uncovered-short-circuit-operand | 280 | 280 |
| unproven-guard-consumer | 117 | 117 |

SOURCE. The full coordinate inventory is in 2026-12-02-CODEX-Y-TEXT-FIRST-GATE-R19/evidence/installed-full.json.gz. The nested-module, ordinary-consumer and metadata checks concern the gate. They do not resolve the inherited I3b evaluator backlog. Under the hybrid decision, consuming expressions and source dependencies still require area-by-area closure before I10. Independent gate recheck is required before using this candidate to judge I4.


## Gate R20 · guard-flow zero rule from I4

**SOURCE.** The owner adopted the narrowed hybrid rule. Changed mode counts
guard-flow findings for the zero requirement from I4 onward. Probe-read,
comparison-coverage and reporting candidates stay listed with an open-item
disposition. Their areas must be closed before I10. The full inventory stays
available. The installed I3b backlog and earlier raw evidence retain their
original dispositions.

**SOURCE.** R20 uses all eighteen staged units as the conservative consumer
and supply closure. Different source bytes reopen inherited guard-flow rows.
An identical edition gives zero changes. Metadata names are reported
conservatively when they can name a guard member in the enclosing scope.

**SOURCE.** On the exact I4-R2 staged probe, 130 guard-flow findings
remain in scope. The report also carries 2,850 open-item candidates. The guard
rows span six units. They require source disposition before the I4 zero
condition can hold. A conservative reopening alone does not establish a
discard. Independent recheck of the gate and the I4 disposition remain open.

## Gate R21 · scope correction

**SOURCE.** The I4-R2 changed comparison has 117 guard-flow findings.
Ten fully applied reporting helpers and three lexical opens of the enclosing
probe module leave the guard-flow count. The same 2,850 carried candidates
remain due for area closure before I10. The preceding R20 entry records the
earlier measurement. Independent R21 recheck and the I4-R2 disposition are
open.

## Gate R22 · current guard inventory

**SOURCE.** Changed mode applies conservative reopening to retained findings
in the current full report. The current comparison contributes a row when its
use still produces a finding. The earlier open consumer supplies scope evidence
for a current row.

**SOURCE.** I4-R2 and the R4 feasibility witness each report 115 guard-flow findings
when compared with installed I3b. Each full report omits the two comparison-only
rows recorded by R21 at the already-branching sites. Both changed reports carry
2,850 probe and reporting candidates. The R21 counts above document that edition.
Independent R22 recheck and the remaining I4 dispositions are open.

## I4-R5 ? inherited guard-flow disposition

**SOURCE.** The I4-R5 comparison with installed I3b carries 77 guard-flow findings
in class (i). Their comparisons, immediate staged source lines and consumer uses
match the R4 witness. The comparison reports zero rows in class (ii), the edited
consumers, and zero rows in class (iii), consumers of a producer changed by I4.

**SOURCE.** I4 carried those rows under L4 of the lighter-review decision.
The sealed 2026-12-03-CODEX-Y-TEXT-FIRST-I4-R5 package lists them in
`CARRIED.json` and binds the I4-R3 classification in `CLASSES.json`.

## I5 guard-flow closure

**SOURCE.** Codex C reviewed the gate rules and evaluator edits (0367-R2).
The rules clear 58 of the 77 inherited rows. Thirteen identity edits
(F1 through F13) close the remaining 19. The patched stage has zero
in-scope guard-flow rows against both I4 and I5. The other candidates
remain open, 8,815 against I4 and 2,073 against I5.

**SOURCE.** The evaluator now uses written order at O1 through O14 for
input reads, paired tests, calls and let bindings. This is an implementation
choice. First-reported error order stays OPEN in the design. When several
faults are present, comparers accept any one of them.

**SOURCE.** In `admission.ml`, 34 edits make written order explicit as
an implementation choice. First-reported error order stays OPEN. Two
positions (original lines 373 and 399, now 390 and 420) remain deferred
until the evaluator implements the owner's ruling to check input form
before judging the document.

**SOURCE.** Stage two makes written order explicit at 29 sites in
`arithmetic.ml`, `core.ml`, `driver.ml` and `probe_switch_probe.ml`.
On the malformed inputs reviewed, the first failing field could change
in both index and reason. Stdout, `Invalid_argument` and exit 2 stayed
the same. Partial probe output could differ. The form check is still
pending.

**SOURCE.** Stage three sets written order for 32 groups in `program.ml`
through `decode`. It excludes the expressions at original lines 522 and
851. Moving either one changed the tag assigned to an unchanged request.
On the malformed controls, the first message could change while stdout
stayed empty and the exit code stayed 2. A failed probe could also issue
different tag requests even when the message stayed the same.

**SOURCE.** Stage four sets written order for 110 groups in `program.ml`
from `definition_path` through `operand_forms`. The expressions at
stage-four input lines 1180 and 2361 remain excluded. Moving either
one adds observations before a failure.

**PROPOSED.** Stage five covers the runtime section separately. The
owner's form-first check also awaits separate implementation.
Revisit before changing the OCaml toolchain, comparing probe streams
from a second reference build or accepting the next milestone, whichever
comes first.

**SOURCE.** The B3 repair pins 24 staged declarations, including 13 in
`nat.ml` arithmetic. Revisit the pins at the first renewal and retain
the library-origin check.
