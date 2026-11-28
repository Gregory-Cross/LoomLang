# Slice 1 coverage register · B21

**PROPOSED · Register open.** B1, B2, B9 and B10 have trial rules and finite outside-model evidence. Add has an earlier, edition-specific execution receipt. The outside Sub debt is closed for its named capture. B3 has trial rules, scoped prepayment evidence and a paper comparison. B4 has trial rules and a paper comparison. The B3 and B4 row 08 executable checks and whole-slice comparison remain open. All three B11, B14 and B16 trials have scoped paper comparisons, with row 08 OPEN / NOT RUN for each. B13 and B15 also have scoped paper comparisons and separate row 08 debts. B7 has a scoped paper comparison and an open executable and control-account debt.

**Register path** · `docs/spec/evaluator/B21-COVERAGE-REGISTER.md`. Original register snapshot `29b352c3d759e0272daa66b2853af6d507b0f389`.

For the original register edition, take REGISTER.json and GENERATE-REGISTER.py from the local reviews folder `2026-11-28-CODEX-D-B21-REGISTER-AND-SUB-DEBT-R1` and apply the substitutions in `2026-11-28-CODEX-G-B21-REGISTER-REVIEW/REVIEW.md` to a fresh copy of the JSON. References to 0617 identify the drafting inputs listed in that package. For later editions, record each changed row’s governing bytes, disposition and receipt, and regenerate the page. The B9/B10 receipts and this B3 and Sub update supplement that edition. The source table binds their later receipts. The index links to the individual subjects and edges.

## How to read the register

A *start* fixes the offered state, grant, scope and intervention schedule. An *observer* selects the facts visible at an export. A *producer* is the implementation that emitted the record at the reached transition. An *edition* binds exact source bytes. A *separator* is the first case chosen to distinguish competing readings. A *receipt* binds an actual result to its subject and inputs.
**J** checks a judgment on fixed premises with an independent derivation and changed-premise/conclusion controls. **E** checks an actual outside event emission with separate trace comparison and witness decoding at the same start, descriptor, grant and observer. **X** requires independently identified real builds, compiler, host and observations at the slice boundary. Passing a component check cannot establish its composition.
**Disposition.** Included identifies the scope under review, not a pass. Excluded names the relevant authority and boundary. Unresolved retains a pending decision, price, source, artifact or threshold. NOT RUN means the named evidence is absent. Actual receipts and controls are SOURCE when bound; appointments, new inputs and control designs are PROPOSED. Negative controls that correctly reject are successful checks; failed, missing, incomplete or capped evidence remains visible at its original scope.
**Edition convention.** DES and FORM denote the exact editions in the source table. Unless a different descriptor is identified, an open row has no bound numerical execution profile. A J result on supplied premises cannot choose the missing tariff. Proposed owners name evidence responsibilities, not dispatches; Claude A resolves staffing, exposure and ordering. The owner decides changes of standing, publication, profile adoption or phase authority.

## Coverage index

| Batch | Status in this snapshot | Subjects and edges |
|---|---|---|
| Baseline | Installed rule; see the edition-specific receipt | [Add · execution edition](#base-add), [Truncated subtraction · outside debt closed](#base-sub) |
| B1 | Installed | [Multiply](#b01-mul), [Admitted arithmetic wrong kind](#b01-kind) |
| B2 | Installed | [Top entry](#b02-entry), [Literal read](#b02-literal), [Local read](#b02-local) |
| B3 | Draft rules and paper evidence. Row 08 open. | [Ordinary call](#b03-call), [Let binding and forwarding](#b03-let), [Ordered arguments](#b03-arguments), [Optional completed-result reuse](#b03-reuse), [Row 08 debt](#b03-row08), [Prepayment](#b03-prepayment) |
| B4 | Draft rules and paper evidence. Row 08 open. | [Tuple construction](#b04-tuple), [Case construction](#b04-case), [Row 08 debt](#b04-row08) |
| B5 | Open | [Completed memo hit](#b05-hit), [Memo miss and tentative key](#b05-miss), [Memo completion](#b05-completion) |
| B6 | Draft trial · Row 08 OPEN / NOT RUN · foreign-else held | [Declaration and branch validity](#b06-validity), [In-choice case selection and binding](#b06-selection), [Current foreign-subject result](#b06-foreign), [Foreign-else extension](#b06-foreign_else), [Row 08 debt](#b06-row08) |
| B7 | Draft trial · Row 08 OPEN / NOT RUN | [Loop initialization](#b07-init), [Paid loop turn](#b07-turn), [Natural loop termination](#b07-end), [Non-natural loop bound](#b07-non_natural), [Row 08 debt](#b07-row08) |
| B8 | Open | [Ordinary divmod](#b08-divmod), [Divmod by zero: selected values](#b08-zero_select), [Divmod by zero: constructed pair](#b08-zero_tuple), [Natural comparison](#b08-compare) |
| B9 | Installed | [Left shift](#b09-shl), [Right shift](#b09-shr), [K-1 selection and pre-entry refusal](#b09-kind-admission) |
| B10 | Installed | [AND](#b10-and), [OR](#b10-or), [XOR](#b10-xor), [K-1 selection and pre-entry refusal](#b10-kind-admission) |
| B11 | Draft trial · Row 08 OPEN / NOT RUN | [Tuple get in range](#b11-get), [Tuple get outside range](#b11-get_outside), [Tuple length](#b11-length), [Row 08 debt](#b11-row08) |
| B12 | Open; byte slice and hash held | [Byte get in range](#b12-get), [Byte get outside range](#b12-get_outside), [Byte length](#b12-length), [Byte concatenation](#b12-concat), [Held byte slice](#b12-slice), [Held byte hash](#b12-hash) |
| B13 | Draft trial · Row 08 OPEN / NOT RUN | [Syntactic totality](#b13-totality), [Bounded checker answer](#b13-checker), [Row 08 debt](#b13-row08) |
| B14 | Draft trial · Row 08 OPEN / NOT RUN | [G-Ctx](#b14-context), [First-match G-Rule](#b14-first-match), [Unmatched-call failure](#b14-unmatched), [Row 08 debt](#b14-row08) |
| B15 | Draft trial · Row 08 OPEN / NOT RUN | [Ordered membership guards](#b15-membership), [Ordered condition tests](#b15-conditions), [Evaluated-symbol result check](#b15-result), [Row 08 debt](#b15-row08) |
| B16 | Draft trial · Row 08 OPEN / NOT RUN | [Term and rule admission in context](#b16-admission), [Contextual membership obligation generation](#b16-obligations), [Direct evidence and status](#b16-status), [Row 08 debt](#b16-row08) |
| B17 | Open | [Narrower use-once check](#b17-source-check), [Reference activation and ownership account](#b17-reference-account) |
| B18 | Open | [Store/content identity and dependencies](#b18-store), [Meaning manifest plus uses](#b18-meaning), [Artefact manifest check](#b18-artefact) |
| B19 | Open | [Ask/output suspension](#b19-ask), [Refused reply, retry or unanswered wait](#b19-reply-wait), [Successful done continuation](#b19-resume) |
| B20 | Open | [Outcome and report classification](#b20-outcome), [Result, failure and physical-stop observation](#b20-observation), [Comparison verdict](#b20-comparison) |
| Joins | Open composition boundary | [Entry → call → ordered arguments → let/body](#join-entry-calls), [Call/constructor → memo and case](#join-constructors), [Loop / arithmetic and data operations](#join-iter-primitives), [Admission and totality → guarded matching and Ask](#join-guards), [Ownership / manifests → request, reply and comparisons](#join-request-outcome) |
| Change | Conditional reopening | [Shared work, holds, commit and projection](#change-funding), [Shared emitter, accessor, decoder or capture](#change-origin), [Resolution, store, locks and stage dependencies](#change-identity) |
| B21 | Open release obligation | [Execution-record and replay judgment](#b21-replay), [Finish check 1 · independent evaluator agreement](#b21-x1), [Finish check 2 · compiled versus reference](#b21-x2), [Finish check 3 · narrower use-once check](#b21-x3), [Finish check 4 · root manifest names the actual tools](#b21-x4), [Corpus, incomplete remainder and owner decision](#b21-corpus) |

## Subject records

<a id="base-add"></a>

### BASE.add · Add · execution edition

**Installed rule · historical E receipt.** A private prefix has earlier commits before a controlled host stop at the selected addition.

| P6 field | Disposition and evidence |
|---|---|
| Governing edition / descriptor | pilot-pair; ADD-HIST governed the original capture. Current DES underlies the account wording in ADD; FORM R7.1 E/OC2. |
| Prerequisites | ADD-HIST and FORM R7.1 govern the original pilot-pair capture. Fix its admitted start, scope, grant, schedule and observer. ADD records the refreshed account wording under DES. |
| Intended producer and observer | Add producer, ordinary and pilot exact at b; at the interrupt the latter buys the cumulative prior pair. |
| Actual producer and observer | Historical outside producer and independent trace comparison/decoder. Ordinary and the pilot’s linked exact observer bought their own fields. |
| Case classes | Cases 01–20 then cover work/ construction refusal, exact sizing, commit and controlled interruption. |
| First separating case | Case 21 first: recover cumulative committed pair and most recent debit separately after the two private preparation events. |
| Nominated evidence owner | Proposed: D maintains the rule; separate G trace and Q witness reviewers check the emitter. |
| Positive controls | 42 selected public views and 46 genuine witnesses agreed; four witnesses were for private preparations. |
| Negative, missing or unsuccessful controls | 18 altered private records rejected; withholding both selected events reported them missing. Legacy N8 scalar price cannot supply this pair. |
| Included | Installed Add rule and its historical 21/42/46 receipt. |
| Excluded on authority | No separate authority exclusion for this row. |
| Unresolved | Reopen affected evidence on descriptor, model path, projection or account-sampling changes. |
| NOT RUN | Project evaluator, compiled comparison and physical qualification. |
| J · judgment | Source or paper support as cited; no separate whole-slice J clearance. |
| E · execution | Finite outside run on the original 21 starts. No execution of the refreshed wording is claimed. |
| X · actual-build comparison | NOT RUN. |
| Sources | ADD · sample instants · ADD-CASES · case 21 · IMPORTS:L5–13 · GAPS · Add · PLAN · Baseline Sub debt |

<a id="base-sub"></a>

### BASE.sub · Truncated subtraction · outside debt closed

**SOURCE · Outside execution CLOSED for the named capture.** The installed paper rule covers header-only work cuts, width-certified versus unresolved demand, funded measurement, construction refusal and commit. The outside receipt is scoped to that fixed selection.

| P6 field | Disposition and evidence |
|---|---|
| Governing edition / descriptor | sub-pair. Paper derivations on ADD-HIST. Outside subject governed by SUB and IMPORTS. |
| Prerequisites | Subject-neutral harness and prelaunch review, fixed operands and scopes, exposure declarations, reviewed invocation and protected runtime/source files. SUB-PRELAUNCH records its initial host hold. SUB-LAUNCH records the realized stable launch on the reviewed R1 bytes. |
| Intended producer and observer | Fresh outside emitter, paper-sub, trial/sub.site, visit 1, export b, ordinary and linked-exact on fresh starts. |
| Actual producer and observer | R1 outside Sub emitter SUB-PRODUCER, invoked by SUB-INVOCATION. G and Q checked the original SUB-CAPTURE under both observers. G-COMPARE binds the harness, entry, source, schedule, launch and exposures. Its comparison is CLEAR. Q-SUB-DECODE records decode PASS. Q-SUB-PARITY records original-stream parity PASS with copied scripts and the sealed interpreter at its original path. |
| Case classes | S01–S28 on obtained naturals, ordered operands including aliases, zero crossing, width regimes, clipped deficits and grant boundaries. |
| First separating case | S07 uses the same reference in both operand positions. Run ordinary and then linked-exact on fresh starts with the supplied grant. |
| Nominated evidence owner | D maintains the rule. G compared the original stream and Q independently decoded it and checked backing access for the named producer. |
| Positive controls | G joined the original events and projections. Q matched the genuine frames and checked funded size and emission access with no forbidden carrier read in the clean probe. G-LEDGER binds the per-offer counts and origins. |
| Negative, missing or unsuccessful controls | G’s single-field controls and shared-error independence calibration rejected as intended. Q’s mutation and omission controls rejected as intended. Q’s first parity attempt failed because moving the interpreter changed the recorded path. Q-SUB-PARITY preserves the interpreter identity, reproduces the complete original stream and detects planted backing reads. |
| Included | Reconciled Sub paper derivations and the fixed outside execution covered by G and Q. |
| Excluded on authority | No separate authority exclusion within this selection. |
| Unresolved | Reopen the affected receipts on a change to the actual producer, trial indices, evidence or observer. Untested edges, project execution and corpus coverage remain open. |
| NOT RUN | Project evaluator and project decoder, controlled host interruption and production qualification. |
| J · judgment | Paper agreement. SUB-VERDICT records normalization and retained identities. |
| E · execution | **CLOSED** on SUB-CAPTURE SHA-256 `304d88ed3604e24d18f5b5a10c247207616e77b703bea46c7d7dd453ab110ce8`. G compare CLEAR, Q original decode PASS and Q original-stream parity rerun PASS on that subject. |
| X · actual-build comparison | NOT RUN. |
| Sources | SUB · STARTS · VECTORS · SUB-VERDICT · IMPORTS · SUB-PRELAUNCH · SUB-LAUNCH · SUB-PRODUCER · SUB-INVOCATION · SUB-CAPTURE · G-COMPARE · G-LEDGER · Q-SUB-DECODE · Q-SUB-PARITY |

<a id="b01-mul"></a>

### B01.mul · Multiply

**Installed · finite trial.** Price versus exact value when a width-one operand can be zero or one.

| P6 field | Disposition and evidence |
|---|---|
| Governing edition / descriptor | b1-pair / MUL, DES, FORM R7.1 |
| Prerequisites | Fix DES, FORM R7.1, the named descriptor, offered input bindings and limits (including any absence), scope, schedule and observer. A reached event requires successful admission and configuration. Record a pre-entry report separately whenever the trial includes such an offer. |
| Intended producer and observer | Outside producer, separately under ordinary and linked trial-exact at b. |
| Actual producer and observer | B1 outside emitter at each named occurrence; ordinary and linked trial-exact. Independent trace and decoder receipts on the same capture. |
| Case classes | Widths, ordered bindings, aliases and funded scans at zero construction. |
| First separating case | G01 first: 0×5 at (53,0), then G02 with 1×5. Keep {1,3} without filling 2. |
| Nominated evidence owner | Proposed: D maintains the rule; separate G trace and Q witness reviewers check the emitter. |
| Positive controls | The B1 comparison checked private records and both public views. Across the B1 diagnostic, 24 work refusals made zero backing lookups. A funded size pass with zero construction credit reached the live probe. The 34 funded scans made 316 digit fetches (B1-CASES L54–58). |
| Negative, missing or unsuccessful controls | Decoder rejected altered private records; removing G01 trial-exact witness with projection retained reported a missing event. |
| Included | Installed B1 trial. |
| Excluded on authority | No separate authority exclusion for this row. |
| Unresolved | Wider domain and production evidence. |
| NOT RUN | Project evaluator, compiled comparison and physical qualification. |
| J · judgment | Source or paper support as cited; no separate whole-slice J clearance. |
| E · execution | Finite B1 outside run; family total 54 reached witnesses, G25 reports counted separately. |
| X · actual-build comparison | NOT RUN. |
| Sources | B1-CASES · G01–G28 and admission offer · MUL · KIND · GAPS · Mul · IMPORTS · B1 · PLAN:L56 |

<a id="b01-kind"></a>

### B01.kind · Admitted arithmetic wrong kind

**Installed · finite trial.** Select existing none, refuse work, or refuse admission before an event.

| P6 field | Disposition and evidence |
|---|---|
| Governing edition / descriptor | b1-pair / KIND, DES, FORM R7.1 |
| Prerequisites | Fix DES, FORM R7.1, the named descriptor, offered input bindings and limits (including any absence), scope, schedule and observer. A reached event requires successful admission and configuration. Record a pre-entry report separately whenever the trial includes such an offer. |
| Intended producer and observer | Outside producer, separately under ordinary and linked trial-exact at b. |
| Actual producer and observer | B1 outside emitter at each named occurrence; ordinary and linked trial-exact. Independent trace and decoder receipts on the same capture. |
| Case classes | Ordered kind contributions, reversed slots, aliases, wrong-kind Add/Sub and pre-entry. |
| First separating case | G18/G19: identical tuple and natural 5, W=5 versus 4, C=0. G25 offers an unbound second handle. |
| Nominated evidence owner | Proposed: D maintains the rule; separate G trace and Q witness reviewers check the emitter. |
| Positive controls | Paid selection constructs no natural. Each G25 observer offer had only a pre-entry report. |
| Negative, missing or unsuccessful controls | With all 54 B1 event witnesses withheld and their projections retained, the decoder reported 54 missing across the batch and still validated both G25 admission reports. |
| Included | Installed B1 trial. |
| Excluded on authority | KIND prices obtained naturals, tuples and built-in none at this dispatch. A wrong-kind event requires at least one non-natural among these forms. Two naturals use their arithmetic row. Unsupported descriptor/input combinations are refused before execution. |
| Unresolved | Pre-entry report presentation and production evidence layout. |
| NOT RUN | Project evaluator, compiled comparison and physical qualification. |
| J · judgment | Source or paper support as cited; no separate whole-slice J clearance. |
| E · execution | Finite B1 model, same capture as Mul. |
| X · actual-build comparison | NOT RUN. |
| Sources | B1-CASES · G01–G28 and admission offer · MUL · KIND · GAPS · Mul · IMPORTS · B1 · PLAN:L56 |

<a id="b02-entry"></a>

### B02.entry · Top entry

**Installed · finite trial.** Resolve/admit before entry; unpaid entry suppresses the body.

| P6 field | Disposition and evidence |
|---|---|
| Governing edition / descriptor | b2-pair / ENTRY, DES, FORM R7.1 |
| Prerequisites | Fix DES, FORM R7.1, the named descriptor, offered input bindings and limits (including any absence), scope, schedule and observer. A reached event requires successful admission and configuration. Record a pre-entry report separately whenever the trial includes such an offer. |
| Intended producer and observer | At b, compare ordinary outcome and linked exact selected top.body debit plus available pair on a fresh start per observer. |
| Actual producer and observer | B2-CASES L79–89 binds the B0 outside producer and capture under ordinary and linked exact. Its diagnostic observed zero payload lookups on 14 work cuts and one export lookup after body commit on each of 18 funded returns. T03 (local) and T11 (literal) activated the backing-store trap. Validation and interning preceded the probe. A new build claiming this discipline needs its own bound probe, parity and calibration (READ-CONTROL L36–40, L54). |
| Case classes | Missing limit, unadmitted input, work at entry or body, and admitted return. |
| First separating case | T01 pays for entry and stops at the body. T05 stops at entry. T17 lacks the offered handle’s admission binding. T18 has a binding and supplies C but omits W. The two pre-entry faults were exercised separately. |
| Nominated evidence owner | Proposed: D maintains the rule; separate G trace and Q witness reviewers check the emitter. |
| Positive controls | Paid entry binds immutable input. Pre-entry reports were verified without event projections. |
| Negative, missing or unsuccessful controls | The decoder rejected an event attached to the T17 pre-entry refusal. With all 58 B2 witnesses withheld, it still validated four pre-entry reports. The trace comparison also detected a change of refusal class (B2-CASES L81). |
| Included | Installed B2 (P-Top and the (1,0) prices retain proposal standing). |
| Excluded on authority | No separate authority exclusion for this row. |
| Unresolved | Configuration/admission order on a start with both faults; production layout and host interruption. |
| NOT RUN | Project evaluator, compiled comparison and physical qualification. |
| J · judgment | Source or paper support as cited; no separate whole-slice J clearance. |
| E · execution | Finite joint B2 E: 18 starts, 58 reached-event witnesses, 32 public projections; four pre-entry reports separate. |
| X · actual-build comparison | NOT RUN. |
| Sources | B2-CASES:T01–T18, independent checks · ENTRY · LITERAL · LOCAL · IMPORTS · B2 · GAPS · Top entry · PLAN:L57 |

<a id="b02-literal"></a>

### B02.literal · Literal read

**Installed · finite trial.** Select pooled literal only at paid body occurrence.

| P6 field | Disposition and evidence |
|---|---|
| Governing edition / descriptor | b2-pair / LITERAL, DES, FORM R7.1 |
| Prerequisites | Fix DES, FORM R7.1, the named descriptor, offered input bindings and limits (including any absence), scope, schedule and observer. A reached event requires successful admission and configuration. Record a pre-entry report separately whenever the trial includes such an offer. |
| Intended producer and observer | At b, compare ordinary outcome and linked exact selected top.body debit plus available pair on a fresh start per observer. |
| Actual producer and observer | B2-CASES L79–89 binds the B0 outside producer and capture under ordinary and linked exact. Its diagnostic observed zero payload lookups on 14 work cuts and one export lookup after body commit on each of 18 funded returns. T03 (local) and T11 (literal) activated the backing-store trap. Validation and interning preceded the probe. A new build claiming this discipline needs its own bound probe, parity and calibration (READ-CONTROL L36–40, L54). |
| Case classes | Equal-content input vs distinct literal, zero and wide natural. |
| First separating case | T03 (local) and T04 (literal) form the designated paid pair. The return and both public views agree, while the private source binding and selected reference differ. T01 and T02 distinguish the sources on refusal (B2-CASES L73–75). |
| Nominated evidence owner | Proposed: D maintains the rule; separate G trace and Q witness reviewers check the emitter. |
| Positive controls | T04 selected literal’s pooled node; ordinary return agrees with T03 local. |
| Negative, missing or unsuccessful controls | Decoder rejected the substituted equal input alias. |
| Included | Installed B2 (P-Top and the (1,0) prices retain proposal standing). |
| Excluded on authority | IMPORTS L31 limits B2 to reached natural literal occurrences in admitted programs. Pre-run literal checking and interning are outside the grant and the event relation. |
| Unresolved | Configuration/admission order on a start with both faults; production layout and host interruption. |
| NOT RUN | Project evaluator, compiled comparison and physical qualification. |
| J · judgment | Source or paper support as cited; no separate whole-slice J clearance. |
| E · execution | Finite joint B2 E: 18 starts, 58 reached-event witnesses, 32 public projections; four pre-entry reports separate. |
| X · actual-build comparison | NOT RUN. |
| Sources | B2-CASES:T01–T18, independent checks · ENTRY · LITERAL · LOCAL · IMPORTS · B2 · GAPS · Top entry · PLAN:L57 |

<a id="b02-local"></a>

### B02.local · Local read

**Installed · finite trial.** Read resolved parameter from committed entry binding.

| P6 field | Disposition and evidence |
|---|---|
| Governing edition / descriptor | b2-pair / LOCAL, DES, FORM R7.1 |
| Prerequisites | Fix DES, FORM R7.1, the named descriptor, offered input bindings and limits (including any absence), scope, schedule and observer. A reached event requires successful admission and configuration. Record a pre-entry report separately whenever the trial includes such an offer. |
| Intended producer and observer | At b, compare ordinary outcome and linked exact selected top.body debit plus available pair on a fresh start per observer. |
| Actual producer and observer | B2-CASES L79–89 binds the B0 outside producer and capture under ordinary and linked exact. Its diagnostic observed zero payload lookups on 14 work cuts and one export lookup after body commit on each of 18 funded returns. T03 (local) and T11 (literal) activated the backing-store trap. Validation and interning preceded the probe. A new build claiming this discipline needs its own bound probe, parity and calibration (READ-CONTROL L36–40, L54). |
| Case classes | Resolved slot, empty prefix, refused and paid reads, equal value in pool. |
| First separating case | T03 (local) and T04 (literal) form the designated paid pair. The return and both public views agree, while the private source binding and selected reference differ. T01 and T02 distinguish the sources on refusal (B2-CASES L73–75). |
| Nominated evidence owner | Proposed: D maintains the rule; separate G trace and Q witness reviewers check the emitter. |
| Positive controls | T03 bound its reference to entry’s parameter, preserving private source identity. |
| Negative, missing or unsuccessful controls | Substitution of the equal pooled node rejected; withholding T03 exact body witness left one missing. |
| Included | Installed B2 (P-Top and the (1,0) prices retain proposal standing). |
| Excluded on authority | IMPORTS L33 limits B2 to reads of the resolved parameter bound by a paid top entry. Let-bound locals follow P-Let in B3 (LOCAL L13, L23). |
| Unresolved | Configuration/admission order on a start with both faults; production layout and host interruption. |
| NOT RUN | Project evaluator, compiled comparison and physical qualification. |
| J · judgment | Source or paper support as cited; no separate whole-slice J clearance. |
| E · execution | Finite joint B2 E: 18 starts, 58 reached-event witnesses, 32 public projections; four pre-entry reports separate. |
| X · actual-build comparison | NOT RUN. |
| Sources | B2-CASES:T01–T18, independent checks · ENTRY · LITERAL · LOCAL · IMPORTS · B2 · GAPS · Top entry · PLAN:L57 |

<a id="b03-call"></a>

### B03.call · Ordinary call

**Draft rule and paper evidence.** Obtain the ordered arguments before payment and transfer into a fresh callee with paid parameter bindings.

| P6 field | Disposition and evidence |
|---|---|
| Governing edition / descriptor | b3-pair under DES D1848–58, D1915–19, D1962 and FORM R7.1. B3-PRICE fixes the work rate for arity two or greater and requires the run-wide check. The existing unary rate continues. The paired transition and trial construction standing follow CALL. |
| Prerequisites | B2 trial leaf rules, fixed resolved program, complete admission and binding maps, supplied grants, selection, schedule and sole serial root. The case page names the same fresh ordinary and linked-exact runs. |
| Intended producer and observer | Executable outside emitter under each fixed observer, with an independent trace comparison and independent origin and witness decoding on its original capture. |
| Actual producer and observer | S and F supplied independent paper derivations for both observers. D independently derived the R3 records and compared both readers’ results. Row 08 has no emitted capture. |
| Case classes | G09–G17 vary the offered handle map, grant and resolved call graph, including self and mutual calls. |
| First separating case | G09–G11 hold P01 and its argument order fixed across three work grants. Compare the independently derived records. |
| Nominated evidence owner | Proposed outside emitter author with cleared inputs, separate G and Q appointments for same-capture trace and origin/decoder review. |
| Positive controls | Paper comparison checks original resolved caller site, argument-to-paid-event links, one call debit and the callee’s own read. |
| Negative, missing or unsuccessful controls | The paper control changes the origin of a nested argument’s witness while leaving it earlier and paid. Check same-activation and designated-event identity. The executable controls remain open. |
| Included | Unmarked positive-arity call in the fixed trial, ordered staging and no separate charge for transfer into the same body. |
| Excluded on authority | Nullary pricing and admission are outside the owner’s choice. Marked call and reuse conditions have separate subjects. |
| Unresolved | Row 08, F1 wider graphs, F2 nested accounts, physical staging/backing and project qualification. |
| NOT RUN | Outside emission and its origin/decoder controls, project execution and actual-build comparison. |
| J · judgment | Math2 proof and Q CLEAR WITH CHANGES for the frozen prepayment premise. Row 07 papers agree on the trial records. See [prepayment](#b03-prepayment). |
| E · execution | OPEN / NOT RUN, see the [row 08 debt](#b03-row08). |
| X · actual-build comparison | NOT RUN. See the separate B21 obligations. |
| Sources | CALL · B3-CASE-INPUTS · B3-STARTS · R3-SEAL · B3-SOURCE · B3-PACKET · B3-PRICE · B3-PRICE-LINE · B3-ROW07 · MATH2-CALL · Q-CALL · IMPORTS · PLAN L58 |

<a id="b03-let"></a>

### B03.let · Let binding and forwarding

**Draft rule and paper evidence.** Bind the obtained initializer reference in the existing activation and evaluate the body with the remainder.

| P6 field | Disposition and evidence |
|---|---|
| Governing edition / descriptor | b3-pair under DES D1142, D1850, D1860, D1946 and D2483. P-Let is decided. LET gives the paired trial instance. |
| Prerequisites | B2 trial leaf rules, fixed resolved program, complete admission and binding maps, supplied grants, selection, schedule and sole serial root. The case page names the same fresh ordinary and linked-exact runs. |
| Intended producer and observer | Executable outside emitter under each fixed observer, with an independent trace comparison and independent origin and witness decoding on its original capture. |
| Actual producer and observer | S and F supplied independent paper derivations for both observers. D independently derived the R3 records and compared both readers’ results. Row 08 has no emitted capture. |
| Case classes | G18–G28 vary the number of written calls, uses of a bound reference, and the initial work grant. |
| First separating case | G18–G21 contrast P04’s two written calls with P05’s initializer bound once and read twice on matched grants. |
| Nominated evidence owner | Proposed outside emitter author with cleared inputs, separate G and Q appointments for same-capture trace and origin/decoder review. |
| Positive controls | Paper comparison checks the initializer’s returned identity, distinct local reads and lexical scope in the existing activation. |
| Negative, missing or unsuccessful controls | The fixed cuts separate initializer and body effects. Executable controls for initializer replay and a spurious new let activation remain open. |
| Included | Core let at the resolved source site with lexical extension, discharge and forwarding at trial standing. |
| Excluded on authority | The general lowering, inlining and use-once record are outside these trials. |
| Unresolved | Row 08, backing and record qualification, and a direct let argument start beyond this grid. |
| NOT RUN | Outside emission and its origin/decoder controls, project execution and actual-build comparison. |
| J · judgment | Row 07 paper agreement for the fixed cases. In the proof a returned let forwards its body’s designated paid witness. |
| E · execution | OPEN / NOT RUN, see the [row 08 debt](#b03-row08). |
| X · actual-build comparison | NOT RUN. See the separate B21 obligations. |
| Sources | LET · CALL · B3-CASE-INPUTS · B3-STARTS · R3-SEAL · B3-ROW07 · MATH2-CALL · Q-CALL · IMPORTS · PLAN L58 |

<a id="b03-arguments"></a>

### B03.arguments · Ordered arguments

**Draft rule and paper evidence.** Thread state and balances through each written position in order, preserving the first cut.

| P6 field | Disposition and evidence |
|---|---|
| Governing edition / descriptor | b3-pair under DES D1128, D1848–58 and D1866. ARGS gives the paired trial instance with structural list concatenation. |
| Prerequisites | B2 trial leaf rules, fixed resolved program, complete admission and binding maps, supplied grants, selection, schedule and sole serial root. The case page names the same fresh ordinary and linked-exact runs. |
| Intended producer and observer | Executable outside emitter under each fixed observer, with an independent trace comparison and independent origin and witness decoding on its original capture. |
| Actual producer and observer | S and F supplied independent paper derivations for both observers. D independently derived the R3 records and compared both readers’ results. Row 08 has no emitted capture. |
| Case classes | G01–G08 vary child order, repeated references and work grants. |
| First separating case | G01 and G03 permute two child sites at equal grants. Compare the independently derived records in the supplied order. |
| Nominated evidence owner | Proposed outside emitter author with cleared inputs, separate G and Q appointments for same-capture trace and origin/decoder review. |
| Positive controls | Paper comparison checks ordered positions, reference identities, each earlier debit and the first unpaid site and visit. |
| Negative, missing or unsuccessful controls | Paper mutations test reusing one witness for two positions or spending a nested witness twice. Executable omission, spurious-body and prefix checks remain open. |
| Included | Written left-to-right argument evaluation and the run-wide witness rule on reached ordinary calls. |
| Excluded on authority | Shared-node evaluation policy, marked calls and optional reuse are outside this selection. |
| Unresolved | Row 08 and the F1 and F2 extensions. |
| NOT RUN | Outside emission and its origin/decoder controls, project execution and actual-build comparison. |
| J · judgment | Row 07 paper agreement on argument order and prepayment for the fixed cases, with separate proof scope in the prepayment record. |
| E · execution | OPEN / NOT RUN, see the [row 08 debt](#b03-row08). |
| X · actual-build comparison | NOT RUN. See the separate B21 obligations. |
| Sources | ARGS · CALL · B3-CASE-INPUTS · B3-STARTS · R3-SEAL · B3-ROW07 · MATH2-CALL · Q-CALL · IMPORTS · PLAN L58 |

<a id="b03-row08"></a>

### B03 · executable outside check

**SOURCE · Row 08 OPEN / NOT RUN.** The fixed b3-pair inputs use resolved programs, a sole serial root, no scheduled interruption and fresh starts under ordinary and linked-exact. Row 07 compared their paper results. [Case inputs](CASES-CALL-LET-ARGS.md)

**PROPOSED · Closure.** Bind the fixed rules, starts and grants, descriptor, schedule, selected site and visit, observers, producer source, launch and exposure declarations. Have the outside producer emit at the actual transition. On that same capture require independent trace comparison and independent decoding, with exact origin, missing-event and projection checks. Cover the preserved paid prefix after a cut, wrong-site and wrong-visit cases, duplicate entry debits, spurious call or body events, and distinct earlier same-activation assignments at reached quotes, including the final refusal. Test altered and withheld witnesses. Verify access properties independently at their backing boundary when claimed. Count pre-entry reports separately from reached events and preserve each result on its bound bytes. Project execution, qualification and the whole-slice comparison retain separate gates. [Evaluator evidence and gaps](COVERAGE-GAPS.md)

<a id="b03-prepayment"></a>

### B03 · prepayment proof and open premises

**INFERENCE.** MATH2-CALL proves the injective assignment for resolved finite body trees, ordered evaluation, positive arity, an uninterrupted serial root, unmarked calls, reuse off and positive work for paid events. Q-CALL is CLEAR WITH CHANGES. For each obtained position at a reached quote, a distinct paid event in its argument’s evaluation and caller activation comes strictly before the quote, including when the quote refuses. A returned call supplies its caller-site commit. A returned let forwards its body’s designated witness. The theorem also covers the obtained prefix of an argument list that cuts. [Rule](CALL.md#prepayment-check)

**SOURCE / INFERENCE · Review disposition.** Q’s changes concern the proof report and handoff. Use the count of positions at reached quotes for the quote bound. Count all obtained positions separately when a list can cut first. After paid top entry the run-wide count can exclude that entry from the eligible commits. At a quote use commits strictly before it. For a single activation use the unshifted count. A refusal creates no parameter binding. Induction ranges over all returned evaluations, and charge crossing and return without crossing are distinct cases. Physical staging, cleanup and compiler qualification require separate evidence. [Call evidence](CALL.md#price-and-evidence)

**PROPOSED · Follow-up.** F1 arises if a wider graph format is admitted. Sharing one evaluated child across distinct positions can make the assignment collide. Reevaluation per incoming edge can preserve injection with distinct dynamic visits. A policy for a wider format remains open. F2 arises with nested caps. A quote-only cap can lack the witnesses paid by its caller even when run-wide injection holds. A same-payer local bound needs its own fixed payer boundary, for example a body-entry cap. Both questions are outside the frozen serial-root evidence.

<a id="b03-reuse"></a>

### B03.reuse · Optional completed-result reuse

**Open · subject work authorized.** Potential reuse at identical free values has five invisibility conditions.

| P6 field | Disposition and evidence |
|---|---|
| Governing edition / descriptor | DES D1142–1154. Working rule with individually decided restrictions; §15.7 memo is separate. |
| Prerequisites | B2; resolved program, lexical environment, ordered argument expressions, initial balances and memo. |
| Intended producer and observer | Independent derivation and outside judgment checker on the declared premises. |
| Actual producer and observer | DES D1154 and D2641 report 44 independently checked cases of the local reuse condition. Removing copyability duplicated and twice consumed one use-once result. With copyability required, only the ordinary term was reused. The bound inputs supply no current B3 subject derivation or trial producer and observer receipt. |
| Case classes | Completed versus active term; copyable versus use-once result; same node at different variable values. |
| First separating case | Compare a completed pure copyable calculation with one producing a use-once value at two occurrences. |
| Nominated evidence owner | Proposed D/B for rule and independent premises, G for source check, Q for outside checker. |
| Positive controls | Planned: Check no fresh making, no effect/open choice, no use-once consumption, a copyable result and no sequence access. |
| Negative, missing or unsuccessful controls | Planned: Reject reuse based only on term identity or while the prior run remains unfinished. |
| Included | Included as an open judgment. |
| Excluded on authority | No authority-based exclusion recorded within this edge. |
| Unresolved | Bind observability premises and descriptor before accounting for any reuse. |
| NOT RUN | Independent derivation with contrasting control; generated producer comparison. |
| J · judgment | Open; valid derivation and changed-premise/conclusion control outstanding. |
| E · execution | Pre-entry or premise judgment only; no reached-event claim. |
| X · actual-build comparison | NOT RUN; requires qualified real producers and generated comparisons at B21. |
| Sources | PLAN:L58 · BASEPLAN:L19 · DES:D1142–1154 · P6:L5–7,19–27 |

<a id="b04-tuple"></a>

### B04.tuple · Tuple construction

**Draft trial rule · row 07 paper evidence.** Pay for the header and every obtained field position. [Rule](TUPLE.md) · [Case inputs](CASES-TUPLE-CASE.md)

| P6 field | Disposition and evidence |
|---|---|
| Governing edition / descriptor | b4-pair. DES D1862, D1900, D1941, D1946, D1952–58 and D1963. Candidate (s+j+1,j+1), with contributions counted in written field order. |
| Prerequisites | Admitted resolved program and references, B2 entry and reads, exact field contribution metadata and one serial root. The composition table imports the installed B3 transitions at the B4 trial scope. |
| Intended producer and observer | Outside emitter at the reached transition, then an independent trace comparison and independent decoder on that capture. Ordinary and linked-exact at export b over fresh starts from the same grid. |
| Actual producer and observer | Row 07 paper agreement on 41 fixed starts across B4 under both observers on the R4 reader edition. This is paper evidence. |
| Case classes | Empty and nonempty tuples, repeated fields, nested construction, equal and unequal ordered content and lexical forwarding. |
| First separating case | A repeated two-position tuple with construction allowance varied at fixed work. |
| Nominated evidence owner | Proposed D/B for rules and derivation, S/F for paper and emission, G/Q for trace comparison and decoding. |
| Positive controls | Paper comparison covers the paid rows, positional origins and full content identity. An executable check must bind the actual transitions and backing route for any claimed access property. |
| Negative, missing or unsuccessful controls | Paper comparison covers both affordability axes and earlier child cuts. The proposed decoder changes are listed under [row 08](#b04-row08). |
| Included | The tuple rows of the fixed trial, including the scoped tuple-valued let composition. |
| Excluded on authority | Under this descriptor an ordinary case other than built-in none lacks an argument contribution. |
| Unresolved | Executable evidence, the general argument contribution of other cases, physical storage and record representation. |
| NOT RUN | Outside emission, same-capture comparison and decoding, project execution and claimed backing-access or physical qualification. |
| J · judgment | Row 07 paper agreement at the named indices. A separate J receipt is outside the requirements for this E batch. |
| E · execution | OPEN / NOT RUN. See the [row 08 debt](#b04-row08). |
| X · actual-build comparison | NOT RUN. See the separate B21 obligations. |
| Sources | TUPLE · LET · B4-CASE-INPUTS · B4-STARTS · B4-RULE-SEAL · B4-READER-SEAL · B4-SOURCE · B4-PACKET-A · B4-PACKET-Q · B4-ROW07 · B4-ROW07-CHECKS · IMPORTS · PLAN L59 |

<a id="b04-case"></a>

### B04.case · Case construction

**Draft trial rule · row 07 paper evidence.** Build an admitted declaration and alternative around an obtained payload. [Rule](CASE.md) · [Case inputs](CASES-TUPLE-CASE.md)

| P6 field | Disposition and evidence |
|---|---|
| Governing edition / descriptor | b4-pair. The owner enabled candidate D1964 for this revisable trial, at (a(v)+2,2). DES D1864, D1935, D1942, D1958 and D2004 retain their individual standings. |
| Prerequisites | Resolve the declaration and alternative before entry. Validate the supplied argument form in its actual context. Use obtained payloads and the sole serial root. The unary-call composition uses the installed CALL transition and its earlier paid witness. |
| Intended producer and observer | Outside emitter at the reached transition, then an independent trace comparison and independent decoder on that capture. Ordinary and linked-exact at export b over fresh starts from the same grid. |
| Actual producer and observer | Row 07 paper agreement on 41 fixed starts across B4 under both observers on the R4 reader edition. This is paper evidence. |
| Case classes | Natural and tuple payloads, built-in and declared choices, nested forms, call forwarding, configuration and admission reports. |
| First separating case | A fixed alternative with natural payload width or effective allowance varied. |
| Nominated evidence owner | Proposed D/B for rules and derivation, S/F for paper and emission, G/Q for trace comparison and decoding. |
| Positive controls | Paper comparison covers paid case construction on supported payload forms and follows the obtained reference from the preceding evaluation. |
| Negative, missing or unsuccessful controls | Paper comparison checks undeclared choices, out-of-range alternatives and absent contributions before entry. The [row 08 debt](#b04-row08) retains the executable controls. |
| Included | The case and pre-entry rows of the fixed trial and the trial application of the unary-call transition. |
| Excluded on authority | General pricing of cases as operands other than built-in none remains outside this descriptor. Case analysis has its own rule. |
| Unresolved | Executable evidence and representation of reached witnesses, wider argument contributions, physical qualification and the order of simultaneous pre-entry faults. |
| NOT RUN | Outside emission, same-capture comparison and decoding, project execution and claimed backing-access or physical qualification. |
| J · judgment | Row 07 paper agreement at the named indices. A separate J receipt is outside the requirements for this E batch. |
| E · execution | OPEN / NOT RUN. See the [row 08 debt](#b04-row08). |
| X · actual-build comparison | NOT RUN. See the separate B21 obligations. |
| Sources | CASE · CALL · B4-CASE-AUTH · B4-CASE-LINE · B4-CASE-INPUTS · B4-STARTS · B4-RULE-SEAL · B4-READER-SEAL · B4-SOURCE · B4-PACKET-A · B4-PACKET-Q · B4-ROW07 · B4-ROW07-CHECKS · IMPORTS · PLAN L59 |

<a id="b04-row08"></a>

### B04 · executable outside check

**SOURCE · Row 08 OPEN / NOT RUN.** Row 07 binds the fixed B4 paper agreement. The executable outside emitter, same-capture trace comparison and independent decoder remain outstanding. [Case inputs](CASES-TUPLE-CASE.md)

**PROPOSED · Closure.** Bind the B4 rule and input editions, installed CALL and LET imports, descriptor, grants, selected site and visit, schedule, observers, executable producer and invocation. Emit each private witness at its actual reached transition. Independently compare the public records and decode the private records on that same capture. Recover both deficits, ordered sources, distinct occurrences and visits, actual hold and commit order, and the preserved prefix on refusal. Distinguish a pre-entry report from an unreached selection in an admitted run. Exercise missing and altered witnesses, and check any access claim at the relevant backing boundary. Keep project execution and qualification at their separate gates.

**PROPOSED · Decoder controls.** Remove the second, construction deficit from G04. Swap the ordered source witnesses for the second inner tuple in G35. Keep the purchased fields fixed in each control. Require the independent decoder to reject the altered private evidence. B4-ROW07-CHECKS records the paper discriminators, and B4-ROW07-HANDOFF names the corresponding executable controls.

<a id="b05-hit"></a>

### B05.hit · Completed memo hit

**Open.** After evaluating the argument, a matching completed entry supplies an existing result.

| P6 field | Disposition and evidence |
|---|---|
| Governing edition / descriptor | DES D1850–1858,1915–1919,1962. Unary state-free restriction decided; run-local (1,0) paired hit proposed. |
| Prerequisites | B3/4; unary state-free marked definition, obtained argument identity and fixed run-local memo prefix. |
| Intended producer and observer | outside emitter, same-capture trace comparer and decoder, and the observer named by the export. |
| Actual producer and observer | No subject-specific derivation, trial producer or observer receipt supplied in 0617. |
| Case classes | Completed/pending/absent key; wrong argument identity; insufficient hit allowance. |
| First separating case | Use the identical definition and argument with a completed entry in one cache, pending in the other. |
| Nominated evidence owner | Proposed D/B for rule and independent derivation, S/F for paper and emission, G/Q for trace comparison and decoding. |
| Positive controls | Planned: Check completed result identity and absence of ordinary body execution on hit. |
| Negative, missing or unsuccessful controls | Planned: Reject hit on a pending or different key, or a body debit on top of a paid hit. |
| Included | Included as an open subject or event edge. |
| Excluded on authority | A mark on zero- or multiargument definitions is refused before entry under D1915. |
| Unresolved | Bind cache prefix, key identities and observer; separate retained/resumed cache choices. |
| NOT RUN | Subject starts and controls, same-capture trace and decoder review, project comparisons. |
| J · judgment | No separate subject J receipt required for this E batch. |
| E · execution | Open; no matched trace and decoder receipts on a subject capture. |
| X · actual-build comparison | NOT RUN; requires qualified real producers and generated comparisons at B21. |
| Sources | PLAN:L60 · BASEPLAN:L21 · DES:D1850–1858,1915–1919,1962 · P6:L5–7,19–27 |

<a id="b05-miss"></a>

### B05.miss · Memo miss and tentative key

**Open.** Ordinary paid call reserves bounded metadata while body is active.

| P6 field | Disposition and evidence |
|---|---|
| Governing edition / descriptor | DES D1850–1858,1915–1919. An unfinished matching key cannot suppress recursion; private reservation proposed. |
| Prerequisites | B3/4; unary state-free marked definition, obtained argument identity and fixed run-local memo prefix. |
| Intended producer and observer | outside emitter, same-capture trace comparer and decoder, and the observer named by the export. |
| Actual producer and observer | No subject-specific derivation, trial producer or observer receipt supplied in 0617. |
| Case classes | Fresh absent key, matching private key, recursive re-entry with finite grant. |
| First separating case | Re-enter the same pending key; compare with access to the same completed key. |
| Nominated evidence owner | Proposed D/B for rule and independent derivation, S/F for paper and emission, G/Q for trace comparison and decoding. |
| Positive controls | Planned: Verify ordinary entry and bounded private metadata for the new call. |
| Negative, missing or unsuccessful controls | Planned: Reject treating a private pending key as completed or publishing a cached result prematurely. |
| Included | Included as an open subject or event edge. |
| Excluded on authority | No authority-based exclusion recorded within this edge. |
| Unresolved | Bind reserved capacity, scope and release behavior of the named call row. |
| NOT RUN | Subject starts and controls, same-capture trace and decoder review, project comparisons. |
| J · judgment | No separate subject J receipt required for this E batch. |
| E · execution | Open; no matched trace and decoder receipts on a subject capture. |
| X · actual-build comparison | NOT RUN; requires qualified real producers and generated comparisons at B21. |
| Sources | PLAN:L60 · BASEPLAN:L21 · DES:D1850–1858,1915–1919 · P6:L5–7,19–27 |

<a id="b05-completion"></a>

### B05.completion · Memo completion

**Open.** Successful return installs once; an earlier body cut abandons its unfilled entry.

| P6 field | Disposition and evidence |
|---|---|
| Governing edition / descriptor | DES D1915–1919. Paired successful installation and abort cleanup proposed. |
| Prerequisites | B3/4; unary state-free marked definition, obtained argument identity and fixed run-local memo prefix. |
| Intended producer and observer | outside emitter, same-capture trace comparer and decoder, and the observer named by the export. |
| Actual producer and observer | No subject-specific derivation, trial producer or observer receipt supplied in 0617. |
| Case classes | Return followed by another call; interrupted/cut body before return; retained earlier charges. |
| First separating case | Stop immediately before return versus allow that same call to complete and repeat its key. |
| Nominated evidence owner | Proposed D/B for rule and independent derivation, S/F for paper and emission, G/Q for trace comparison and decoding. |
| Positive controls | Planned: Verify only the completed fork supplies the matching entry and that result remains rooted. |
| Negative, missing or unsuccessful controls | Planned: Reject duplicate installation or a phantom hit from the interrupted fork. |
| Included | Included as an open subject or event edge. |
| Excluded on authority | No authority-based exclusion recorded within this edge. |
| Unresolved | Qualify successful return and cutoff at identified phases, including visibility of the prefix. |
| NOT RUN | Subject starts and controls, same-capture trace and decoder review, project comparisons. |
| J · judgment | No separate subject J receipt required for this E batch. |
| E · execution | Open; no matched trace and decoder receipts on a subject capture. |
| X · actual-build comparison | NOT RUN; requires qualified real producers and generated comparisons at B21. |
| Sources | PLAN:L60 · BASEPLAN:L21 · DES:D1915–1919 · P6:L5–7,19–27 |

<a id="b06-validity"></a>

### B06.validity · Declaration and branch validity

**Draft trial judgment · Row 07 paper evidence.** Check the resolved declarations and branch maps and every case in the admission roots. [Choice rule](CHOICE.md)

| P6 field | Disposition and evidence |
|---|---|
| Governing edition / descriptor | DES D1994–2004. Unique choice names decided; name/count/number and recursive validation proposed. |
| Prerequisites | B3/4 for execution; complete declaration/branch tables and identified subject. |
| Intended producer and observer | Independent derivation and outside judgment checker on the declared premises. |
| Actual producer and observer | Row 07 paper comparison of the key and the two independent derivations under ordinary and linked-exact on the [38 fixed starts](CASES-ANALYSIS-CHOICE.md). Executable evidence remains [open](#b06-row08). |
| Case classes | Duplicate number; unknown choice; out-of-range number; valid declaration and nested case. |
| First separating case | G01 and G05 hold the program, offer, grant, display name, ordinal and payload fixed and vary the input descriptor count. [Program-only decision](#b06-g05-decision) |
| Nominated evidence owner | Proposed D/B for rule and independent premises, G for source check, Q for outside checker. |
| Positive controls | Compare the admitted control with the changed choice descriptor and with malformed nested cases in the fixed grid. |
| Negative, missing or unsuccessful controls | Add a fabricated reached-event witness to a pre-entry refusal for the proposed decoder check. Execution is NOT RUN. |
| Included | Trial declaration, branch and root admission, including program-only offered descriptors. |
| Excluded on authority | No authority-based exclusion recorded within this edge. |
| Unresolved | The general outside-descriptor domain and any required diagnostic priority remain open. |
| NOT RUN | Executable outside emission, same-capture trace and decoder checks, and project comparisons. [Row 08 debt](#b06-row08) |
| J · judgment | Row 07 paper agreement on the fixed trial with explicit admission premises. Wider admission remains open. |
| E · execution | Pre-entry judgment with no reached event. [Row 08](#b06-row08) must check refusal evidence and projection absence. |
| X · actual-build comparison | NOT RUN; requires qualified real producers and generated comparisons at B21. |
| Sources | PLAN:L61 · BASEPLAN:L22 · DES:D1994–2004 · P6:L5–7,19–27 |

<a id="b06-selection"></a>

### B06.selection · In-choice case selection and binding

**Draft trial rule · Row 07 paper evidence.** Select a present alternative and bind its payload. An omitted same-choice alternative uses else. [Analysis rule](ANALYSIS.md)

| P6 field | Disposition and evidence |
|---|---|
| Governing edition / descriptor | DES D1996–2012. Q-Case on a subject of the named choice. |
| Prerequisites | B3/4 for execution; complete declaration/branch tables and identified subject. |
| Intended producer and observer | Independent judgment derivation and checker; outside emitter, same-capture trace comparer and decoder, and the observer named by the export. |
| Actual producer and observer | Row 07 paper comparison of the key and the two independent derivations under ordinary and linked-exact on the [38 fixed starts](CASES-ANALYSIS-CHOICE.md). Executable evidence remains [open](#b06-row08). |
| Case classes | Fixed paper starts: matching arm, missing alternative with else, exhaustive set of branches. An unchosen arm with a semantic effect is planned and NOT RUN. |
| First separating case | Hold the ordinal fixed and change the choice identity, or keep the subject of the same choice and remove its listed arm with else supplied. |
| Nominated evidence owner | Proposed D/B for rule and independent derivation, S/F for paper and emission, G/Q for trace comparison and decoding. |
| Positive controls | Planned: Verify the chosen environment and payload and the absence of effects from unchosen branches. |
| Negative, missing or unsuccessful controls | Planned: Reject choosing by ordinal alone or evaluating an unchosen arm. |
| Included | Structural selection and lexical binding in the proposed b4-pair trial. |
| Excluded on authority | No authority-based exclusion recorded within this edge. |
| Unresolved | Executable evidence at the fixed descriptor and observers, and general adequacy. |
| NOT RUN | Executable outside emission, same-capture trace and decoder checks, and project comparisons. [Row 08 debt](#b06-row08) |
| J · judgment | Fixed-grid paper derivations compared in Row 07. |
| E · execution | Row 08 OPEN / NOT RUN. Requires executable same-capture trace and decoder receipts. |
| X · actual-build comparison | NOT RUN; requires qualified real producers and generated comparisons at B21. |
| Sources | PLAN:L61 · BASEPLAN:L22 · DES:D1996–2012 · P6:L5–7,19–27 |

<a id="b06-foreign"></a>

### B06.foreign · Current foreign-subject result

**Draft trial rule · Row 07 paper evidence.** An obtained subject of another kind or choice yields none with no arm or else executed. [Analysis rule](ANALYSIS.md)

| P6 field | Disposition and evidence |
|---|---|
| Governing edition / descriptor | DES D2006–2014. Q-CaseNone under the current rule. |
| Prerequisites | B3/4 for execution; complete declaration/branch tables and identified subject. |
| Intended producer and observer | Independent judgment derivation and checker; outside emitter, same-capture trace comparer and decoder, and the observer named by the export. |
| Actual producer and observer | Row 07 paper comparison of the key and the two independent derivations under ordinary and linked-exact on the [38 fixed starts](CASES-ANALYSIS-CHOICE.md). Executable evidence remains [open](#b06-row08). |
| Case classes | Foreign alternative with matching ordinal; ordinary non-case; else present; same-choice omission. |
| First separating case | Keep a distinguishable else body and vary whether the obtained subject belongs to the named choice. |
| Nominated evidence owner | Proposed D/B for rule and independent derivation, S/F for paper and emission, G/Q for trace comparison and decoding. |
| Positive controls | Planned: Check bare none and no branch effects for the foreign subject. |
| Negative, missing or unsuccessful controls | Planned: Reject firing else for the foreign value under the current rule. |
| Included | Q-CaseNone for an obtained foreign subject in the fixed trial. |
| Excluded on authority | No authority-based exclusion recorded within this edge. |
| Unresolved | Executable evidence at the fixed observers. Widening else to a foreign subject remains an owner question. |
| NOT RUN | Executable outside emission, same-capture trace and decoder checks, and project comparisons. [Row 08 debt](#b06-row08) |
| J · judgment | Fixed-grid paper derivations compared in Row 07 under like domain premises. |
| E · execution | Row 08 OPEN / NOT RUN. No executable same-capture trace and decoder receipts. |
| X · actual-build comparison | NOT RUN; requires qualified real producers and generated comparisons at B21. |
| Sources | PLAN:L61 · BASEPLAN:L22 · DES:D2006–2014 · P6:L5–7,19–27 |

<a id="b06-foreign_else"></a>

### B06.foreign_else · Foreign-else extension

**Held edge · unresolved.** Consider whether else should accept a subject outside the named choice.

| P6 field | Disposition and evidence |
|---|---|
| Governing edition / descriptor | DES D2010–2014. Owner choice open before closure. |
| Prerequisites | B3/4 for execution; complete declaration/branch tables and identified subject. |
| Intended producer and observer | Independent rule/qualification derivers; future emitter and linked export observer if the held rule clears. |
| Actual producer and observer | No subject-specific derivation, trial producer or observer receipt supplied in 0617. |
| Case classes | Foreign case/non-case, same-choice omitted alternative; candidate and current results. |
| First separating case | Compare the two rules on a foreign subject and a distinguishable else. |
| Nominated evidence owner | Proposed D/B for alternatives, G for source review, Claude A for owner routing. |
| Positive controls | Planned: Retain the current Q-CaseNone derivation as the comparison control. |
| Negative, missing or unsuccessful controls | Planned: Reject reporting a candidate branch outcome as an installed rule. |
| Included | Held obligation in the B21 register. |
| Excluded on authority | No authority-based exclusion recorded within this edge. |
| Unresolved | Owner decision and checker/parser evidence on mixed inputs outstanding. |
| NOT RUN | Held-rule qualification, priced trial and generated comparisons. |
| J · judgment | Held or source-only; independent judgment receipt absent. |
| E · execution | Held; no actual capture. |
| X · actual-build comparison | NOT RUN; requires qualified real producers and generated comparisons at B21. |
| Sources | PLAN:L61 · BASEPLAN:L22 · DES:D2010–2014 · P6:L5–7,19–27 · BASEPLAN:L58 |

<a id="b06-g05-decision"></a>

### B06 · Program-only descriptor admission

**SOURCE.** Claude A chose program-only admission under the owner's delegation for G05. The B6 trial domain consists of the program's declarations and built-ins. The decision is revisable. The general domain of external descriptors stays open. If the descriptor is outside this domain, there is a pre-entry refusal. Metadata validity against that descriptor is a separate premise.

**INFERENCE.** G01 and G05 separate the two domains. They keep the program, handle, grant, display name, ordinal and payload fixed and vary the descriptor count. **PROPOSED · Rejected alternative.** Admit the external descriptor independently, validate its held cases and then dispatch by full identity if the case is obtained. [Choice rule](CHOICE.md)

<a id="b06-row08"></a>

### B06 · Executable outside evidence

**SOURCE · Row 08 OPEN / NOT RUN.** Row 07 compares the fixed source and reader selections under like premises. The selected B6 trial uses program-only admission. [Case inputs](CASES-ANALYSIS-CHOICE.md)

**PROPOSED · Closure.** Bind the executable outside producer and invocation to the exact B6 rules, installed imports, descriptor, inputs, grants, schedule, selected site and visit, and both observers. Preserve the emitted capture of each fresh run. Independently compare the bought fields and decode private evidence on that same capture. Verify reached event origins and paired phases, retained choice and branch position, payload binding, subject cut, lexical origin and unchanged propagation. Require pre-entry evidence with no fabricated priced witness and check the entered analysis separately from a completed selection. Bind any claimed physical access to its actual capture boundary.

**PROPOSED · Controls, NOT RUN.** Compare the in-domain and out-of-domain offered descriptors. Check the entered analysis with a subject cut and the selected branch whose body cuts. In a copy of a capture, remove a required analysis witness or change a payload binder's written position while preserving the bought fields. Independently reject the altered evidence. This debt has no executable receipt. General O18 adequacy, project execution, physical qualification and actual-build comparison retain their own gates.

<a id="b07-init"></a>

### B07.init · Loop initialization

**Draft trial.** Obtain the bound, then the seed, using the remainder of the first evaluation. [Loop](LOOP.md) · [Outside evidence](#b07-row08)

| P6 field | Disposition and evidence |
|---|---|
| Governing edition / descriptor | DES D1868–1874,2050–2054. The natural order is decided and the paired non-natural sequencing is proposed. |
| Prerequisites | B3; identified bound, seed, body, starting environment and observable initializer. |
| Intended producer and observer | Independent judgment derivation and checker; outside emitter, same-capture trace comparer and decoder, and the observer named by the export. |
| Actual producer and observer | Independent paper reference comparison on the fixed B7 premises. [Scope](#b07-row08) |
| Case classes | Zero/positive/non-natural bound; seed with visible event; initializer cutoff. |
| First separating case | Compare zero and non-natural bounds with the same distinguishable seed. |
| Nominated evidence owner | Proposed D/B for rule and independent derivation, S/F for paper and emission, G/Q for trace comparison and decoding. |
| Positive controls | Planned: Verify reached initializer order and paid prefix, including original seed-cut site. |
| Negative, missing or unsuccessful controls | Planned: Reject dropping/rerunning the seed or entering a body before initialization. |
| Included | Included in the fixed counted-loop trial. Obtain the bound, then the seed, using the remainder of the first evaluation. |
| Excluded on authority | No authority-based exclusion recorded within this edge. |
| Unresolved | Executable origin and first-refusal preservation are open. |
| NOT RUN | Executable outside run, loop-control implementation account, independent same-capture comparison and decoding, actual-build comparison and physical qualification. |
| J · judgment | Paper observations and private records agree on the fixed starts under Q0, WD and C1. |
| E · execution | Row 08 OPEN / NOT RUN. [Closure and controls](#b07-row08) |
| X · actual-build comparison | NOT RUN; requires qualified real producers and generated comparisons at B21. |
| Sources | PLAN:L62 · BASEPLAN:L23 · DES:D1868–1874,2050–2054 · P6:L5–7,19–27 |

<a id="b07-turn"></a>

### B07.turn · Paid loop turn

**Draft trial.** Fund the work and exact index construction before entering the body. [Turn](TURN.md) · [Outside evidence](#b07-row08)

| P6 field | Disposition and evidence |
|---|---|
| Governing edition / descriptor | DES D1868–1874,1882,1935–1939. WD sets the trial pair (1+bits(i), bits(i)). The reached control’s capped reads follow C1. |
| Prerequisites | B3; identified bound, seed, body, starting environment and observable initializer. |
| Intended producer and observer | Independent judgment derivation and checker; outside emitter, same-capture trace comparer and decoder, and the observer named by the export. |
| Actual producer and observer | Independent paper reference comparison on the fixed B7 premises. [Scope](#b07-row08) |
| Case classes | Indices 0,1,2; exact grant, W-short and C-short at width growth; body later cuts. |
| First separating case | At the 1→2 index-width change, leave one component one short for the new turn. |
| Nominated evidence owner | Proposed D/B for rule and independent derivation, S/F for paper and emission, G/Q for trace comparison and decoding. |
| Positive controls | Planned: Verify prior paid prefix, index width and body entry only after full payment. |
| Negative, missing or unsuccessful controls | Planned: Reject fixed index width, late payment or an unpaid body witness. |
| Included | Included in the fixed counted-loop trial. Fund the work and exact index construction before entering the body. |
| Excluded on authority | No authority-based exclusion recorded within this edge. |
| Unresolved | D2808’s general tariff and safe advance bound, actual header/backing and other representation costs remain open. |
| NOT RUN | Executable outside run, loop-control implementation account, independent same-capture comparison and decoding, actual-build comparison and physical qualification. |
| J · judgment | Paper observations and private records agree on the fixed starts under Q0, WD and C1. |
| E · execution | Row 08 OPEN / NOT RUN. [Closure and controls](#b07-row08) |
| X · actual-build comparison | NOT RUN; requires qualified real producers and generated comparisons at B21. |
| Sources | PLAN:L62 · BASEPLAN:L23 · DES:D1868–1874,1882,1935–1939 · P6:L5–7,19–27 |

<a id="b07-end"></a>

### B07.end · Natural loop termination

**Draft trial.** Forward the seed at zero or the last accumulator after all natural turns and their bodies return. [Loop](LOOP.md) · [Outside evidence](#b07-row08)

| P6 field | Disposition and evidence |
|---|---|
| Governing edition / descriptor | DES D1868–1874,2050. Use the decided natural-bound relation and the proposed paired instance for b7-pair. |
| Prerequisites | B3; identified bound, seed, body, starting environment and observable initializer. |
| Intended producer and observer | Independent judgment derivation and checker; outside emitter, same-capture trace comparer and decoder, and the observer named by the export. |
| Actual producer and observer | Independent paper reference comparison on the fixed B7 premises. [Scope](#b07-row08) |
| Case classes | n=0 versus n=1; two turns with ordered counters 0 and 1. |
| First separating case | Compare zero bound and one turn with an observable accumulator change. |
| Nominated evidence owner | Proposed D/B for rule and independent derivation, S/F for paper and emission, G/Q for trace comparison and decoding. |
| Positive controls | Planned: Check seed identity when n=0 and final accumulator for completed positive n. |
| Negative, missing or unsuccessful controls | Planned: Reject an index/body at n or an invented index construction with no turns. |
| Included | Included in the fixed counted-loop trial. Forward the seed at zero or the last accumulator after all natural turns and their bodies return. |
| Excluded on authority | No authority-based exclusion recorded within this edge. |
| Unresolved | An admitted return with an unreached selection has no fixed linked-exact sampling instant. |
| NOT RUN | Executable outside run, loop-control implementation account, independent same-capture comparison and decoding, actual-build comparison and physical qualification. |
| J · judgment | Paper observations and private records agree on the fixed starts under Q0, WD and C1. |
| E · execution | Row 08 OPEN / NOT RUN. [Closure and controls](#b07-row08) |
| X · actual-build comparison | NOT RUN; requires qualified real producers and generated comparisons at B21. |
| Sources | PLAN:L62 · BASEPLAN:L23 · DES:D1868–1874,2050 · P6:L5–7,19–27 |

<a id="b07-non_natural"></a>

### B07.non_natural · Non-natural loop bound

**Draft trial.** Forward admitted none after the completed bound and seed under the Q0 trial. [Loop](LOOP.md) · [Outside evidence](#b07-row08)

| P6 field | Disposition and evidence |
|---|---|
| Governing edition / descriptor | DES D1868–1874,2051–2054. The non-natural result is decided. Proposed Q-ForNone sequencing and the delegated Q0 record apply at trial scope. |
| Prerequisites | B3; identified bound, seed, body, starting environment and observable initializer. |
| Intended producer and observer | Independent judgment derivation and checker; outside emitter, same-capture trace comparer and decoder, and the observer named by the export. |
| Actual producer and observer | Independent paper reference comparison on the fixed B7 premises. [Scope](#b07-row08) |
| Case classes | Non-natural/zero bound; successful seed or cutoff during seed. |
| First separating case | Keep the seed fixed while changing zero to a non-natural value; compare value and paid initializer prefix. |
| Nominated evidence owner | Proposed D/B for rule and independent derivation, S/F for paper and emission, G/Q for trace comparison and decoding. |
| Positive controls | Planned: Verify no turns and the completed wrong-bound result under the stated premises. |
| Negative, missing or unsuccessful controls | Planned: Reject a counter event, or reporting none when the seed itself cut. |
| Included | Included in the fixed counted-loop trial. Forward admitted none after the completed bound and seed under the Q0 trial. |
| Excluded on authority | No authority-based exclusion recorded within this edge. |
| Unresolved | The general edge tariff or refusal conditions remain open. Q1–Q4 were rejected within the trial. |
| NOT RUN | Executable outside run, loop-control implementation account, independent same-capture comparison and decoding, actual-build comparison and physical qualification. |
| J · judgment | Paper observations and private records agree on the fixed starts under Q0, WD and C1. |
| E · execution | Row 08 OPEN / NOT RUN. [Closure and controls](#b07-row08) |
| X · actual-build comparison | NOT RUN; requires qualified real producers and generated comparisons at B21. |
| Sources | PLAN:L62 · BASEPLAN:L23 · DES:D1868–1874,2051–2054 · P6:L5–7,19–27 |

<a id="b07-row08"></a>

### B07 · executable outside evidence

**SOURCE · Row 08 OPEN / NOT RUN.** The paper comparison covers 33 fixed starts and 66 observer offers. Each observer’s reference trace contains 229 event attempts, including 56 reached turns. The comparison carries the recorded private phase and origin qualifications and Q’s historical sample alternatives. Under the owner’s delegation Claude A chose Q0 and WD at `2026-11-28T13:15:04-06:00` and C1 at `2026-11-28T13:51:22-06:00`. These are revisable trial choices. [Cases](CASES-LOOP.md)

**SOURCE / INFERENCE · F6.** The definition list for `P08` keeps its entry `d0` before its callee `d1`. The call fails the earlier-callee condition, so the proposed B13 certificate judges the entry non-total. The run uses no certificate premise. Preserve definition identities and their order in any future certificate comparison or replay.

**PROPOSED · Closure.** Bind the exact outside producer, build and invocation to the installed rule editions and `b7-pair` descriptor, admitted inputs and headers, grants, root, schedule, selected site and visit and both observers. Preserve the actual capture. Independently compare bought output or stop, selected debit and sampled pair under the same indices. Independently decode the same capture for bound and seed order and origin, distinct nested activations, turn indices and widths, resolved counter and accumulator bindings, paid argument witnesses, both deficits, publication and terminal phases. Verify earlier Commit preservation, release after a funded Add sizing refusal, and the distinction between a turn’s after-hold and after-Commit stop. Check actual witness presence separately from projected-record inclusion.

**PROPOSED · Control resources.** Bind the normalized binary width header, sequential access with a bounded end indicator, actual cursor and frame representation and logical cost of their accesses. For each natural loop execution record the work Wₛ at its first decision, the capped count-header reads, attempted and committed turns, returned bodies, bound digit positions read, counter digit flips and activation. Check the repaired account’s Theorem 2 against the actual trace. With b=bits(Wₛ), u=bits(n) and t committed turns, the header cap is bits(b) count digits and an end indicator. The wide branch u>b reads no bound payload. In the exact branch each bound digit is inspected at most once. For u≥2 lower-digit reads follow at least 2^(u−1) committed turns. Check at most min(b,1+t) bound-digit reads and 2t flips per loop execution. Across the run compare total reads to W₀ and total flips to 2W₀, with W₀ the initial work grant and the disjoint first paid seed-event premise of the account. Include controls for zero work and same-width bounds, oversized width, normalized header access, nested loop state and a stop before an increment. Physical backing, representation overhead and interrupted-control treatment require their own evidence.

**PROPOSED / NOT RUN · Other controls.** Reject an early kind test that skips the seed, an added Q0 edge debit, swapped counter and accumulator, a repeated or unrelated argument witness, and a debit or stage fabricated on PairCheck refusal. Distinguish two-axis shortage and the two scheduled host-stop orders. Keep the failed-price record separate from an earlier selected Commit sample. Q1, Q2, Q3 price the edge under rejected alternatives and Q4 refuses it before entry. N1 through N6 stay proposed outside-grid price controls. The sample on a return with an unreached selection, simultaneous pre-entry fault order, broader physical qualification and D2808 remain open.

<a id="b08-divmod"></a>

### B08.divmod · Ordinary divmod

**Open.** For positive divisor, compute quotient and remainder and form their tuple.

| P6 field | Disposition and evidence |
|---|---|
| Governing edition / descriptor | DES D1837–1844,1890–1896,1939–1946,2035–2040. Governing relation; no reviewed per-edge paired work descriptor in evidence. |
| Prerequisites | B1/4/6 for composition; obtained ordered natural operands and admitted result constructors. |
| Intended producer and observer | Independent judgment derivation and checker; outside emitter, same-capture trace comparer and decoder, and the observer named by the export. |
| Actual producer and observer | No subject-specific derivation, trial producer or observer receipt supplied in 0617. |
| Case classes | Zero/nonzero remainder; computed zero already interned; compare equal-content zero-divisor result. |
| First separating case | divmod(1,2) and divmod(1,0) have the same tuple contents but different construction histories. |
| Nominated evidence owner | Proposed D/B for rule and independent derivation, S/F for paper and emission, G/Q for trace comparison and decoding. |
| Positive controls | Planned: Verify a=bq+r, 0≤r<b and construction of both naturals and their tuple. |
| Negative, missing or unsuccessful controls | Planned: Reject charging only the tuple on ordinary division or ignoring an interned result digit. |
| Included | Included as an open subject or event edge. |
| Excluded on authority | No authority-based exclusion recorded within this edge. |
| Unresolved | Derive edge W, result/scratch bounds, funded size pass and C before priced E. |
| NOT RUN | Subject starts and controls, same-capture trace and decoder review, project comparisons. |
| J · judgment | Open; valid derivation and changed-premise/conclusion control outstanding. |
| E · execution | Open; no matched trace and decoder receipts on a subject capture. |
| X · actual-build comparison | NOT RUN; requires qualified real producers and generated comparisons at B21. |
| Sources | PLAN:L63 · BASEPLAN:L24 · DES:D1837–1844,1890–1896,1939–1946,2035–2040 · P6:L5–7,19–27 |

<a id="b08-zero_select"></a>

### B08.zero_select · Divmod by zero: selected values

**Open.** The zero-divisor branch selects the admitted zero and the obtained dividend.

| P6 field | Disposition and evidence |
|---|---|
| Governing edition / descriptor | DES D1946,2035–2040,2056. Decided result; proposed granular construction account. |
| Prerequisites | B1/4/6 for composition; obtained ordered natural operands and admitted result constructors. |
| Intended producer and observer | Independent judgment derivation and checker; outside emitter, same-capture trace comparer and decoder, and the observer named by the export. |
| Actual producer and observer | No subject-specific derivation, trial producer or observer receipt supplied in 0617. |
| Case classes | Zero/nonzero dividend, alias at dividend zero, ordered constituents. |
| First separating case | Use divmod(7,0): identify the first component as admitted zero, the second as the original argument. |
| Nominated evidence owner | Proposed D/B for rule and independent derivation, S/F for paper and emission, G/Q for trace comparison and decoding. |
| Positive controls | Planned: Verify both origins/positions and compare the equal-content ordinary branch. |
| Negative, missing or unsuccessful controls | Planned: Reject constructing two result naturals or reversing the components. |
| Included | Included as an open subject or event edge. |
| Excluded on authority | No authority-based exclusion recorded within this edge. |
| Unresolved | This and the pair-construction row describe one event. Bind edge pricing and identity evidence. |
| NOT RUN | Subject starts and controls, same-capture trace and decoder review, project comparisons. |
| J · judgment | Open; valid derivation and changed-premise/conclusion control outstanding. |
| E · execution | Open; no matched trace and decoder receipts on a subject capture. |
| X · actual-build comparison | NOT RUN; requires qualified real producers and generated comparisons at B21. |
| Sources | PLAN:L63 · BASEPLAN:L24 · DES:D1946,2035–2040,2056 · P6:L5–7,19–27 |

<a id="b08-zero_tuple"></a>

### B08.zero_tuple · Divmod by zero: constructed pair

**Open.** The same event forms a tuple containing the two selected values.

| P6 field | Disposition and evidence |
|---|---|
| Governing edition / descriptor | DES D1939–1946,2035–2040,2056. Proposed construction comprises one header and both slots. |
| Prerequisites | B1/4/6 for composition; obtained ordered natural operands and admitted result constructors. |
| Intended producer and observer | Independent judgment derivation and checker; outside emitter, same-capture trace comparer and decoder, and the observer named by the export. |
| Actual producer and observer | No subject-specific derivation, trial producer or observer receipt supplied in 0617. |
| Case classes | Exact C=3 vs C=2, conditional on funded work; fresh and already interned tuple. |
| First separating case | Once work is priced, compare three cells against one short while holding the chosen values fixed. |
| Nominated evidence owner | Proposed D/B for rule and independent derivation, S/F for paper and emission, G/Q for trace comparison and decoding. |
| Positive controls | Planned: Check only the tuple is new and its full logical shallow size is paid. |
| Negative, missing or unsuccessful controls | Planned: Reject a free pair because both children are obtained, a duplicate primitive event or a partial debit. |
| Included | Included as an open subject or event edge. |
| Excluded on authority | No authority-based exclusion recorded within this edge. |
| Unresolved | Work allowance, quote/refusal phases and temporary bound require a descriptor. |
| NOT RUN | Subject starts and controls, same-capture trace and decoder review, project comparisons. |
| J · judgment | Open; valid derivation and changed-premise/conclusion control outstanding. |
| E · execution | Open; no matched trace and decoder receipts on a subject capture. |
| X · actual-build comparison | NOT RUN; requires qualified real producers and generated comparisons at B21. |
| Sources | PLAN:L63 · BASEPLAN:L24 · DES:D1939–1946,2035–2040,2056 · P6:L5–7,19–27 |

<a id="b08-compare"></a>

### B08.compare · Natural comparison

**Open.** Compare two ordered natural operands into a proposed case of order.

| P6 field | Disposition and evidence |
|---|---|
| Governing edition / descriptor | DES D1844,1996–2004,2012,2027. Proposed order.less/equal/greater result; operation takes naturals only. |
| Prerequisites | B1/4/6 for composition; obtained ordered natural operands and admitted result constructors. |
| Intended producer and observer | Independent judgment derivation and checker; outside emitter, same-capture trace comparer and decoder, and the observer named by the export. |
| Actual producer and observer | No subject-specific derivation, trial producer or observer receipt supplied in 0617. |
| Case classes | Less/equal/greater; ordered positions with equal operands; wrong kind distinguished. |
| First separating case | Compare equal naturals at two named positions, then reverse an unequal pair. |
| Nominated evidence owner | Proposed D/B for rule and independent derivation, S/F for paper and emission, G/Q for trace comparison and decoding. |
| Positive controls | Planned: Check exact order alternative and preservation of both operand references. |
| Negative, missing or unsuccessful controls | Planned: Reject arbitrary cross-kind ordering through compare, or losing a position when values agree. |
| Included | Included as an open subject or event edge. |
| Excluded on authority | D2027 restricts this primitive to naturals; internal ordering of other values is a different subject. |
| Unresolved | Derive applicable W, result handling and temporary bounds before priced capture. |
| NOT RUN | Subject starts and controls, same-capture trace and decoder review, project comparisons. |
| J · judgment | Open; valid derivation and changed-premise/conclusion control outstanding. |
| E · execution | Open; no matched trace and decoder receipts on a subject capture. |
| X · actual-build comparison | NOT RUN; requires qualified real producers and generated comparisons at B21. |
| Sources | PLAN:L63 · BASEPLAN:L24 · DES:D1844,1996–2004,2012,2027 · P6:L5–7,19–27 |

<a id="b09-shl"></a>

### B09.shl · Left shift

**Installed · finite trial.** Exact or certified work quote; zero and one share a width header but differ when sized.

| P6 field | Disposition and evidence |
|---|---|
| Governing edition / descriptor | b9-pair / S-1, K-1, SH; DES/FORM. Execution consumes R7, installation is its reviewed edition. |
| Prerequisites | Fix DES, FORM R7.1, the named descriptor, offered input bindings and limits (including any absence), scope, schedule and observer. A reached event requires successful admission and configuration. Record a pre-entry report separately whenever the trial includes such an offer. |
| Intended producer and observer | Outside producer, separately under ordinary and linked trial-exact at b. |
| Actual producer and observer | S paper vectors; F R1 outside producer on the exact R7 pages. G7 and Q8 cleared that capture on both observers. |
| Case classes | Funded zero, measured construction shortfall, gap in the possible width set, work refusal. |
| First separating case | B9-01 then B9-02: same huge amount and grant. B9-03/04 instead force a work certificate. |
| Nominated evidence owner | Proposed: D maintains the rule; separate G trace and Q witness reviewers check the emitter. |
| Positive controls | The compared emitted frames preserve exact large work/width and private read binding. |
| Negative, missing or unsuccessful controls | Q8-CHECKS L42–46, L57 rejected a rounded work invoice on B9-01, rounded construction width on B9-02, the wrong certificate row on B9-03 and the wrong amount-slot reference on B9-01. The R6 public-axis disagreement remains in the history. |
| Included | Installed at 29b352c; numerical rows keep proposed trial standing. |
| Excluded on authority | No separate authority exclusion for this row. |
| Unresolved | Amount visit order open; no test of distinct prefixes under interruption. |
| NOT RUN | Actual evaluator and decoder, controlled host interruption and physical qualification. |
| J · judgment | Source or paper support as cited; no separate whole-slice J clearance. |
| E · execution | Finite R7/R1 outside E for SHL; counts in LEDGER. |
| X · actual-build comparison | NOT RUN. |
| Sources | B910-CASES · named cases and finite scope · LEDGER · summary/first_scheduled_offers/trial_exact_examples · IMPORTS · B9 and B10 · GAPS · Shift and Bitwise · RULING · items 1–3 · G7 · Q8 |

<a id="b09-shr"></a>

### B09.shr · Right shift

**Installed · finite trial.** Holds work, sizes from funded amount or proves overshift from headers; wrong-kind selection has its own path.

| P6 field | Disposition and evidence |
|---|---|
| Governing edition / descriptor | b9-pair / S-1, K-1, SH; DES/FORM and R7 capture. |
| Prerequisites | Fix DES, FORM R7.1, the named descriptor, offered input bindings and limits (including any absence), scope, schedule and observer. A reached event requires successful admission and configuration. Record a pre-entry report separately whenever the trial includes such an offer. |
| Intended producer and observer | Outside producer, separately under ordinary and linked trial-exact at b. |
| Actual producer and observer | S paper vectors; F R1 outside producer on the exact R7 pages. G7 and Q8 cleared that capture on both observers. |
| Case classes | Shift to zero vs copied nonzero; work/ construction cuts; wrong-kind work threshold. |
| First separating case | B9-19/20 separate a funded amount pass from header bypass while both return zero. |
| Nominated evidence owner | Proposed: D maintains the rule; separate G trace and Q witness reviewers check the emitter. |
| Positive controls | Q8 distinguished bypass from paid amount reads, with B9-23 as a funded copy control. |
| Negative, missing or unsuccessful controls | Q8-CHECKS L54, L83 rejected an invented amount on the B9-17 header bypass and an added release on the unpaid B9-27 SHR K-1 branch. |
| Included | Installed at 29b352c; numerical rows keep proposed trial standing. |
| Excluded on authority | No separate authority exclusion for this row. |
| Unresolved | The digit visit order on a funded SHR amount pass remains open. A controlled interruption that could distinguish its private prefixes and execution on a project evaluator are NOT RUN (SH L61 and GAPS). |
| NOT RUN | Actual evaluator and decoder, controlled host interruption and physical qualification. |
| J · judgment | Source or paper support as cited; no separate whole-slice J clearance. |
| E · execution | Finite R7/R1 outside E for SHR. |
| X · actual-build comparison | NOT RUN. |
| Sources | B910-CASES · named cases and finite scope · LEDGER · summary/first_scheduled_offers/trial_exact_examples · IMPORTS · B9 and B10 · GAPS · Shift and Bitwise · RULING · items 1–3 · G7 · Q8 |

<a id="b09-kind-admission"></a>

### B09.kind-admission · K-1 selection and pre-entry refusal

**Installed · finite trial.** An admitted value of another kind can reach a paid/short K-1 row. An unresolved handle has no reached primitive.

| P6 field | Disposition and evidence |
|---|---|
| Governing edition / descriptor | b9-pair / S-1, K-1, SH; DES/FORM. Execution consumes R7, installation is its reviewed edition. |
| Prerequisites | Fix DES, FORM R7.1, the named descriptor, offered input bindings and limits (including any absence), scope, schedule and observer. A reached event requires successful admission and configuration. Record a pre-entry report separately whenever the trial includes such an offer. |
| Intended producer and observer | Outside producer, separately under ordinary and linked trial-exact at b. |
| Actual producer and observer | S paper vectors; F R1 outside producer on the exact R7 pages. G7 and Q8 cleared that capture on both observers. |
| Case classes | Paid kind selection, one-short work cut, and a separate incomplete handle map on the offered operation. |
| First separating case | B9-26 versus B9-27 at W=5/4; B9-28 offers one unbound handle. |
| Nominated evidence owner | Proposed: D maintains the rule; separate G trace and Q witness reviewers check the emitter. |
| Positive controls | Paid K-1 publishes none at commit, settles the account, then releases quote fields. At pre-entry only the admission report survives. |
| Negative, missing or unsuccessful controls | Q8-CHECKS L63, L81, L83 rejected an admission report presented as an event on B9-28, a false quote-release flag on paid B9-26 and an added release on unpaid B9-27. |
| Included | Installed at 29b352c; numerical rows keep proposed trial standing. |
| Excluded on authority | No separate authority exclusion for this row. |
| Unresolved | Public presentation of admission refusal, actual evaluator cleanup/access and encoding. |
| NOT RUN | Actual evaluator and decoder, controlled host interruption and physical qualification. |
| J · judgment | Source or paper support as cited; no separate whole-slice J clearance. |
| E · execution | The R7/R1 outside-model disposition covers these named edges only. |
| X · actual-build comparison | NOT RUN. |
| Sources | B910-CASES · named cases and finite scope · LEDGER · summary/first_scheduled_offers/trial_exact_examples · IMPORTS · B9 and B10 · GAPS · Shift and Bitwise · RULING · items 1–3 · G7 · Q8 |

<a id="b10-and"></a>

### B10.and · AND

**Installed · finite trial.** Reservation tracks shorter width; even zero has a construction charge.

| P6 field | Disposition and evidence |
|---|---|
| Governing edition / descriptor | b10-pair / B-1 and K-1, BIT; DES/FORM and R7 capture. |
| Prerequisites | Fix DES, FORM R7.1, the named descriptor, offered input bindings and limits (including any absence), scope, schedule and observer. A reached event requires successful admission and configuration. Record a pre-entry report separately whenever the trial includes such an offer. |
| Intended producer and observer | Outside producer, separately under ordinary and linked trial-exact at b. |
| Actual producer and observer | S paper vectors; F R1 outside producer on the exact R7 pages. G7 and Q8 cleared that capture on both observers. |
| Case classes | B10-01/04, B10-10/11 and K-1 case B10-21. |
| First separating case | B10-01 in the initial trio: AND(6,3), W=1000000, C=2. |
| Nominated evidence owner | Proposed: D maintains the rule; separate G trace and Q witness reviewers check the emitter. |
| Positive controls | Funded sizing and debit checked across both observers. |
| Negative, missing or unsuccessful controls | Changed arithmetic return and spurious debit on refusal rejected. |
| Included | Installed at 29b352c; numerical rows keep proposed trial standing. |
| Excluded on authority | No separate authority exclusion for this row. |
| Unresolved | Wider domain and production evidence. |
| NOT RUN | Actual evaluator and decoder, controlled host interruption and physical qualification. |
| J · judgment | Source or paper support as cited; no separate whole-slice J clearance. |
| E · execution | Finite R7/R1 outside E for AND; see row-specific ledger counts. |
| X · actual-build comparison | NOT RUN. |
| Sources | B910-CASES · named cases and finite scope · LEDGER · summary/first_scheduled_offers/trial_exact_examples · IMPORTS · B9 and B10 · GAPS · Shift and Bitwise · RULING · items 1–3 · G7 · Q8 |

<a id="b10-or"></a>

### B10.or · OR

**Installed · finite trial.** Width determined by headers; funded size pass still required.

| P6 field | Disposition and evidence |
|---|---|
| Governing edition / descriptor | b10-pair / B-1 and K-1, BIT; DES/FORM and R7 capture. |
| Prerequisites | Fix DES, FORM R7.1, the named descriptor, offered input bindings and limits (including any absence), scope, schedule and observer. A reached event requires successful admission and configuration. Record a pre-entry report separately whenever the trial includes such an offer. |
| Intended producer and observer | Outside producer, separately under ordinary and linked trial-exact at b. |
| Actual producer and observer | S paper vectors; F R1 outside producer on the exact R7 pages. G7 and Q8 cleared that capture on both observers. |
| Case classes | B10-02/05/16 and pre-entry B10-23. |
| First separating case | B10-02 in the initial trio: OR(6,3), W=1000000, C=2. |
| Nominated evidence owner | Proposed: D maintains the rule; separate G trace and Q witness reviewers check the emitter. |
| Positive controls | Same operands at different grants give construction versus work stop; public axis checked. |
| Negative, missing or unsuccessful controls | Q8-CHECKS L76 rejected a swapped public construction-cut axis on B10-02. With the B10-23 pre-entry report withheld, L72 recorded one missing report. |
| Included | Installed at 29b352c; numerical rows keep proposed trial standing. |
| Excluded on authority | No separate authority exclusion for this row. |
| Unresolved | Wider domain and production evidence. |
| NOT RUN | Actual evaluator and decoder, controlled host interruption and physical qualification. |
| J · judgment | Source or paper support as cited; no separate whole-slice J clearance. |
| E · execution | Finite R7/R1 outside E for OR; see row-specific ledger counts. |
| X · actual-build comparison | NOT RUN. |
| Sources | B910-CASES · named cases and finite scope · LEDGER · summary/first_scheduled_offers/trial_exact_examples · IMPORTS · B9 and B10 · GAPS · Shift and Bitwise · RULING · items 1–3 · G7 · Q8 |

<a id="b10-xor"></a>

### B10.xor · XOR

**Installed · finite trial.** Equal top digits cancel; aliased slots retain identity and multiplicity.

| P6 field | Disposition and evidence |
|---|---|
| Governing edition / descriptor | b10-pair / B-1 and K-1, BIT; DES/FORM and R7 capture. |
| Prerequisites | Fix DES, FORM R7.1, the named descriptor, offered input bindings and limits (including any absence), scope, schedule and observer. A reached event requires successful admission and configuration. Record a pre-entry report separately whenever the trial includes such an offer. |
| Intended producer and observer | Outside producer, separately under ordinary and linked trial-exact at b. |
| Actual producer and observer | S paper vectors; F R1 outside producer on the exact R7 pages. G7 and Q8 cleared that capture on both observers. |
| Case classes | B10-03/06/09/12/13 and rejected K-1 at B10-22. |
| First separating case | B10-03 in the initial trio: XOR(6,3), W=1000000, C=2. |
| Nominated evidence owner | Proposed: D maintains the rule; separate G trace and Q witness reviewers check the emitter. |
| Positive controls | Same result zero for equal contents, with distinct private handle bindings. |
| Negative, missing or unsuccessful controls | On B10-13, Q8-CHECKS L58–59 rejected collapsed ordered slots and an altered digest for the digit reads. |
| Included | Installed at 29b352c; numerical rows keep proposed trial standing. |
| Excluded on authority | No separate authority exclusion for this row. |
| Unresolved | Wider domain and production evidence. |
| NOT RUN | Actual evaluator and decoder, controlled host interruption and physical qualification. |
| J · judgment | Source or paper support as cited; no separate whole-slice J clearance. |
| E · execution | Finite R7/R1 outside E for XOR; see row-specific ledger counts. |
| X · actual-build comparison | NOT RUN. |
| Sources | B910-CASES · named cases and finite scope · LEDGER · summary/first_scheduled_offers/trial_exact_examples · IMPORTS · B9 and B10 · GAPS · Shift and Bitwise · RULING · items 1–3 · G7 · Q8 |

<a id="b10-kind-admission"></a>

### B10.kind-admission · K-1 selection and pre-entry refusal

**Installed · finite trial.** An admitted value of another kind can reach a paid/short K-1 row. An unresolved handle has no reached primitive.

| P6 field | Disposition and evidence |
|---|---|
| Governing edition / descriptor | b10-pair / B-1 and K-1, BIT; DES/FORM and R7 capture. |
| Prerequisites | Fix DES, FORM R7.1, the named descriptor, offered input bindings and limits (including any absence), scope, schedule and observer. A reached event requires successful admission and configuration. Record a pre-entry report separately whenever the trial includes such an offer. |
| Intended producer and observer | Outside producer, separately under ordinary and linked trial-exact at b. |
| Actual producer and observer | S paper vectors; F R1 outside producer on the exact R7 pages. G7 and Q8 cleared that capture on both observers. |
| Case classes | Paid kind selection, one-short work cut, and a separate incomplete handle map on the offered operation. |
| First separating case | B10-21 versus B10-22 at W=5/4; B10-23 offers one unbound handle. |
| Nominated evidence owner | Proposed: D maintains the rule; separate G trace and Q witness reviewers check the emitter. |
| Positive controls | Paid K-1 publishes none at commit, settles the account, then releases quote fields. At pre-entry only the admission report survives. |
| Negative, missing or unsuccessful controls | On paid B10-21, Q8-CHECKS L80 and L82 rejected a release moved before commit and a claim that staging was released. With the B10-23 admission report withheld, L72 recorded one missing report. |
| Included | Installed at 29b352c; numerical rows keep proposed trial standing. |
| Excluded on authority | No separate authority exclusion for this row. |
| Unresolved | Public presentation of admission refusal, actual evaluator cleanup/access and encoding. |
| NOT RUN | Actual evaluator and decoder, controlled host interruption and physical qualification. |
| J · judgment | Source or paper support as cited; no separate whole-slice J clearance. |
| E · execution | The R7/R1 outside-model disposition covers these named edges only. |
| X · actual-build comparison | NOT RUN. |
| Sources | B910-CASES · named cases and finite scope · LEDGER · summary/first_scheduled_offers/trial_exact_examples · IMPORTS · B9 and B10 · GAPS · Shift and Bitwise · RULING · items 1–3 · G7 · Q8 |

<a id="b11-get"></a>

### B11.get · Tuple get in range

**Draft trial.** Select the field reference after a funded zero-origin position check. [Get](GET.md) · [Outside evidence](#b11-row08)

| P6 field | Disposition and evidence |
|---|---|
| Governing edition / descriptor | DES D1839,1941–1946,2041,2054–2056. G1 gives (2+bits(i), 0) in the revisable b11-pair trial. |
| Prerequisites | B2/4; obtained tuple and validated position or tuple arity. |
| Intended producer and observer | Independent judgment derivation and checker; outside emitter, same-capture trace comparer and decoder, and the observer named by the export. |
| Actual producer and observer | Paper derivation and comparison for the fixed B11 trial. [Scope](#b11-row08) |
| Case classes | Stored none, stored natural, repeated field, present versus absent position. |
| First separating case | Read zero in a singleton holding none and at the same index in the empty tuple. |
| Nominated evidence owner | Proposed D/B for rule and independent derivation, S/F for paper and emission, G/Q for trace comparison and decoding. |
| Positive controls | Planned: Check stored field identity and a reached in-range decision in the first case. |
| Negative, missing or unsuccessful controls | Planned: Reject rebuilding the field or inferring absence from a returned none. |
| Included | Included for the fixed B11 paper selection. Select the field reference after a funded zero-origin position check. |
| Excluded on authority | No authority-based exclusion recorded within this edge. |
| Unresolved | General tariff and a justified route-dependent preflight remain open. |
| NOT RUN | Outside emitter, same-capture independent comparison and decoding, and actual-build evidence. |
| J · judgment | Ordinary and linked-exact paper projections on the fixed starts. The comparison checks the two authorized access histories where the funded index read is optional. [Scope](#b11-row08) |
| E · execution | Row 08 OPEN / NOT RUN. [Closure and controls](#b11-row08) |
| X · actual-build comparison | NOT RUN; requires qualified real producers and generated comparisons at B21. |
| Sources | PLAN:L66 · BASEPLAN:L27 · DES:D1839,1941–1946,2041,2054–2056 · P6:L5–7,19–27 |

<a id="b11-get_outside"></a>

### B11.get_outside · Tuple get outside range

**Draft trial.** Select the admitted bare none after the funded position check. [Get](GET.md) · [Outside evidence](#b11-row08)

| P6 field | Disposition and evidence |
|---|---|
| Governing edition / descriptor | DES D1839,1946,2041,2054–2056. Outside-range result decided; paired none selects at C=0. The proposed common get quote applies in b11-pair. |
| Prerequisites | B2/4; obtained tuple and validated position or tuple arity. |
| Intended producer and observer | Independent judgment derivation and checker; outside emitter, same-capture trace comparer and decoder, and the observer named by the export. |
| Actual producer and observer | Paper derivation and comparison for the fixed B11 trial. [Scope](#b11-row08) |
| Case classes | Empty tuple; first absent position; compare same returned none from valid field. |
| First separating case | Change only tuple length so position zero changes from valid stored none to outside. |
| Nominated evidence owner | Proposed D/B for rule and independent derivation, S/F for paper and emission, G/Q for trace comparison and decoding. |
| Positive controls | Planned: Check range test, index/arity and returned bare none. |
| Negative, missing or unsuccessful controls | Planned: Reject a fabricated field origin or claiming that a result-only observer distinguishes both paths. |
| Included | Included for the fixed B11 paper selection. Select the admitted bare none after the funded position check. |
| Excluded on authority | No authority-based exclusion recorded within this edge. |
| Unresolved | Other descriptor tariffs and actual phase-specific access remain open. |
| NOT RUN | Outside emitter, same-capture independent comparison and decoding, and actual-build evidence. |
| J · judgment | Ordinary and linked-exact paper projections on the fixed starts. The comparison checks the two authorized access histories where the funded index read is optional. [Scope](#b11-row08) |
| E · execution | Row 08 OPEN / NOT RUN. [Closure and controls](#b11-row08) |
| X · actual-build comparison | NOT RUN; requires qualified real producers and generated comparisons at B21. |
| Sources | PLAN:L66 · BASEPLAN:L27 · DES:D1839,1946,2041,2054–2056 · P6:L5–7,19–27 |

<a id="b11-length"></a>

### B11.length · Tuple length

**Draft trial.** Construct the natural arity from the validated header after PairCheck and hold. [Length](LENGTH.md) · [Outside evidence](#b11-row08)

| P6 field | Disposition and evidence |
|---|---|
| Governing edition / descriptor | DES D1839,1921,1939–1946,2054. L1 gives (1+bits(j), bits(j)) in the revisable b11-pair trial. |
| Prerequisites | B2/4; obtained tuple and validated position or tuple arity. |
| Intended producer and observer | Independent judgment derivation and checker; outside emitter, same-capture trace comparer and decoder, and the observer named by the export. |
| Actual producer and observer | Paper derivation and comparison for the fixed B11 trial. [Scope](#b11-row08) |
| Case classes | Empty, singleton holding none, two repeated fields, equal arity with distinct contents. |
| First separating case | Check lengths zero and one for the two tuple-get starts yielding none at position zero. |
| Nominated evidence owner | Proposed D/B for rule and independent derivation, S/F for paper and emission, G/Q for trace comparison and decoding. |
| Positive controls | Planned: Verify multiplicity and the natural length against arity. |
| Negative, missing or unsuccessful controls | Planned: Reject counting different field identities or applying an existing-field selection price to computed length. |
| Included | Included for the fixed B11 paper selection. Construct the natural arity from the validated header after PairCheck and hold. |
| Excluded on authority | No authority-based exclusion recorded within this edge. |
| Unresolved | General pricing, a separately identified arity reference and physical workspace remain open. |
| NOT RUN | Outside emitter, same-capture independent comparison and decoding, and actual-build evidence. |
| J · judgment | Ordinary and linked-exact paper projections on the fixed starts. The comparison checks the two authorized access histories where the funded index read is optional. [Scope](#b11-row08) |
| E · execution | Row 08 OPEN / NOT RUN. [Closure and controls](#b11-row08) |
| X · actual-build comparison | NOT RUN; requires qualified real producers and generated comparisons at B21. |
| Sources | PLAN:L66 · BASEPLAN:L27 · DES:D1839,1921,1939–1946,2054 · P6:L5–7,19–27 |

<a id="b11-row08"></a>

### B11 · executable outside evidence

**SOURCE · Row 08 OPEN / NOT RUN.** The row 07 paper comparison covers 46 frozen starts and 92 offers across ordinary and linked-exact. Under either observer it reconciles 285 reached event attempts. Pre-entry reports have no event projection. Claude A chose G1 and L1 under owner delegation, recorded at `2026-11-28T11:16:38-06:00`, with both choices revisable. The owner's already decided zero-origin position rule applies. [Cases](CASES-GET-LENGTH.md)

**PROPOSED · Closure.** Bind the exact executable outside producer, build, invocation and `b11-pair` rules and imports, including the admission maps, grants, schedule, selected event, visit and both observers. Preserve the emitted capture. Independently compare each actual public record against its reference at the same indices. Independently decode that same capture and establish reached-event and reference origin, validated quote metadata, work-first PairCheck, both deficits, first refusal, no hold on refusal, paid staging and settlement. For a claimed access discipline bind actual accesses to the operand, backing source and phase under the named control.

**PROPOSED / NOT RUN · Controls.** Recover the slot and its producer for a paid in-range get that returns an existing none. Reject substituting the admitted none for that slot, reading a slot on an outside result, truncating the index or reading its payload in Quote or WorkCheck. Accept either funded optional index-read history where metadata settles the result. Reject a speculative length hold at refusal, an operand-slot read during the claimed length discipline or a waived digit charge for equal content. Distinguish natural zero from a case that holds the empty tuple. Reject fabricated pre-entry events and missing or substituted witnesses. Production execution, controlled interruption and physical qualification stay open.

<a id="b12-get"></a>

### B12.get · Byte get in range

**Open.** Select input octet by zero-based position and produce its number, 0 through 255.

| P6 field | Disposition and evidence |
|---|---|
| Governing edition / descriptor | DES D1838,1921,1939–1940,2041. Byte-position convention and result decided; paired access/price row outstanding. |
| Prerequisites | B2/4 for execution; admitted byte inputs and identified operations/positions. |
| Intended producer and observer | Independent judgment derivation and checker; outside emitter, same-capture trace comparer and decoder, and the observer named by the export. |
| Actual producer and observer | No subject-specific derivation, trial producer or observer receipt supplied in 0617. |
| Case classes | 00/ff, interior and last valid index, empty at zero. |
| First separating case | One zero byte at offset zero returns natural zero; empty bytes give none. |
| Nominated evidence owner | Proposed D/B for rule and independent derivation, S/F for paper and emission, G/Q for trace comparison and decoding. |
| Positive controls | Planned: Check the interior example 61 62 63 hex at 1 gives 98 and bind its byte origin. |
| Negative, missing or unsuccessful controls | Planned: Reject a one-based access or treating zero as the absence result. |
| Included | Included as an open subject or event edge. |
| Excluded on authority | No authority-based exclusion recorded within this edge. |
| Unresolved | Bind byte access, natural production and work/space evidence for this edge. |
| NOT RUN | Subject starts and controls, same-capture trace and decoder review, project comparisons. |
| J · judgment | Open; valid derivation and changed-premise/conclusion control outstanding. |
| E · execution | Open; no matched trace and decoder receipts on a subject capture. |
| X · actual-build comparison | NOT RUN; requires qualified real producers and generated comparisons at B21. |
| Sources | PLAN:L67 · BASEPLAN:L28 · DES:D1838,1921,1939–1940,2041 · P6:L5–7,19–27 |

<a id="b12-get_outside"></a>

### B12.get_outside · Byte get outside range

**Open.** Outside the byte string, return the admitted none.

| P6 field | Disposition and evidence |
|---|---|
| Governing edition / descriptor | DES D1921,1946,2041,2054–2056. Outside-range result decided; priced refusal and access paths outstanding. |
| Prerequisites | B2/4 for execution; admitted byte inputs and identified operations/positions. |
| Intended producer and observer | Independent judgment derivation and checker; outside emitter, same-capture trace comparer and decoder, and the observer named by the export. |
| Actual producer and observer | No subject-specific derivation, trial producer or observer receipt supplied in 0617. |
| Case classes | Empty at 0 and nonempty at its length; distinct in-range zero value. |
| First separating case | Compare empty input and one zero byte at the same offset zero. |
| Nominated evidence owner | Proposed D/B for rule and independent derivation, S/F for paper and emission, G/Q for trace comparison and decoding. |
| Positive controls | Planned: Check length/position and the returned none on the outside branch. |
| Negative, missing or unsuccessful controls | Planned: Reject manufacturing a zero octet or claiming a successful payload read beyond the length. |
| Included | Included as an open subject or event edge. |
| Excluded on authority | No authority-based exclusion recorded within this edge. |
| Unresolved | Review the branch work row and bound-read/control premises. |
| NOT RUN | Subject starts and controls, same-capture trace and decoder review, project comparisons. |
| J · judgment | Open; valid derivation and changed-premise/conclusion control outstanding. |
| E · execution | Open; no matched trace and decoder receipts on a subject capture. |
| X · actual-build comparison | NOT RUN; requires qualified real producers and generated comparisons at B21. |
| Sources | PLAN:L67 · BASEPLAN:L28 · DES:D1921,1946,2041,2054–2056 · P6:L5–7,19–27 |

<a id="b12-length"></a>

### B12.length · Byte length

**Open.** Return the count of octets as a natural.

| P6 field | Disposition and evidence |
|---|---|
| Governing edition / descriptor | DES D1838,1921,1939–1940. Length extends to bytes by decision; byte-length entry and charge explicitly open. |
| Prerequisites | B2/4 for execution; admitted byte inputs and identified operations/positions. |
| Intended producer and observer | Independent judgment derivation and checker; outside emitter, same-capture trace comparer and decoder, and the observer named by the export. |
| Actual producer and observer | No subject-specific derivation, trial producer or observer receipt supplied in 0617. |
| Case classes | Empty, single zero byte, three-byte worked example, equal lengths with different contents. |
| First separating case | Hold offset zero fixed in the get examples and compare byte lengths zero and one. |
| Nominated evidence owner | Proposed D/B for rule and independent derivation, S/F for paper and emission, G/Q for trace comparison and decoding. |
| Positive controls | Planned: Check length(61 62 63 hex)=3 and count only payload octets. |
| Negative, missing or unsuccessful controls | Planned: Reject including the byte header or importing a tuple length price. |
| Included | Included as an open subject or event edge. |
| Excluded on authority | No authority-based exclusion recorded within this edge. |
| Unresolved | Derive work, temporary space and exact returned-natural accounting. |
| NOT RUN | Subject starts and controls, same-capture trace and decoder review, project comparisons. |
| J · judgment | Open; valid derivation and changed-premise/conclusion control outstanding. |
| E · execution | Open; no matched trace and decoder receipts on a subject capture. |
| X · actual-build comparison | NOT RUN; requires qualified real producers and generated comparisons at B21. |
| Sources | PLAN:L67 · BASEPLAN:L28 · DES:D1838,1921,1939–1940 · P6:L5–7,19–27 |

<a id="b12-concat"></a>

### B12.concat · Byte concatenation

**Open.** Combine ordered byte inputs under a candidate equation and scoped descriptor.

| P6 field | Disposition and evidence |
|---|---|
| Governing edition / descriptor | DES D1838–1844,1890–1896,1935–1946. Primitive menu proposed; full concat equation and work/construction proof owed. |
| Prerequisites | B2/4 for execution; admitted byte inputs and identified operations/positions. |
| Intended producer and observer | Independent judgment derivation and checker; outside emitter, same-capture trace comparer and decoder, and the observer named by the export. |
| Actual producer and observer | No subject-specific derivation, trial producer or observer receipt supplied in 0617. |
| Case classes | Empty operands on either side; distinct nonempty operands in both orders. |
| First separating case | Concatenate a nonempty byte string with empty bytes and inspect how the row accounts for equal content. |
| Nominated evidence owner | Proposed D/B for rule and independent derivation, S/F for paper and emission, G/Q for trace comparison and decoding. |
| Positive controls | Planned: Derive ordered contents and charge any construction specified by the reviewed row. |
| Negative, missing or unsuccessful controls | Planned: Reject a free operation inferred from interning, or reversing ordered inputs. |
| Included | Included as an open subject or event edge. |
| Excluded on authority | No authority-based exclusion recorded within this edge. |
| Unresolved | Derive full equations, safe time/space and exact size; an intern hit alone cannot select a cost. |
| NOT RUN | Subject starts and controls, same-capture trace and decoder review, project comparisons. |
| J · judgment | Open; valid derivation and changed-premise/conclusion control outstanding. |
| E · execution | Open; no matched trace and decoder receipts on a subject capture. |
| X · actual-build comparison | NOT RUN; requires qualified real producers and generated comparisons at B21. |
| Sources | PLAN:L67 · BASEPLAN:L28 · DES:D1838–1844,1890–1896,1935–1946 · P6:L5–7,19–27 |

<a id="b12-slice"></a>

### B12.slice · Held byte slice

**Held edge · unresolved.** Start/length worked case and outside-range none are settled; remaining range rules are held.

| P6 field | Disposition and evidence |
|---|---|
| Governing edition / descriptor | DES D1921,1946,2042. Worked case and outside edge decided; full contract/descriptor unbound. |
| Prerequisites | B2/4 for execution; admitted byte inputs and identified operations/positions. |
| Intended producer and observer | Independent rule/qualification derivers; future emitter and linked export observer if the held rule clears. |
| Actual producer and observer | No subject-specific derivation, trial producer or observer receipt supplied in 0617. |
| Case classes | 61 62 63 hex at start 1 length 2; wholly outside, partially overlapping and boundary requests. |
| First separating case | At start 1 length 2 obtain 62 63 hex; keep a partial overlap out of that decided example. |
| Nominated evidence owner | Proposed D/B for alternatives, G for source review, Claude A for owner routing. |
| Positive controls | Planned: Check the exact worked bytes and a wholly outside range yielding none. |
| Negative, missing or unsuccessful controls | Planned: Reject a rule extending either example to every partial overlap, or a cost inferred from a host view. |
| Included | Held obligation in the B21 register. |
| Excluded on authority | No authority-based exclusion recorded within this edge. |
| Unresolved | Residual-range contract, paid arguments, complete meter entry and final spelling are open. |
| NOT RUN | Held-rule qualification, priced trial and generated comparisons. |
| J · judgment | Held or source-only; independent judgment receipt absent. |
| E · execution | Held; no actual capture. |
| X · actual-build comparison | NOT RUN; requires qualified real producers and generated comparisons at B21. |
| Sources | PLAN:L67 · BASEPLAN:L28 · DES:D1921,1946,2042 · P6:L5–7,19–27 · BASEPLAN:L58 |

<a id="b12-hash"></a>

### B12.hash · Held byte hash

**Held edge · unresolved.** Candidate profile maps bytes to a 32-byte digest.

| P6 field | Disposition and evidence |
|---|---|
| Governing edition / descriptor | DES D1838,1921. sha3-256-fips202-2015-bytes-v1 proposed; adoption/qualification open. |
| Prerequisites | B2/4 for execution; admitted byte inputs and identified operations/positions. |
| Intended producer and observer | Independent rule/qualification derivers; future emitter and linked export observer if the held rule clears. |
| Actual producer and observer | No subject-specific derivation, trial producer or observer receipt supplied in 0617. |
| Case classes | Exact empty and nonempty input bytes; corrupted same-length digest; named workload and competing profiles. |
| First separating case | Keep a fixed input and digest width while changing a digest octet; width alone cannot verify the candidate. |
| Nominated evidence owner | Proposed D/B for alternatives, G for source review, Claude A for owner routing. |
| Positive controls | Planned: Compare with an independently computed candidate digest and measure the stated workload against BLAKE3 and SHA-512/256. |
| Negative, missing or unsuccessful controls | Planned: Reject a changed 32-byte answer, or a claim of speed without independent measured controls. |
| Included | Held obligation in the B21 register. |
| Excluded on authority | No authority-based exclusion recorded within this edge. |
| Unresolved | Adoption, inputs/result form and price, qualification, controls and reconsideration thresholds await resolution. |
| NOT RUN | Held-rule qualification, priced trial and generated comparisons. |
| J · judgment | Held or source-only; independent judgment receipt absent. |
| E · execution | Held; no actual capture. |
| X · actual-build comparison | NOT RUN; requires qualified real producers and generated comparisons at B21. |
| Sources | PLAN:L67 · BASEPLAN:L28 · DES:D1838,1921 · P6:L5–7,19–27 · BASEPLAN:L58 |

<a id="b13-totality"></a>

### B13.totality · Syntactic totality

**Draft trial.** Check the syntactic body judgment in resolved definition order. [Certificate](CERTIFICATE.md) · [Outside evidence](#b13-row08)

| P6 field | Disposition and evidence |
|---|---|
| Governing edition / descriptor | DES D1026–1037, D1876–1880, D1933. The untagged equation and proposed one-pass reading supply this paper judgment. |
| Prerequisites | B2 and B3 for composition; a supplied definition suffices for J. Supply counted loops, call targets and earlier certificates. |
| Intended producer and observer | Outside certificate producer; observer reads loop count and earlier callees. |
| Actual producer and observer | Independent paper derivation and comparison on the fixed B13 premises. [Scope](#b13-row08) |
| Case classes | Zero/one/two loops, earlier certified callee, self-call or later call. |
| First separating case | A self-recursive definition returns on one input yet fails the syntactic certificate. |
| Nominated evidence owner | PROPOSED: separate rule author and premise deriver; paper reader and outside producer; G for reconciliation and Q for independent checking of the same derivation/capture. |
| Positive controls | PROPOSED / NOT RUN: Certify one loop with calls only to earlier certified definitions. |
| Negative, missing or unsuccessful controls | PROPOSED / NOT RUN: Claim a certificate from the successful self-recursive run. |
| Included | Included in the fixed B13 paper selection. Check the syntactic body judgment in resolved definition order. |
| Excluded on authority | No explicit exclusion for this edge. |
| Unresolved | A different recursion criterion and the other parts of the checked action stay open. |
| NOT RUN | Executable judgment checks and production qualification. |
| J · judgment | Paper judgments fix the selected body, reached definition prefix and failed clauses. [Scope](#b13-row08) |
| E · execution | The certificate judgment has no evaluator event. Fueled run evidence stays separate. [Closure](#b13-row08) |
| X · actual-build comparison | NOT RUN; separate B21 production bindings and generated comparisons required. |
| Sources | PLAN L68 · BASEPLAN L29 · DES D1026–1037, D1876–1880, D1933 · P6 L19–27 |

<a id="b13-checker"></a>

### B13.checker · Bounded checker answer

**Draft trial.** Interpret the reached end of an admitted fueled invocation. [Fueled run](FUELED-RUN.md) · [Outside evidence](#b13-row08)

| P6 field | Disposition and evidence |
|---|---|
| Governing edition / descriptor | DES D994–1001, D1031–1037, D1876–1880. This b13-pair trial uses the fixed schedules and a separate certificate judgment. Exhaustion gives unknown. |
| Prerequisites | B2 and B3 for composition; a supplied definition suffices for J. Supply checker, scoped input, grant and account for interpreting its result. |
| Intended producer and observer | Bounded-check producer; evidence reader checks completion and cutoff. |
| Actual producer and observer | Independent paper derivation and comparison on the fixed B13 premises. [Scope](#b13-row08) |
| Case classes | Completed acceptance/rejection, exhaustion, separately bounded admission check. |
| First separating case | One allowance cuts before a judgment; another reaches the rejecting answer. |
| Nominated evidence owner | PROPOSED: separate rule author and premise deriver; paper reader and outside producer; G for reconciliation and Q for independent checking of the same derivation/capture. |
| Positive controls | PROPOSED / NOT RUN: Read the scoped completed rejection from actual checking evidence. |
| Negative, missing or unsuccessful controls | PROPOSED / NOT RUN: Read no from exhaustion instead of unknown. |
| Included | Included in the fixed B13 paper selection. Interpret the reached end of an admitted fueled invocation. |
| Excluded on authority | No explicit exclusion for this edge. |
| Unresolved | Both loop readings are conditional. Validator scope, turn completion, the candidate tariff and mechanism remain open. The literal-check amount and protocol are tracked under B16. The reached result-check outcome is tracked under B15. |
| NOT RUN | Executable outside run, same-capture comparison and decoding, unresolved loop completion and production checks. |
| J · judgment | Paper derivations compare supplied reference paths and conditional ends. The repaired key restores the private before-Quote absence. [Scope](#b13-row08) |
| E · execution | Row 08 OPEN / NOT RUN. [Closure](#b13-row08) |
| X · actual-build comparison | NOT RUN; separate B21 production bindings and generated comparisons required. |
| Sources | PLAN L68 · BASEPLAN L29 · DES D994–1001, D1031–1037, D1876–1880 · P6 L19–27 |

<a id="b13-row08"></a>

### B13 · executable outside evidence

**SOURCE · Row 08 OPEN / NOT RUN.** Row 07 compares 18 selected judgments and 22 run offers. The latter give 27 start-and-reading variants under the common and conditional premises and 54 offers across both run observers. The prior key finding at G34 concerned private attempted debit before Quote. The one-cell R3 correction restores its absence. The purchased zero selected debit and the cleanup sample stay as compared. The conditional positive turns have no executed turn fragments in `b13-pair`. Claude A's sampling choice under delegation at `2026-11-28T13:10:59-06:00` applies to this revisable trial. [Cases](CASES-CERTIFICATE-RUN.md)

**PROPOSED · Closure.** Bind the exact outside run producer, build and invocation to the run inputs, resolved program order and identities, maps, descriptor, account, schedule, selection and observer. Check the syntactic judgment and its definition-order record separately. On each executable run preserve the emitted capture. Independently compare the bought end, reason, selected debit and sampled pair and the check reader’s answer. Independently decode provenance on the same capture, including prior commits, phases, holds, release, assignment origins and the support for a returned Eval claim at this build and input. Any executable claim about a loop turn needs its exact pricing completion and validator premise. Reading B's validator scope remains open.

**PROPOSED / NOT RUN · Controls.** Reject a certificate that omits a written loop or accepts a later or uncertified callee. Reject a return claim from an exhausting check or from pre-entry refusal. Distinguish a paid selected Commit followed by a later cut from the cleanup sample for an unpaid selection. Reject an equal-reference witness from another occurrence or activation when the refused call uses its own earlier commit. Check width-only work refusal, funded exact sizing and release after ConstructionCheck. At a scheduled before-Quote stop reject a fabricated attempted debit while retaining the purchased zero selected debit. Keep scheduled physical causes separate from allowance axes. A literal-check contract, completed turn descriptor, actual build and backing claims need their own evidence.

<a id="b14-context"></a>

### B14.context · G-Ctx

**Draft trial.** Evaluate the next written argument in the serial run and preserve any terminal prefix. [Match](MATCH.md) · [Outside evidence](#b14-row08)

| P6 field | Disposition and evidence |
|---|---|
| Governing edition / descriptor | DES D1024, D1127–1139. §8.2 reference step on resolved nodes and obtained arguments. This b4-pair instance uses guard-free starts and the scoped ordinary-call rule. |
| Prerequisites | B3 and B6 for composition; supply an unguarded state or expressly discharged guard premises. General guarded transition joins B15. Name obtained prefix, active argument, pending suffix and frame. |
| Intended producer and observer | Outside reference-step producer; observer follows active occurrence and suspended context. |
| Actual producer and observer | Paper derivation and comparison for the fixed B14 trial. [Scope](#b14-row08) |
| Case classes | Active argument advances, stops or waits; a later argument remains pending. |
| First separating case | The first unfinished argument waits while a later argument could emit. |
| Nominated evidence owner | PROPOSED: separate rule author and premise deriver; paper reader and outside producer; G for reconciliation and Q for independent checking of the same derivation/capture. |
| Positive controls | PROPOSED / NOT RUN: Advance the active step while preserving the ordered frame. |
| Negative, missing or unsuccessful controls | PROPOSED / NOT RUN: Run the pending suffix or enter the body during that wait. |
| Included | Included for the fixed B14 paper selection. Evaluate the next written argument in the serial run and preserve any terminal prefix. |
| Excluded on authority | No explicit exclusion for this edge. |
| Unresolved | General guard transitions join B15; actual frame provenance awaits X. |
| NOT RUN | Outside emitter, same-capture independent comparison and decoding, waiting contexts, broader guard and ownership controls and production comparisons. |
| J · judgment | Ordinary and linked-exact paper projections and the reached private steps on the fixed unguarded starts. [Scope](#b14-row08) |
| E · execution | Row 08 OPEN / NOT RUN. [Closure and controls](#b14-row08) |
| X · actual-build comparison | NOT RUN; separate B21 production bindings and generated comparisons required. |
| Sources | PLAN L69 · BASEPLAN L30 · DES D1024, D1127–1139 · P6 L19–27 |

<a id="b14-first-match"></a>

### B14.first-match · First-match G-Rule

**Draft trial.** Choose the earliest complete head after the paid call commits. [Match](MATCH.md) · [Outside evidence](#b14-row08)

| P6 field | Disposition and evidence |
|---|---|
| Governing edition / descriptor | DES D1127–1139, D1159–1162, D1271–1283. §8.2 reference step on resolved nodes and obtained arguments. This b4-pair instance treats trying and binding as structural. |
| Prerequisites | B3 and B6 for composition; supply an unguarded state or expressly discharged guard premises. General guarded transition joins B15. Supply ordered rules, obtained values and candidate probes. |
| Intended producer and observer | Outside rule-selection producer; observer reads winning substitution, names and holdings. |
| Actual producer and observer | Paper derivation and comparison for the fixed B14 trial. [Scope](#b14-row08) |
| Case classes | Nested probe loses, later match wins, catchall, two matching candidates. |
| First separating case | A losing nested probe inspects a datum also needed by the winning rule. |
| Nominated evidence owner | PROPOSED: separate rule author and premise deriver; paper reader and outside producer; G for reconciliation and Q for independent checking of the same derivation/capture. |
| Positive controls | PROPOSED / NOT RUN: Retain names and holdings through the losing probe, commit only the winning destructuring. |
| Negative, missing or unsuccessful controls | PROPOSED / NOT RUN: Consume during failed inspection, or select a later match over an earlier one. |
| Included | Included for the fixed B14 paper selection. Choose the earliest complete head after the paid call commits. |
| Excluded on authority | No explicit exclusion for this edge. |
| Unresolved | Inspection/commit runtime interface and nested-pattern watch qualification remain open. |
| NOT RUN | Outside emitter, same-capture independent comparison and decoding, waiting contexts, broader guard and ownership controls and production comparisons. |
| J · judgment | Ordinary and linked-exact paper projections and the reached private steps on the fixed unguarded starts. [Scope](#b14-row08) |
| E · execution | Row 08 OPEN / NOT RUN. [Closure and controls](#b14-row08) |
| X · actual-build comparison | NOT RUN; separate B21 production bindings and generated comparisons required. |
| Sources | PLAN L69 · BASEPLAN L30 · DES D1127–1139, D1159–1162, D1271–1283 · P6 L19–27 |

<a id="b14-unmatched"></a>

### B14.unmatched · Unmatched-call failure

**Draft trial.** Project the nearest paid unmatched call with its ordered existing references. [Unmatched](UNMATCHED.md) · [Outside evidence](#b14-row08)

| P6 field | Disposition and evidence |
|---|---|
| Governing edition / descriptor | DES D298, D323–324, D1429–1444. §8.2 reference step on resolved nodes and obtained arguments. The owner’s U2 and free reporting decisions apply to the b4-pair trial. |
| Prerequisites | B3 and B6 for composition; supply an unguarded state or expressly discharged guard premises. General guarded transition joins B15. Supply an admitted symbol with rules, instantiated signature, call context and obtained values. |
| Intended producer and observer | Outside failure producer; host failure observer reads symbol, retained ordered arguments and held account. |
| Actual producer and observer | Paper derivation and comparison for the fixed B14 trial. [Scope](#b14-row08) |
| Case classes | Admitted partial rules miss or match; declaration without any way to run. |
| First separating case | At a miss on f(a,h,b), a and b are observed and h is use-once. |
| Nominated evidence owner | PROPOSED: separate rule author and premise deriver; paper reader and outside producer; G for reconciliation and Q for independent checking of the same derivation/capture. |
| Positive controls | PROPOSED / NOT RUN: Keep a,b in parameter order and h in holdings. |
| Negative, missing or unsuccessful controls | PROPOSED / NOT RUN: Copy h into the payload or give a ruleless symbol with no way to run an unmatched-call event. |
| Included | Included for the fixed B14 paper selection. Project the nearest paid unmatched call with its ordered existing references. |
| Excluded on authority | No explicit exclusion for this edge. |
| Unresolved | Exact encoding, retained-position decoding, a wider host ownership interface and a matching tariff remain open. |
| NOT RUN | Outside emitter, same-capture independent comparison and decoding, waiting contexts, broader guard and ownership controls and production comparisons. |
| J · judgment | Ordinary and linked-exact paper projections and the reached private steps on the fixed unguarded starts. [Scope](#b14-row08) |
| E · execution | Row 08 OPEN / NOT RUN. [Closure and controls](#b14-row08) |
| X · actual-build comparison | NOT RUN; separate B21 production bindings and generated comparisons required. |
| Sources | PLAN L69 · BASEPLAN L30 · DES D298, D323–324, D1429–1444 · P6 L19–27 |

<a id="b14-row08"></a>

### B14 · executable outside evidence

**SOURCE · Row 08 OPEN / NOT RUN.** Row 07 paper comparison covers 43 frozen starts and 86 offers across ordinary and linked-exact. Under either observer it reconciles 176 reached events, including 42 call quotes. The key's compact table omits possible-unmatched manifest evidence printed by both blind readers. That evidence belongs to admission, wherever rule coverage has yet to be established. Claude A's revisable decision at `2026-11-28T12:33:34-06:00` puts program and locus in separate pre-entry fields. Owner U2 and free reference reporting are scoped in the owner reply at transcript line 113429, `2026-11-28T16:28:33.640Z`, raw SHA-256 `9bad2d5ce21cde8687b9ec2f26c761ceb925f63639ff48a24b3e625da3dcf09a`. [Cases](CASES-MATCH.md)

**PROPOSED · Closure.** Bind the exact executable outside producer, build, invocation, `b4-pair` setting, imports, programs, pool and map, grants, fixed run order and two observers to the emitted capture. Independently compare the bought outcome, ordered payload, holdings and paired fields. Independently decode private evidence on the same capture. Check earlier paid argument assignments at each reached quote, including refusal, ordered full-head probing and discarded tentative bindings, the callee and selected substitution after Commit, and preservation of the originating failure or cut with the paid prefix. Check possible unmatched effects in admission separately from the realized outcome. Pre-entry records retain subject, locus, cause and phase.

**PROPOSED / NOT RUN · Controls.** Compare a paid nearest unmatched call with an identical ready call short of work. Reject match before payment, a missing or reused argument witness, a selected first partial head, or a lost earlier commit. Keep an argument fault and a selected-body fault distinct, including whether the outer quote was reached. Reject reordering the failure payload, adding a construction debit for the reference report, overwriting an earlier matched call's private record, or inventing a priced witness before entry. Fault priority for simultaneous grounds, general guards, use-once values, physical backing and wire layout remain open.

<a id="b15-membership"></a>

### B15.membership · Ordered membership guards

**Draft trial.** Run supplied membership guards after the complete argument vector in parameter order. [Membership](MEMBERSHIP.md) · [Outside evidence](#b15-row08)

| P6 field | Disposition and evidence |
|---|---|
| Governing edition / descriptor | DES D1009–1024, D1087–1094, D1135–1139, D1446–1452, D2203. Owner D324 permits build-inserted guard failure. The paper grid takes its membership settlements and tests as premises. |
| Prerequisites | B13 and B14 for composition; supply admitted checked-action premises. Join a B14 rule or B19 request only within the fixed bound. Supply applicable specified tests, values, instantiated parameters and run context. |
| Intended producer and observer | Outside guarded-step producer; observer checks first reached rejection, holdings, semantic payload and separate diagnostic site. |
| Actual producer and observer | Independent paper derivation and comparison on the fixed B15 premises. [Scope](#b15-row08) |
| Case classes | Argument stops/waits; multiple guards might reject; all pass; operation suppressed. |
| First separating case | Contrast argument stop before any guard with two rejecting guards on obtained arguments. |
| Nominated evidence owner | PROPOSED: separate rule author and premise deriver; paper reader and outside producer; G for reconciliation and Q for independent checking of the same derivation/capture. |
| Positive controls | PROPOSED / NOT RUN: Record only the first rejecting membership position and suppress later tests and the operation. |
| Negative, missing or unsuccessful controls | PROPOSED / NOT RUN: Move a guard before an argument finishes or begin the request after a rejection. |
| Included | Included in the fixed B15 paper selection. Run supplied membership guards after the complete argument vector in parameter order. |
| Excluded on authority | No explicit exclusion for this edge. |
| Unresolved | The general test catalogue, reads of indices, use-once handling and report form remain open. |
| NOT RUN | Executable outside run, same-capture comparison and decoding, and wider mechanism or production checks. |
| J · judgment | Scoped paper agreement on reached transitions, ends and bought fields under the supplied premises. [Scope](#b15-row08) |
| E · execution | Row 08 OPEN / NOT RUN. [Closure](#b15-row08) |
| X · actual-build comparison | NOT RUN; separate B21 production bindings and generated comparisons required. |
| Sources | PLAN L70 · BASEPLAN L31 · DES D1009–1024, D1087–1094, D1135–1139, D1446–1452, D2203 · P6 L19–27 |

<a id="b15-conditions"></a>

### B15.conditions · Ordered condition tests

**Draft trial.** Run written conditions after the membership checks succeed. [Guards](GUARDS.md) · [Outside evidence](#b15-row08)

| P6 field | Disposition and evidence |
|---|---|
| Governing edition / descriptor | DES D1022–1024, D1043–1063, D1135–1139, D1446–1452. The adopted order and precedence apply. GC1, T1 and truth-valued test results retain trial standing. |
| Prerequisites | B13 and B14 for composition; supply admitted checked-action premises. Join a B14 rule or B19 request only within the fixed bound. Supply the signature tests, obtained values, passed membership and test-to-statement evidence. |
| Intended producer and observer | Outside condition-step producer; observer checks first rejecting test or unsettled condition at cutoff. |
| Actual producer and observer | Independent paper derivation and comparison on the fixed B15 premises. [Scope](#b15-row08) |
| Case classes | All pass, first of two rejects, membership rejects earlier, test is unpaid. |
| First separating case | With membership passed, two tests would reject; the first listed rejection suppresses the second. |
| Nominated evidence owner | PROPOSED: separate rule author and premise deriver; paper reader and outside producer; G for reconciliation and Q for independent checking of the same derivation/capture. |
| Positive controls | PROPOSED / NOT RUN: Proceed when all required tests pass, preserving each reached test. |
| Negative, missing or unsuccessful controls | PROPOSED / NOT RUN: Replace an unpaid test with rejection or omit a test solely because the proposition is true. |
| Included | Included in the fixed B15 paper selection. Run written conditions after the membership checks succeed. |
| Excluded on authority | No explicit exclusion for this edge. |
| Unresolved | Alternative invocation charges, memo hits, the distinction between condition truth and a test rejection, wire encoding and physical backing remain open. |
| NOT RUN | Executable outside run, same-capture comparison and decoding, and wider mechanism or production checks. |
| J · judgment | Scoped paper agreement on reached transitions, ends and bought fields under the supplied premises. [Scope](#b15-row08) |
| E · execution | Row 08 OPEN / NOT RUN. [Closure](#b15-row08) |
| X · actual-build comparison | NOT RUN; separate B21 production bindings and generated comparisons required. |
| Sources | PLAN L70 · BASEPLAN L31 · DES D1022–1024, D1043–1063, D1135–1139, D1446–1452 · P6 L19–27 |

<a id="b15-result"></a>

### B15.result · Evaluated-symbol result check

**Draft trial.** Read the supplied result disposition after a checked body returns and before use. [Checked results](RESULT.md) · [Outside evidence](#b15-row08)

| P6 field | Disposition and evidence |
|---|---|
| Governing edition / descriptor | DES D988–1001, D1026–1039, D1090–1092, D1213. Under 2a rejection fails naming the check and exhaustion stops on its own allowance. RJ1 and RC0 are scoped trial forms. |
| Prerequisites | B13 and B14 for composition; supply admitted checked-action premises. Join a B14 rule or B19 request only within the fixed bound. Supply checked arguments, reached result, instantiated result sort, check and its allowance. |
| Intended producer and observer | Outside result-check producer; reader verifies literal evidence or each constructor field. |
| Actual producer and observer | Independent paper derivation and comparison on the fixed B15 premises. [Scope](#b15-row08) |
| Case classes | Accepted literal; accepted constructor; unchecked field; exhausted or refusing check. |
| First separating case | Keep the result label and change one field; previous acceptance no longer supports the derivation. |
| Nominated evidence owner | PROPOSED: separate rule author and premise deriver; paper reader and outside producer; G for reconciliation and Q for independent checking of the same derivation/capture. |
| Positive controls | PROPOSED / NOT RUN: Admit a result with the required completed literal check or field-by-field evidence. |
| Negative, missing or unsuccessful controls | PROPOSED / NOT RUN: Treat the label or totality of the body alone as admission. |
| Included | Included in the fixed B15 paper selection. Read the supplied result disposition after a checked body returns and before use. |
| Excluded on authority | Evaluated symbols take and return no use-once values (DES D1029). |
| Unresolved | Checked-result mechanism and allowance protocol, actual literal invocation, constructor admission and general check placement remain open. The adopted manifest duty stands. |
| NOT RUN | Executable outside run, same-capture comparison and decoding, and wider mechanism or production checks. |
| J · judgment | Scoped paper agreement on reached transitions, ends and bought fields under the supplied premises. [Scope](#b15-row08) |
| E · execution | Row 08 OPEN / NOT RUN. [Closure](#b15-row08) |
| X · actual-build comparison | NOT RUN; separate B21 production bindings and generated comparisons required. |
| Sources | PLAN L70 · BASEPLAN L31 · DES D988–1001, D1026–1039, D1090–1092, D1213 · P6 L19–27 |

<a id="b15-row08"></a>

### B15 · executable outside evidence

**SOURCE · Row 08 OPEN / NOT RUN.** Row 07 compares 42 fixed starts and 84 ordinary and linked-exact offers. Each observer's paper traces contain 227 priced attempts and 6 supplied result-check records. The key's private `k_lit` shorthand for an exhausted record supplies no evidence of a literal-check invocation. The observed axis is the result check's own allowance. The revisable RJ1 payload choice was recorded by Claude A under the owner's delegation at `2026-11-28T13:10:59-06:00`. [Cases](CASES-GUARDS.md)

**PROPOSED · Closure.** Bind the exact executable outside producer, build, invocation, `b4-pair` rules and installed imports, maps, fixed grants, order, schedule and both observers to one emitted capture. Independently compare terminal return, failure payload or stop axis and the bought debit and remainder. Independently decode that same capture to verify the ready argument vector, membership order, written condition order, and each implicit test's originating check, ordered reused references and own paid phases. Verify the injective written-quote assignments, ordered head attempts and substitution, preceding commits, refused or reached subsequent operations, and the recorded result disposition under its own allowance. Confirm checked-action manifest duties separately.

**PROPOSED / NOT RUN · Controls.** Reject tests before the complete vector, a membership test after a condition, a duplicated payment assignment to an implicit test, a body entered at a refused quote, or a later result check reached after failure. Distinguish a test's own failure and original work cut from a guard rejection. At the supplied check map distinguish a named RJ1 rejection carrying the checked result from exhaustion on its own allowance. Reject a fabricated literal-check invocation, an execution debit for reading the supplied record under RC0 or a forwarded rejected result. Check pre-entry refusal without any priced witness. A separate proposed control after all tests accept refuses the written quote and retains its earlier argument assignment. Actual mechanism, qualification, physical access and wire encoding remain open.

<a id="b16-admission"></a>

### B16.admission · Term and rule admission in context

**Draft trial.** Judge the supplied resolved subject at its instantiated signature and context. [Admission](ADMISSION.md) · [Outside evidence](#b16-row08)

| P6 field | Disposition and evidence |
|---|---|
| Governing edition / descriptor | DES D933–943, D949–985, D988–1001, D1096–1114, D2209–2213. Pre-entry source judgment under the fixed bound. Build/representation choices have a separate artefact manifest. The B16 comparison uses the paper and direct reading tracks. |
| Prerequisites | B6 and B13 for composition; supplied resolved nodes, signatures and contexts can be used earlier. Supply ordered parameters, pattern/binder context, earlier substitutions and per-literal allowance. |
| Intended producer and observer | Outside admission producer; observer reads pre-entry decision and exact context. |
| Actual producer and observer | Paper derivation and comparison for the fixed B16 trial. [Scope](#b16-row08) |
| Case classes | Variable, application, bound argument body, rule RHS in its pattern context, literal. |
| First separating case | Two declarations share a display name at distinct positions; only the referenced declaration enters the judgment. |
| Nominated evidence owner | PROPOSED: separate rule author and premise deriver; paper reader and outside producer; G for reconciliation and Q for independent checking of the same derivation/capture. |
| Positive controls | PROPOSED / NOT RUN: Accept the rule RHS with evidence under its instantiated pattern context. |
| Negative, missing or unsuccessful controls | PROPOSED / NOT RUN: Reuse a pass under a changed binder profile or admit a cut literal check. |
| Included | Included for the fixed B16 paper selection. Judge the supplied resolved subject at its instantiated signature and context. |
| Excluded on authority | First build refuses constructors with bound parameters and functions held in data (DES D974, D2206, D2211). |
| Unresolved | Finite-data consistency, the literal-input mapping, full bound-parameter multiplicity and additional runtime/index tests remain open. |
| NOT RUN | Outside emitter, same-capture independent comparison and decoding, real manifest authentication and live literal/guard runs. |
| J · judgment | Paper judgment and direct-reading derivations under the supplied Report and Record premises, with the R5 key corrections. [Scope](#b16-row08) |
| E · execution | The admission phase has no evaluator events. Row 08 OPEN / NOT RUN. [Closure and controls](#b16-row08) |
| X · actual-build comparison | NOT RUN; separate B21 production bindings and generated comparisons required. |
| Sources | PLAN L71 · BASEPLAN L32 · DES D933–943, D949–985, D988–1001, D1096–1114, D2209–2213 · P6 L19–27 |

<a id="b16-obligations"></a>

### B16.obligations · Contextual membership obligation generation

**Draft trial.** Form context-bound statements in the proposed child-first parameter order. [Admission](ADMISSION.md) · [Outside evidence](#b16-row08)

| P6 field | Disposition and evidence |
|---|---|
| Governing edition / descriptor | DES D951–961, D976–985, D1009–1019, D1096–1114, D2188. Pre-entry source judgment under the fixed bound. Build/representation choices have a separate artefact manifest. Read through the first refusal by the owner’s choice. The missing-prerequisite stop is a proposed trial convention. |
| Prerequisites | B6 and B13 for composition; supplied resolved nodes, signatures and contexts can be used earlier. Supply resolved application, argument order, indices and declared bound-argument profile. |
| Intended producer and observer | Outside generator; reader joins every argument site to its obligation and binder context. |
| Actual producer and observer | Paper derivation and comparison for the fixed B16 trial. [Scope](#b16-row08) |
| Case classes | Same/different sort node, different written indices, dependent later argument and bound body. |
| First separating case | Substituted indices written 2+2 and 4 give distinct nodes under the proposed comparison. |
| Nominated evidence owner | PROPOSED: separate rule author and premise deriver; paper reader and outside producer; G for reconciliation and Q for independent checking of the same derivation/capture. |
| Positive controls | PROPOSED / NOT RUN: Generate all obligations with earlier arguments substituted. |
| Negative, missing or unsuccessful controls | PROPOSED / NOT RUN: Settle an obligation simply because it was emitted, or merge the two differently indexed sites. |
| Included | Included for the fixed B16 paper selection. Form context-bound statements in the proposed child-first parameter order. |
| Excluded on authority | The slice-1 comparison proposal excludes admission-time evaluation of index terms (DES D1097). |
| Unresolved | Additional tests that might read an index at a call remain open. |
| NOT RUN | Outside emitter, same-capture independent comparison and decoding, real manifest authentication and live literal/guard runs. |
| J · judgment | Paper judgment and direct-reading derivations under the supplied Report and Record premises, with the R5 key corrections. [Scope](#b16-row08) |
| E · execution | The admission phase has no evaluator events. Row 08 OPEN / NOT RUN. [Closure and controls](#b16-row08) |
| X · actual-build comparison | NOT RUN; separate B21 production bindings and generated comparisons required. |
| Sources | PLAN L71 · BASEPLAN L32 · DES D951–961, D976–985, D1009–1019, D1096–1114, D2188 · P6 L19–27 |

<a id="b16-status"></a>

### B16.status · Direct evidence and status

**Draft trial.** Read dispositions on the supplied record stores with the exact statement, account and scope. [Evidence](EVIDENCE.md) · [Outside evidence](#b16-row08)

| P6 field | Disposition and evidence |
|---|---|
| Governing edition / descriptor | DES D988–1005, D1010–1022, D1072–1094, D1110–1114. Pre-entry source judgment under the fixed bound. Build/representation choices have a separate artefact manifest. Manifest qualification and B0 origin or replay are explicit premises where a record counts. |
| Prerequisites | B6 and B13 for composition; supplied resolved nodes, signatures and contexts can be used earlier. Supply the exact statement/site, admitted evidence, manifest and any replayed checker result. |
| Intended producer and observer | Outside direct reader; independent observer checks status and resulting admission disposition. |
| Actual producer and observer | Paper derivation and comparison for the fixed B16 trial. [Scope](#b16-row08) |
| Case classes | Identical nodes, distinct nodes, completed negative, exhaustion, opposed admitted evidence. |
| First separating case | Distinct nodes alone give unknown; admitted yes and no at that site give conflict. |
| Nominated evidence owner | PROPOSED: separate rule author and premise deriver; paper reader and outside producer; G for reconciliation and Q for independent checking of the same derivation/capture. |
| Positive controls | PROPOSED / NOT RUN: Read a completed applicable negative with its required soundness and account. |
| Negative, missing or unsuccessful controls | PROPOSED / NOT RUN: Certify no from node inequality or exhaustion, or use conflicting evidence as a licence. |
| Included | Included for the fixed B16 paper selection. Read dispositions on the supplied record stores with the exact statement, account and scope. |
| Excluded on authority | No named membership assumptions in slice 1 (DES D1019); the general site evidence reader starts in slice 2 (DES D1077–1078). |
| Unresolved | The admission allowance `k_lit`, actual manifest authentication, who may add evidence and the `testEven` contract remain open. |
| NOT RUN | Outside emitter, same-capture independent comparison and decoding, real manifest authentication and live literal/guard runs. |
| J · judgment | Paper judgment and direct-reading derivations under the supplied Report and Record premises, with the R5 key corrections. [Scope](#b16-row08) |
| E · execution | The admission phase has no evaluator events. Row 08 OPEN / NOT RUN. [Closure and controls](#b16-row08) |
| X · actual-build comparison | NOT RUN; separate B21 production bindings and generated comparisons required. |
| Sources | PLAN L71 · BASEPLAN L32 · DES D988–1005, D1010–1022, D1072–1094, D1110–1114 · P6 L19–27 |

<a id="b16-row08"></a>

### B16 · executable outside evidence

**SOURCE · Row 08 OPEN / NOT RUN.** Row 07 checked 32 frozen starts with 33 start and mapping cases on two tracks. It counted 66 case-track records for each observer and 118 ordered obligation entries across those tracks and branches. The R4 key had a wrong rule-result refusal ground and attributed both stop conditions to the owner. R5 corrects those two fields. The owner's first-refusal decision is in the owner reply at transcript line 114258, `2026-11-28T16:58:58.565Z`, raw SHA-256 `b143cb54d9332269ab653c7d75b6cbe19d18f2fb778141e2639ef9249f74686f`. An unmet prerequisite stops the trial without a decision under PROPOSED standing. A’s corroboration of the tuple input case carries its disclosed exposure to the family and dependency. [Inputs and premises](CASES-ADMISSION.md)

**PROPOSED · Closure.** Bind the exact executable outside admission producer, build and invocation to the trial rules, imports, resolved sites and contexts, stores, mapping, track, schedule and two observers. Preserve the actual capture of the Report and ordered Record at each case. Independently compare the disposition, refusal condition and locator, inventories, readings and marks. Independently decode the same capture to check statement identity, evidence inspected and counted, test applicability, manifest qualification or premise and B0 origin and replay. Distinguish evidence of a prior checker report from reliance on it. Live literal checks and guard execution would require their own binding.

**PROPOSED / NOT RUN · Controls.** Exercise an applicable record and a completed finite comparison. Reject a foreign un-replayed check, a manifest at another site, and identity alone as a direct `same` receipt. Keep conflicts, either-axis cutoff, form exclusion and a missing mapping distinct. Reject a read after the first refusal or missing premise, a call-argument ground at a rule result, a later independent argument marked read, and a considered test presented as a guard put in. Actual manifest authentication, the input mapping, the full binder multiplicity, the numerical admission envelope `k_lit` and a specified `testEven` contract remain open.

<a id="b17-source-check"></a>

### B17.source-check · Narrower use-once check

**Open.** Accept a scope or refuse it at an identified clause and place.

| P6 field | Disposition and evidence |
|---|---|
| Governing edition / descriptor | DES D162–180, D209–213, D2215–2223. §1.30 narrower source rule and §19.6 one-way comparison under the slice-1 bound. |
| Prerequisites | B14 and B16 for composition; supply an admitted context with each variable’s use-once standing. Supply binder positions, admitted graph and use-once standing of free values. |
| Intended producer and observer | Outside source checker; observer reads the static verdict and independently justified controls. |
| Actual producer and observer | No actual observer/producer receipt for this open subject in the bound inputs. |
| Case classes | Eligible handoff; actual misuse; unsupported but dynamically correct capture; eligible waiting helper. |
| First separating case | Direct output continuation consumes an outside value; a helper asks without capturing the value its caller retains. |
| Nominated evidence owner | PROPOSED: separate rule author and premise deriver; paper reader and outside producer; G for reconciliation and Q for independent checking of the same derivation/capture. |
| Positive controls | PROPOSED / NOT RUN: Accept the eligible helper and pass(x)=x; count the refused-but-right capture separately. |
| Negative, missing or unsuccessful controls | PROPOSED / NOT RUN: Refuse a true double consumption, and expose an indiscriminate accept-all or refuse-all checker. |
| Included | Open J scope: Accept a scope or refuse it at an identified clause and place. |
| Excluded on authority | The narrower rule refuses binders consuming an outside use-once value (DES D209–213). |
| Unresolved | Wider capture rules, whole-language census and generated corpus qualification remain open. |
| NOT RUN | Subject J derivation, positive and negative controls, independent checks and production comparisons. |
| J · judgment | Open; no subject J receipt. |
| E · execution | No numerical E receipt for this judgment. |
| X · actual-build comparison | NOT RUN; B21 check (3) needs each generated accepted term/input plus independently justified positives, true misuses and refused-right cases. |
| Sources | PLAN L72 · BASEPLAN L33 · DES D162–180, D209–213, D2215–2223 · P6 L19–27 |

<a id="b17-reference-account"></a>

### B17.reference-account · Reference activation and ownership account

**Open.** Count each value’s consumptions, handoffs and holdings across logical activations.

| P6 field | Disposition and evidence |
|---|---|
| Governing edition / descriptor | DES D182–186, D211, D1216–1225, D1232–1238, D1271–1283, D2215–2223, D2502–2524. §1.30 narrower source rule and §19.6 one-way comparison under the slice-1 bound. |
| Prerequisites | B14 and B16 for composition; supply an admitted context with each variable’s use-once standing. Supply inputs, maker occurrence and visit, value names, activations and reached exits. |
| Intended producer and observer | Outside reference-account producer; independent observer reads per-value consumption, maker, handoff and holdings. |
| Actual producer and observer | No actual observer/producer receipt for this open subject in the bound inputs. |
| Case classes | Return; failure, cut or wait with retained values; equal-payload productions; accepted double consumption. |
| First separating case | A waiting helper leaves h held by its caller; after done it may hand on or finish h exactly once. |
| Nominated evidence owner | PROPOSED: separate rule author and premise deriver; paper reader and outside producer; G for reconciliation and Q for independent checking of the same derivation/capture. |
| Positive controls | PROPOSED / NOT RUN: Check per-value at-most-once and complete handoff on return or retained holdings at another exit. |
| Negative, missing or unsuccessful controls | PROPOSED / NOT RUN: Accepting a run that consumes h twice is a counterexample; swapping equal-payload makers defeats a total-only observer. |
| Included | Open J scope: Count each value’s consumptions, handoffs and holdings across logical activations. |
| Excluded on authority | No explicit exclusion for this edge. |
| Unresolved | Maker projection, promised-once function events and actual watch/act correspondence remain open. |
| NOT RUN | Subject J derivation, positive and negative controls, independent checks and production comparisons. |
| J · judgment | Open; no subject J receipt. |
| E · execution | No numerical E receipt for this judgment. |
| X · actual-build comparison | NOT RUN; check (3) concerns reference counts, while compiled/reference check (2) requires independent evidence of actual use at matching activations. |
| Sources | PLAN L72 · BASEPLAN L33 · DES D182–186, D211, D1216–1225, D1232–1238, D1271–1283, D2215–2223, D2502–2524 · P6 L19–27 |

<a id="b18-store"></a>

### B18.store · Store/content identity and dependencies

**Open.** Read resolved nodes and their actual dependency references under the named profile.

| P6 field | Disposition and evidence |
|---|---|
| Governing edition / descriptor | DES D217–219, D317–320, D459–505, D2188. §§2.1–2.7 and §6.4; named store/profile and the slice-1 bound. Schema and record proposals retain their standing. |
| Prerequisites | B15–17 for composition; local J can use supplied resolved records with a named profile and bound. Supply immutable theory, declarations, terms, rules and explicit references. |
| Intended producer and observer | Outside store reader; observer follows declaration identity and provenance to the referenced entries. |
| Actual producer and observer | No actual observer/producer receipt for this open subject in the bound inputs. |
| Case classes | Same spelling at different declaration positions, shared content, indexed family, recursive group. |
| First separating case | Two declarations in one theory share a name but a reference selects only one position. |
| Nominated evidence owner | PROPOSED: separate rule author and premise deriver; paper reader and outside producer; G for reconciliation and Q for independent checking of the same derivation/capture. |
| Positive controls | PROPOSED / NOT RUN: Read the exact referenced declaration and its reached rules and evidence. |
| Negative, missing or unsuccessful controls | PROPOSED / NOT RUN: Swap equal-name declarations or accept another profile’s digest without migration evidence. |
| Included | Open J scope: Read resolved nodes and their actual dependency references under the named profile. |
| Excluded on authority | No explicit exclusion for this edge. |
| Unresolved | External identity, theory identity across versions, canonical bytes and some record fields remain open. |
| NOT RUN | Subject J derivation, positive and negative controls, independent checks and production comparisons. |
| J · judgment | Open; no subject J receipt. |
| E · execution | No numerical E receipt for this judgment. |
| X · actual-build comparison | NOT RUN; separate B21 production bindings and generated comparisons required. |
| Sources | PLAN L73 · BASEPLAN L34 · DES D217–219, D317–320, D459–505, D2188 · P6 L19–27 |

<a id="b18-meaning"></a>

### B18.meaning · Meaning manifest plus uses

**Open.** Compute the stated term’s manifest and uses and check it against the bound.

| P6 field | Disposition and evidence |
|---|---|
| Governing edition / descriptor | DES D288–300, D317–325, D921–942, D1602–1609, D2206. §§2.1–2.7 and §6.4; named store/profile and the slice-1 bound. Schema and record proposals retain their standing. |
| Prerequisites | B15–17 for composition; local J can use supplied resolved records with a named profile and bound. Supply source admission evidence, reached signatures/rules, effects, actual evidence dependencies and bound. |
| Intended producer and observer | Outside manifest computer; observer checks uses, roles, acting times and first bound result. |
| Actual producer and observer | No actual observer/producer receipt for this open subject in the bound inputs. |
| Case classes | Guard retained at admission; reached checked action; first bound passes or fails; artefact-only addition. |
| First separating case | Add a guard dependency belonging only to the artefact: the same stated term keeps its original meaning manifest and uses. |
| Nominated evidence owner | PROPOSED: separate rule author and premise deriver; paper reader and outside producer; G for reconciliation and Q for independent checking of the same derivation/capture. |
| Positive controls | PROPOSED / NOT RUN: Return the uses and check the manifest with the evidence actually used for admission. |
| Negative, missing or unsuccessful controls | PROPOSED / NOT RUN: Drop a possible source failure on the strength of later representation evidence or omit the uses result. |
| Included | Open J scope: Compute the stated term’s manifest and uses and check it against the bound. |
| Excluded on authority | No explicit exclusion for this edge. |
| Unresolved | Precise record fields and aspects of fixed-bound scope remain open. |
| NOT RUN | Subject J derivation, positive and negative controls, independent checks and production comparisons. |
| J · judgment | Open; no subject J receipt. |
| E · execution | No numerical E receipt for this judgment. |
| X · actual-build comparison | NOT RUN; separate B21 production bindings and generated comparisons required. |
| Sources | PLAN L73 · BASEPLAN L34 · DES D288–300, D317–325, D921–942, D1602–1609, D2206 · P6 L19–27 |

<a id="b18-artefact"></a>

### B18.artefact · Artefact manifest check

**Open.** Join actual artefact dependencies to the meaning manifest and perform the second check.

| P6 field | Disposition and evidence |
|---|---|
| Governing edition / descriptor | DES D288–299, D317–320, D921–943, D1602–1609, D2188–2190. §§2.1–2.7 and §6.4; named store/profile and the slice-1 bound. Schema and record proposals retain their standing. |
| Prerequisites | B15–17 for composition; local J can use supplied resolved records with a named profile and bound. Supply first check, artefact-only checks/resources, named reader/lowering/backend and fixed bound. |
| Intended producer and observer | Outside artefact-manifest producer; observer checks newly added dependencies, second check and root provenance. |
| Actual producer and observer | No actual observer/producer receipt for this open subject in the bound inputs. |
| Case classes | Both checks fit; extra artefact-only dependency; missing root entry; first fits but second fails. |
| First separating case | Under a fitting meaning manifest, add an artefact-only entry the bound forbids; the second check fails. |
| Nominated evidence owner | PROPOSED: separate rule author and premise deriver; paper reader and outside producer; G for reconciliation and Q for independent checking of the same derivation/capture. |
| Positive controls | PROPOSED / NOT RUN: Retain the reader, lowering, backend and applicable checks and resources in a fitting root. |
| Negative, missing or unsuccessful controls | PROPOSED / NOT RUN: Reuse the first check for the second or omit the backend at the root. |
| Included | Open J scope: Join actual artefact dependencies to the meaning manifest and perform the second check. |
| Excluded on authority | Slice 1 uses the plain path with no planner (DES D942, D2190). |
| Unresolved | Actual five stage records, lock bindings, plain machine path and physical stack-stop qualification remain outstanding. |
| NOT RUN | Subject J derivation, positive and negative controls, independent checks and production comparisons. |
| J · judgment | Open; no subject J receipt. |
| E · execution | No numerical E receipt for this judgment. |
| X · actual-build comparison | NOT RUN; B21 check (4) needs the actual root manifest naming its reader, lowering and backend. |
| Sources | PLAN L73 · BASEPLAN L34 · DES D288–299, D317–320, D921–943, D1602–1609, D2188–2190 · P6 L19–27 |

<a id="b19-ask"></a>

### B19.ask · Ask/output suspension

**Open.** Produce the output request and save the whole continuation and pending caller frames.

| P6 field | Disposition and evidence |
|---|---|
| Governing edition / descriptor | DES D211, D298, D1128–1139, D1193–1216, D2203–2206. Abstract bytes/empty done under the fixed bound; amounts and host wire absent from this judgment. |
| Prerequisites | B14, B17, B18 and applicable B15 guards; supply the admitted bytes, instantiated reply context, held values and funded synthetic success premises. Supply selected output site, observed byte argument, saved continuation, caller holdings and guard premises. |
| Intended producer and observer | Outside G-Ask producer; observer reads bytes at that request, saved frames and separate holdings. |
| Actual producer and observer | No actual observer/producer receipt for this open subject in the bound inputs. |
| Case classes | Helper asks with a caller-held value; guarded request under discharged premises; unanswered fork. |
| First separating case | A helper reaches output while its caller holds h; h must still be present in the saved account. |
| Nominated evidence owner | PROPOSED: separate rule author and premise deriver; paper reader and outside producer; G for reconciliation and Q for independent checking of the same derivation/capture. |
| Positive controls | PROPOSED / NOT RUN: Produce one request with the byte argument and the complete suspended call context. |
| Negative, missing or unsuccessful controls | PROPOSED / NOT RUN: Drop the caller frame or include the bound continuation as an observed output argument. |
| Included | Open J scope: Produce the output request and save the whole continuation and pending caller frames. |
| Excluded on authority | Real host wire and irreversible output are outside this abstract batch (BASEPLAN L35, L57). |
| Unresolved | Exact output symbol/signature, host wire, system-call model and request price remain open. |
| NOT RUN | Subject J derivation, positive and negative controls, independent checks and production comparisons. |
| J · judgment | Open; no subject J receipt. |
| E · execution | No numerical E receipt for this judgment. |
| X · actual-build comparison | NOT RUN; separate B21 production bindings and generated comparisons required. |
| Sources | PLAN L74 · BASEPLAN L35 · DES D211, D298, D1128–1139, D1193–1216, D2203–2206 · P6 L19–27 · P6 L5–7 · BASEPLAN L55–57 |

<a id="b19-reply-wait"></a>

### B19.reply-wait · Refused reply, retry or unanswered wait

**Open.** Refuse a bad reply without commitment; preserve the asked state for a retry or wait.

| P6 field | Disposition and evidence |
|---|---|
| Governing edition / descriptor | DES D1216–1227, D1244–1252, D2203. Abstract bytes/empty done under the fixed bound; amounts and host wire absent from this judgment. |
| Prerequisites | B14, B17, B18 and applicable B15 guards; supply the admitted bytes, instantiated reply context, held values and funded synthetic success premises. Supply the pending request/continuation, same initial holdings and alternative reply schedules. |
| Intended producer and observer | Outside reply-check producer; observer reads refused-attempt report, unchanged request and held account. |
| Actual producer and observer | No actual observer/producer receipt for this open subject in the bound inputs. |
| Case classes | Bad reply then retry, unanswered request, earlier mismatch before wait. |
| First separating case | Fork at the same asked state: attempt a bad reply on one branch and offer nothing on the other. |
| Nominated evidence owner | PROPOSED: separate rule author and premise deriver; paper reader and outside producer; G for reconciliation and Q for independent checking of the same derivation/capture. |
| Positive controls | PROPOSED / NOT RUN: Retain the refused attempt separately and leave the same continuation able to receive a valid reply; unanswered branch waits. |
| Negative, missing or unsuccessful controls | PROPOSED / NOT RUN: Turn reply refusal into program failure, transfer ownership on checking, or erase an earlier mismatch at wait. |
| Included | Open J scope: Refuse a bad reply without commitment; preserve the asked state for a retry or wait. |
| Excluded on authority | Concrete wire and unpaid-preparation outcome lie outside the funded abstract batch (BASEPLAN L35, L57; P6 L7). |
| Unresolved | Host completion, reply provenance, charges and unpaid-preparation outcome remain open. |
| NOT RUN | Subject J derivation, positive and negative controls, independent checks and production comparisons. |
| J · judgment | Open; no subject J receipt. |
| E · execution | No numerical E receipt for this judgment. |
| X · actual-build comparison | NOT RUN; separate B21 production bindings and generated comparisons required. |
| Sources | PLAN L74 · BASEPLAN L35 · DES D1216–1227, D1244–1252, D2203 · P6 L19–27 · P6 L5–7 · BASEPLAN L55–57 |

<a id="b19-resume"></a>

### B19.resume · Successful done continuation

**Open.** Commit one admitted, fully prepared reply and resume the saved continuation once.

| P6 field | Disposition and evidence |
|---|---|
| Governing edition / descriptor | DES D1216–1227, D1250, D2203. Abstract bytes/empty done under the fixed bound; amounts and host wire absent from this judgment. |
| Prerequisites | B14, B17, B18 and applicable B15 guards; supply the admitted bytes, instantiated reply context, held values and funded synthetic success premises. Supply an already asked state, admitted empty done, successful preparation and funding. |
| Intended producer and observer | Outside synthetic continuation producer; observer checks commit, once-only resumption and caller holdings. |
| Actual producer and observer | No actual observer/producer receipt for this open subject in the bound inputs. |
| Case classes | Done on first attempt, bad offer followed by done, competing second reply, unpaid preparation. |
| First separating case | After a refused offer, retry with empty done and contrast exactly one resumption with the still-waiting fork. |
| Nominated evidence owner | PROPOSED: separate rule author and premise deriver; paper reader and outside producer; G for reconciliation and Q for independent checking of the same derivation/capture. |
| Positive controls | PROPOSED / NOT RUN: Commit once after preparation and preserve the caller’s live value across resumption. |
| Negative, missing or unsuccessful controls | PROPOSED / NOT RUN: Resume on checking alone or commit a second reply to the same request. |
| Included | Open J scope: Commit one admitted, fully prepared reply and resume the saved continuation once. |
| Excluded on authority | Prices, actual wire and unpaid-preparation outcome are held outside synthetic success (BASEPLAN L35, L57; P6 L7). |
| Unresolved | Unpaid preparation has no chosen run outcome; host interface, wire identity, reply/resume price and completion provenance remain open. |
| NOT RUN | Subject J derivation, positive and negative controls, independent checks and production comparisons. |
| J · judgment | Open; no subject J receipt. |
| E · execution | No numerical E receipt for this judgment. |
| X · actual-build comparison | NOT RUN; separate B21 production bindings and generated comparisons required. |
| Sources | PLAN L74 · BASEPLAN L35 · DES D1216–1227, D1250, D2203 · P6 L19–27 · P6 L5–7 · BASEPLAN L55–57 |

<a id="b20-outcome"></a>

### B20.outcome · Outcome and report classification

**Open.** Classify the subject and phase with the enclosing run’s outcome separately.

| P6 field | Disposition and evidence |
|---|---|
| Governing edition / descriptor | DES D619–631, D1193–1213, D1259–1268. §§8.8–8.12 under the named observation, bound and tracking claim; J on supplied records. |
| Prerequisites | B14 and B17–19 for composition; supply records with their phase, producer, observer and matched start. Supply return/failure/asked/cut records, pre-entry admission status, runner cause, prefix and holdings. |
| Intended producer and observer | Outside report-classification producer; observer distinguishes subject/phase and the runner or build report. |
| Actual producer and observer | No actual observer/producer receipt for this open subject in the bound inputs. |
| Case classes | Ordinary none, failed(payload,held), asked, W/C cut, pre-run refusal, clean host-stop, uncontrolled fault. |
| First separating case | Compare an allowance cut with a runner interruption preserving the same committed prefix. |
| Nominated evidence owner | PROPOSED: separate rule author and premise deriver; paper reader and outside producer; G for reconciliation and Q for independent checking of the same derivation/capture. |
| Positive controls | PROPOSED / NOT RUN: Classify the allowance cut and clean runner stop under their distinct rules; retain recorded evidence. |
| Negative, missing or unsuccessful controls | PROPOSED / NOT RUN: Recast a killed process or missing record as a clean permitted resource stop, or admission refusal as a returned value. |
| Included | Open J scope: Classify the subject and phase with the enclosing run’s outcome separately. |
| Excluded on authority | No explicit exclusion for this edge. |
| Unresolved | Precise report encoding, result-check outcomes and qualification of clean C stack stops remain open. |
| NOT RUN | Subject J derivation, positive and negative controls, independent checks and production comparisons. |
| J · judgment | Open; no subject J receipt. |
| E · execution | No numerical E receipt for this judgment. |
| X · actual-build comparison | NOT RUN; separate B21 production bindings and generated comparisons required. |
| Sources | PLAN L75 · BASEPLAN L36 · DES D619–631, D1193–1213, D1259–1268 · P6 L19–27 |

<a id="b20-observation"></a>

### B20.observation · Result, failure and physical-stop observation

**Open.** Compare returned values, failure payload/holdings, ordered requests and resource-stop evidence.

| P6 field | Disposition and evidence |
|---|---|
| Governing edition / descriptor | DES D623–631, D1199–1211, D1229–1248, D1259–1268. §§8.8–8.12 under the named observation, bound and tracking claim; J on supplied records. |
| Prerequisites | B14 and B17–19 for composition; supply records with their phase, producer, observer and matched start. Supply tracking claim, per-value evidence, observed payloads, stop cause and manifest/bound permission. |
| Intended producer and observer | Outside paired-record observer; intended real producers later are the reference, compiled machine/watch and runner. |
| Actual producer and observer | DES D1260 and D2639 report 28 historical comparisons after excluding a run with an invalid reference. The independent check used 56 replays and 246 instructions. It found five agreements, four resource stops, 17 refusals and two inconclusive cases. No resource stop counted as agreement. The bound inputs supply no current B20 subject-comparison receipt. |
| Case classes | Related return; equal failure and holdings; permitted resource stop with ordered prefix and value-wise counts; fault. |
| First separating case | Keep requests equal through a resource stop but increase one compiled value’s count beyond the reference. |
| Nominated evidence owner | PROPOSED: separate rule author and premise deriver; paper reader and outside producer; G for reconciliation and Q for independent checking of the same derivation/capture. |
| Positive controls | PROPOSED / NOT RUN: Validate permission, ordered prefix and per-value consumption inequality for a permitted stop; record incomplete. |
| Negative, missing or unsuccessful controls | PROPOSED / NOT RUN: Accept matching prefixes without checking the consumption inequality, or treat missing permission evidence as permission. |
| Included | Open J scope: Compare returned values, failure payload/holdings, ordered requests and resource-stop evidence. |
| Excluded on authority | No explicit exclusion for this edge. |
| Unresolved | Physical origin, permitted-stop qualification and clean C stack guard need independent runtime evidence. |
| NOT RUN | Subject J derivation, positive and negative controls, independent checks and production comparisons. |
| J · judgment | Open; no subject J receipt. |
| E · execution | No numerical E receipt for this judgment. |
| X · actual-build comparison | NOT RUN; separate B21 production bindings and generated comparisons required. |
| Sources | PLAN L75 · BASEPLAN L36 · DES D623–631, D1199–1211, D1229–1248, D1259–1268 · P6 L19–27 |

<a id="b20-comparison"></a>

### B20.comparison · Comparison verdict

**Open.** Decide agreement, established mismatch or incomplete from checked observations.

| P6 field | Disposition and evidence |
|---|---|
| Governing edition / descriptor | DES D1229–1254, D1256–1268, D1271–1293, D2190, D2218–2223. §§8.8–8.12 under the named observation, bound and tracking claim; J on supplied records. |
| Prerequisites | B14 and B17–19 for composition; supply records with their phase, producer, observer and matched start. Supply comparable starts, ordered requests, related outcomes, failure holdings, per-activation use and checked origins. |
| Intended producer and observer | Outside comparison producer; independent observer checks each requirement against matched records. |
| Actual producer and observer | No actual observer/producer receipt for this open subject in the bound inputs. |
| Case classes | Completed agreement; mismatch before waiting; wait without mismatch, fuel cut, permitted stop or unchecked use. |
| First separating case | Change the first observed output byte and then wait; a separate equal-return pair lacking checked compiled use stays incomplete. |
| Nominated evidence owner | PROPOSED: separate rule author and premise deriver; paper reader and outside producer; G for reconciliation and Q for independent checking of the same derivation/capture. |
| Positive controls | PROPOSED / NOT RUN: Recognize complete agreement only with all required observations and corresponding activations checked. |
| Negative, missing or unsuccessful controls | PROPOSED / NOT RUN: Reject an agreement verdict on equal results with unchecked use, and any incomplete verdict that erases an established byte mismatch. |
| Included | Open J scope: Decide agreement, established mismatch or incomplete from checked observations. |
| Excluded on authority | No explicit exclusion for this edge. |
| Unresolved | Actual production bindings, wrong-lowering and damaged-watch controls, corpus threshold and acceptable incomplete remainder remain open. |
| NOT RUN | Subject J derivation, positive and negative controls, independent checks and production comparisons. |
| J · judgment | Open; no subject J receipt. |
| E · execution | No numerical E receipt for this judgment. |
| X · actual-build comparison | NOT RUN; B21 check (2) requires generated reference/compiled runs, independent actual-act observation, wrong lowering and damaged-watch controls. |
| Sources | PLAN L75 · BASEPLAN L36 · DES D1229–1254, D1256–1268, D1271–1293, D2190, D2218–2223 · P6 L19–27 |

<a id="join-entry-calls"></a>

### JOIN.entry-calls · Entry → call → ordered arguments → let/body

**Open composition boundary.** Paid entry, stopped argument and first body occurrence; distinguish forwarding a value from reevaluating it.

| P6 field | Disposition and evidence |
|---|---|
| Governing edition / descriptor | DES and FORM R7.1 as pinned; PLAN and adopted P6. A composite descriptor and build identity must be supplied at execution. |
| Prerequisites | B2 local/literal/entry plus B3; resolved callee and ordered argument sites. |
| Intended producer and observer | One outside emitter for composed program; compare first unpaid event, private prefix and named export. |
| Actual producer and observer | No joined producer/observer capture is bound for this row. |
| Case classes | Paid entry, stopped argument and first body occurrence; distinguish forwarding a value from reevaluating it. |
| First separating case | Cut in argument two. Body must remain unreached even if the same value appears in another slot. |
| Nominated evidence owner | Proposed B2/B3 rule owners, independent G/Q. |
| Positive controls | Plan: two written calls versus one evaluation and two references to the bound result. |
| Negative, missing or unsuccessful controls | Plan: introduce a duplicate entry debit or phantom body event. |
| Included | Required boundary in the proposed coverage register. |
| Excluded on authority | No authority exclusion recorded for this boundary. |
| Unresolved | Shared occurrence/visit conventions and composed grant accounting. |
| NOT RUN | Joined execution and whole-slice comparison. |
| J · judgment | No independent joined judgment receipt supplied. |
| E · execution | No joined outside-event capture bound. |
| X · actual-build comparison | NOT RUN. |
| Sources | PLAN:L52–76 · PLAN-REVIEW · reference semantics and judgments · BASEPLAN · dependencies · P6:P1/P6 |

<a id="join-constructors"></a>

### JOIN.constructors · Call/constructor → memo and case

**Open composition boundary.** Repeated fields, pooled equal contents, visibility of a completed memo entry, declaration validity before dispatch.

| P6 field | Disposition and evidence |
|---|---|
| Governing edition / descriptor | DES and FORM R7.1 as pinned; PLAN and adopted P6. A composite descriptor and build identity must be supplied at execution. |
| Prerequisites | B2–B6; include B11/12 when selectors consume constructed tuples/bytes. |
| Intended producer and observer | Outside evaluator over a single scoped start with explicit identities and cache. |
| Actual producer and observer | No joined producer/observer capture is bound for this row. |
| Case classes | Repeated fields, pooled equal contents, visibility of a completed memo entry, declaration validity before dispatch. |
| First separating case | Stop while a computed value is still pending, then compare with an otherwise identical completed-cache start. |
| Nominated evidence owner | Proposed constructor, memo and selector rule leads; G/Q for composed run. |
| Positive controls | Plan: same content with distinct handles and correct staged/committed status. |
| Negative, missing or unsuccessful controls | Plan: turn a pending entry into a hit; substitute a foreign declaration with the same ordinal. |
| Included | Required boundary in the proposed coverage register. |
| Excluded on authority | No authority exclusion recorded for this boundary. |
| Unresolved | Memo/branch price, selected cache state and identity at start. |
| NOT RUN | Joined execution and whole-slice comparison. |
| J · judgment | No independent joined judgment receipt supplied. |
| E · execution | No joined outside-event capture bound. |
| X · actual-build comparison | NOT RUN. |
| Sources | PLAN:L52–76 · PLAN-REVIEW · reference semantics and judgments · BASEPLAN · dependencies · P6:P1/P6 |

<a id="join-iter-primitives"></a>

### JOIN.iter-primitives · Loop / arithmetic and data operations

**Open composition boundary.** Move across a loop-index width boundary or supply a previously computed operand to a primitive.

| P6 field | Disposition and evidence |
|---|---|
| Governing edition / descriptor | DES and FORM R7.1 as pinned; PLAN and adopted P6. A composite descriptor and build identity must be supplied at execution. |
| Prerequisites | B3 then B7; B1/4/6 for B8; B1 with B9/10; B2/4 with B11/12. Match each used descriptor and purchase. |
| Intended producer and observer | Outside producer for each composed use; explicit previous debit and first unpaid axis at linked export. |
| Actual producer and observer | No joined producer/observer capture is bound for this row. |
| Case classes | Move across a loop-index width boundary or supply a previously computed operand to a primitive. |
| First separating case | One unit short on the growing index; separately select a computed zero from an earlier event, then quote its next use from validated metadata. |
| Nominated evidence owner | Proposed batch rule and price leads; trace and witness reviewers. |
| Positive controls | Plan: pay exactly once at each event, including when the result equals an existing value. |
| Negative, missing or unsuccessful controls | Plan: charge a child twice or substitute a forbidden early payload read. |
| Included | Required boundary in the proposed coverage register. |
| Excluded on authority | No authority exclusion recorded for this boundary. |
| Unresolved | Unpriced or held edges stay separate; no assumed general tariff. |
| NOT RUN | Joined execution and whole-slice comparison. |
| J · judgment | No independent joined judgment receipt supplied. |
| E · execution | No joined outside-event capture bound. |
| X · actual-build comparison | NOT RUN. |
| Sources | PLAN:L52–76 · PLAN-REVIEW · reference semantics and judgments · BASEPLAN · dependencies · P6:P1/P6 |

<a id="join-guards"></a>

### JOIN.guards · Admission and totality → guarded matching and Ask

**Open composition boundary.** Ordered arguments, membership, condition checks and result on the selected rule; apply guards before issuing the request.

| P6 field | Disposition and evidence |
|---|---|
| Governing edition / descriptor | DES and FORM R7.1 as pinned; PLAN and adopted P6. A composite descriptor and build identity must be supplied at execution. |
| Prerequisites | B6/B13/B16 supplied judgments; B14 guard-free or explicitly discharged premises can start earlier; join B15 then B19. |
| Intended producer and observer | Reference judgment checker over resolved terms and an ordered record of attempts; later evaluator at the fixed bound. |
| Actual producer and observer | No joined producer/observer capture is bound for this row. |
| Case classes | Ordered arguments, membership, condition checks and result on the selected rule; apply guards before issuing the request. |
| First separating case | Stop an argument before any guard, then use two potentially rejecting guards on a fully evaluated call. |
| Nominated evidence owner | Proposed B13–16 judgment leads and B19 owner with separate reviewers. |
| Positive controls | Plan: failed nested match leaves consumption unchanged; first applicable guard controls. |
| Negative, missing or unsuccessful controls | Plan: fabricate a successful request after a failing guard or permit an unauthorized inserted guard. |
| Included | Required boundary in the proposed coverage register. |
| Excluded on authority | No authority exclusion recorded for this boundary. |
| Unresolved | Fixed-bound permission for inserted guard failure; host wire still open. |
| NOT RUN | Joined execution and whole-slice comparison. |
| J · judgment | No independent joined judgment receipt supplied. |
| E · execution | No joined outside-event capture bound. |
| X · actual-build comparison | NOT RUN. |
| Sources | PLAN:L52–76 · PLAN-REVIEW · reference semantics and judgments · BASEPLAN · dependencies · P6:P1/P6 |

<a id="join-request-outcome"></a>

### JOIN.request-outcome · Ownership / manifests → request, reply and comparisons

**Open composition boundary.** Caller-held use-once value while helper awaits reply; bind manifest, continuation, cause and outcome.

| P6 field | Disposition and evidence |
|---|---|
| Governing edition / descriptor | DES and FORM R7.1 as pinned; PLAN and adopted P6. A composite descriptor and build identity must be supplied at execution. |
| Prerequisites | B14/15, B16–18 then B19/20; eventually B21. Resolved source evidence, host and identity required. |
| Intended producer and observer | Reference execution and comparison in the same scope; track actual acts, returned values, holdings and published prefix. |
| Actual producer and observer | No joined producer/observer capture is bound for this row. |
| Case classes | Caller-held use-once value while helper awaits reply; bind manifest, continuation, cause and outcome. |
| First separating case | Damage the first emitted byte, then wait. Compare with a run that merely stopped before the distinguishing byte. |
| Nominated evidence owner | Proposed B17–20 leads and independent reference/host observers. |
| Positive controls | Plan: valid reply consumes the continuation once; correct held value survives refusal. |
| Negative, missing or unsuccessful controls | Plan: accept duplicate resume or erase an established mismatch on a later wait. |
| Included | Required boundary in the proposed coverage register. |
| Excluded on authority | No authority exclusion recorded for this boundary. |
| Unresolved | Reply tariff, actual host, ownership interface and production observation. |
| NOT RUN | Joined execution and whole-slice comparison. |
| J · judgment | No independent joined judgment receipt supplied. |
| E · execution | No joined outside-event capture bound. |
| X · actual-build comparison | NOT RUN. |
| Sources | PLAN:L52–76 · PLAN-REVIEW · reference semantics and judgments · BASEPLAN · dependencies · P6:P1/P6 |

<a id="change-funding"></a>

### CHANGE.funding · Shared work, holds, commit and projection

**Conditional reopening.** Changed work-row, exact-construction basis, scope order, hold release or observer purchase can change a prior record.

| P6 field | Disposition and evidence |
|---|---|
| Governing edition / descriptor | DES and FORM R7.1 as pinned; PLAN and adopted P6. A composite descriptor and build identity must be supplied at execution. |
| Prerequisites | Add/Sub/B1/B2/B9/B10, plus any B3–20 subject importing this clause. |
| Intended producer and observer | Old and new bound subjects/observers compared independently; list all still-open downstream consumers. |
| Actual producer and observer | Current baseline receipts are listed at the affected rows; no future changed-subject run claimed. |
| Case classes | Changed work-row, exact-construction basis, scope order, hold release or observer purchase can change a prior record. |
| First separating case | Separate cumulative committed pair from latest debit, grant from settled remainder, and public axis from private deficit; compare both old and new editions. |
| Nominated evidence owner | Proposed: Claude A keeps the reverse consumer index and install queue; owning author and independent reviewer check affected bytes. |
| Positive controls | Required on change: rerun the affected separator and capture on the new bytes. |
| Negative, missing or unsuccessful controls | Do not carry a pass to a changed governing rule. Retain an established mismatch, STOP or CAPPED result against its original subject. |
| Included | Standing dependency check. |
| Excluded on authority | No authority exclusion recorded for this boundary. |
| Unresolved | Which rows reopen depends on exact changed bytes and their consumers. |
| NOT RUN | Changed-subject replay until triggered. |
| J · judgment | No independent joined judgment receipt supplied. |
| E · execution | No joined outside-event capture bound. |
| X · actual-build comparison | NOT RUN. |
| Sources | IMPORTS; GAPS; PLAN · Baseline Sub debt |

<a id="change-origin"></a>

### CHANGE.origin · Shared emitter, accessor, decoder or capture

**Conditional reopening.** Identical projected bytes can hide an unauthorized read or missing witness.

| P6 field | Disposition and evidence |
|---|---|
| Governing edition / descriptor | DES and FORM R7.1 as pinned; PLAN and adopted P6. A composite descriptor and build identity must be supplied at execution. |
| Prerequisites | Every E row using that version of code, representation, start, schedule, decoder or capture; compositional and X consumers. |
| Intended producer and observer | Old and new bound subjects/observers compared independently; list all still-open downstream consumers. |
| Actual producer and observer | Current baseline receipts are listed at the affected rows; no future changed-subject run claimed. |
| Case classes | Identical projected bytes can hide an unauthorized read or missing witness. |
| First separating case | Use a same-route funded positive with a header-only zero case, byte parity against the same subject, corrupted and withheld evidence. Shared zero must be attributable or marked inconclusive. |
| Nominated evidence owner | Proposed: Claude A keeps the reverse consumer index and install queue; owning author and independent reviewer check affected bytes. |
| Positive controls | Required on change: rerun the affected separator and capture on the new bytes. |
| Negative, missing or unsuccessful controls | Do not carry a pass to a changed governing rule. Retain an established mismatch, STOP or CAPPED result against its original subject. |
| Included | Standing dependency check. |
| Excluded on authority | No authority exclusion recorded for this boundary. |
| Unresolved | Which rows reopen depends on exact changed bytes and their consumers. |
| NOT RUN | Changed-subject replay until triggered. |
| J · judgment | No independent joined judgment receipt supplied. |
| E · execution | No joined outside-event capture bound. |
| X · actual-build comparison | NOT RUN. |
| Sources | READ-CONTROL · Obligation / Run and decision; P6:P5 |

<a id="change-identity"></a>

### CHANGE.identity · Resolution, store, locks and stage dependencies

**Conditional reopening.** Identity, scope, admission or tool revision changes referenced nodes/bindings or lock behavior.

| P6 field | Disposition and evidence |
|---|---|
| Governing edition / descriptor | DES and FORM R7.1 as pinned; PLAN and adopted P6. A composite descriptor and build identity must be supplied at execution. |
| Prerequisites | B2/3/4/6/13–21 and any row that used the changed input. Reindex at dispatch and before installation. |
| Intended producer and observer | Old and new bound subjects/observers compared independently; list all still-open downstream consumers. |
| Actual producer and observer | Current baseline receipts are listed at the affected rows; no future changed-subject run claimed. |
| Case classes | Identity, scope, admission or tool revision changes referenced nodes/bindings or lock behavior. |
| First separating case | Hold only dependent rows, check exact changed imports, meaning and standing; index-only changes may leave a historical calculation applicable on its original inputs. |
| Nominated evidence owner | Proposed: Claude A keeps the reverse consumer index and install queue; owning author and independent reviewer check affected bytes. |
| Positive controls | Required on change: rerun the affected separator and capture on the new bytes. |
| Negative, missing or unsuccessful controls | Do not carry a pass to a changed governing rule. Retain an established mismatch, STOP or CAPPED result against its original subject. |
| Included | Standing dependency check. |
| Excluded on authority | No authority exclusion recorded for this boundary. |
| Unresolved | Which rows reopen depends on exact changed bytes and their consumers. |
| NOT RUN | Changed-subject replay until triggered. |
| J · judgment | No independent joined judgment receipt supplied. |
| E · execution | No joined outside-event capture bound. |
| X · actual-build comparison | NOT RUN. |
| Sources | P6:P3; DES §§2,11; PLAN · Stops across batches |

<a id="b21-replay"></a>

### B21.replay · Execution-record and replay judgment

**Open release obligation.** Same site visited twice versus two sites with equal values. Keep prefix, schedule, descriptor and sampled balances.

| P6 field | Disposition and evidence |
|---|---|
| Governing edition / descriptor | DES and FORM R7.1 as pinned; PLAN and adopted P6. A composite descriptor and build identity must be supplied at execution. |
| Prerequisites | All participating local rows plus semantic and operational locks, receipts and immutable start. |
| Intended producer and observer | Independent replay checker for bound source records; projected result and private records under the same indices. |
| Actual producer and observer | No joined producer/observer capture is bound for this row. |
| Case classes | Same site visited twice versus two sites with equal values. Keep prefix, schedule, descriptor and sampled balances. |
| First separating case | Replay the two visits with their order reversed while keeping their result values. |
| Nominated evidence owner | Proposed D for judgment; independent record decoder Q. |
| Positive controls | Plan: recover the first unpaid event, scope and visible outcome. |
| Negative, missing or unsuccessful controls | Plan: remove an event but retain its projection; replay with a changed lock or grant. |
| Included | Required boundary in the proposed coverage register. |
| Excluded on authority | No authority exclusion recorded for this boundary. |
| Unresolved | Receipt/record purchase for each export; subset completeness. |
| NOT RUN | Joined execution and whole-slice comparison. |
| J · judgment | No independent joined judgment receipt supplied. |
| E · execution | No joined outside-event capture bound. |
| X · actual-build comparison | NOT RUN. |
| Sources | DES:D2188–2196, D2203–2223 · P6:L23–27 · PLAN:L76 · BASEPLAN:L36–49 |

<a id="b21-x1"></a>

### B21.x1 · Finish check 1 · independent evaluator agreement

**Open release obligation.** Both genuine evaluator builds execute the same generated terms and inputs.

| P6 field | Disposition and evidence |
|---|---|
| Governing edition / descriptor | DES and FORM R7.1 as pinned; PLAN and adopted P6. A composite descriptor and build identity must be supplied at execution. |
| Prerequisites | Resolved store; scoped fixed bound; two independently built evaluators and the reviewed generator/domain. Bind implementation, binary, options, grants, schedule and logical cache. |
| Intended producer and observer | Two real independent producers at aligned start and named observer; compare records including private obligations where claimed. |
| Actual producer and observer | No joined producer/observer capture is bound for this row. |
| Case classes | Both genuine evaluator builds execute the same generated terms and inputs. |
| First separating case | Same printed return but wrong first unpaid occurrence or differing committed prefix. |
| Nominated evidence owner | Proposed: Claude A assigns distinct implementation owners; G compares; Q checks capture identities. Owner authorizes actual build phase. |
| Positive controls | Plan: independently observed agreement across the declared eligible corpus and benign controls. |
| Negative, missing or unsuccessful controls | Plan: change one result/first-unpaid occurrence; preserve mismatches even if the run later waits. |
| Included | Required boundary in the proposed coverage register. |
| Excluded on authority | No authority exclusion recorded for this boundary. |
| Unresolved | Neither pair of real evaluator identities nor generated-run coverage bar is supplied. |
| NOT RUN | Joined execution and whole-slice comparison. |
| J · judgment | No independent joined judgment receipt supplied. |
| E · execution | No joined outside-event capture bound. |
| X · actual-build comparison | NOT RUN. |
| Sources | DES:D2188–2196, D2203–2223 · P6:L23–27 · PLAN:L76 · BASEPLAN:L36–49 |

<a id="b21-x2"></a>

### B21.x2 · Finish check 2 · compiled versus reference

**Open release obligation.** Real generated machine acts and watches must support the comparison, including first output and use/holdings.

| P6 field | Disposition and evidence |
|---|---|
| Governing edition / descriptor | DES and FORM R7.1 as pinned; PLAN and adopted P6. A composite descriptor and build identity must be supplied at execution. |
| Prerequisites | Five stages and both manifest checks/lock parts; checked low-level default boxed/reference-counted ahead-of-time path; named reader, lowering, backend, target decoder, fixed host and real watch origin. |
| Intended producer and observer | One qualified reference producer and actual compiled/host producer; capture each observed machine act separately from watch reports. |
| Actual producer and observer | No joined producer/observer capture is bound for this row. |
| Case classes | Real generated machine acts and watches must support the comparison, including first output and use/holdings. |
| First separating case | Proposed first case. Drop one finish in the lowering while preserving the reference requests and return. Check actual acts independently, then damage the watch on a correct lowering. A change to the first output byte remains a visible mismatch control. |
| Nominated evidence owner | Proposed: compiler/writer lane for build, runtime/host lane for origin, separate trace and decoder reviewers; owner for phase authority. |
| Positive controls | Plan: correct compiled and reference runs agree, with justified cause/prefix at stops. |
| Negative, missing or unsuccessful controls | Required by DES D1254, NOT RUN: drop a value or consume it twice while keeping the requests and return unchanged. P6 L25 also requires a damaged watch with independent observation of actual acts. Proposed in DES D1291–1293, NOT RUN: swap production order, change holdings on failure, perform two acts but report one, omit a real report, or report a phantom act. Bind the actual acts and check each control against its expected discrepancy. |
| Included | Required boundary in the proposed coverage register. |
| Excluded on authority | No authority exclusion recorded for this boundary. |
| Unresolved | Genuine machine/watch/host binding, actual compiler path and authorized builds outstanding. |
| NOT RUN | Joined execution and whole-slice comparison. |
| J · judgment | No independent joined judgment receipt supplied. |
| E · execution | No joined outside-event capture bound. |
| X · actual-build comparison | NOT RUN. |
| Sources | DES:D2188–2196, D2203–2223 · P6:L23–27 · PLAN:L76 · BASEPLAN:L36–49 |

<a id="b21-x3"></a>

### B21.x3 · Finish check 3 · narrower use-once check

**Open release obligation.** For each generated accepted term/input, compare the source judgment with per-value dynamic consumption, transfer and handoff.

| P6 field | Disposition and evidence |
|---|---|
| Governing edition / descriptor | DES and FORM R7.1 as pinned; PLAN and adopted P6. A composite descriptor and build identity must be supplied at execution. |
| Prerequisites | B17 reference activation and B18 store; real use-once kernel program, reference step and corpus with known positive, misuse and unsupported-right controls. |
| Intended producer and observer | Source check plus actual reference counts per maker/visit/logical activation; return handoff, other exits’ holdings and uses tracked separately. |
| Actual producer and observer | No joined producer/observer capture is bound for this row. |
| Case classes | For each generated accepted term/input, compare the source judgment with per-value dynamic consumption, transfer and handoff. |
| First separating case | Compare pass(x)=x to forgetting x. A refusal on a deliberately unsupported but dynamically right term is recorded distinctly. |
| Nominated evidence owner | Proposed: use-once kernel owner, independent reference-run owner and Q for per-value trace; owner approves phase. |
| Positive controls | Plan: positives within the narrower rule must be accepted; accepted runs maintain per-value uses and valid handoff. |
| Negative, missing or unsuccessful controls | Plan: actual misuse refused; an accepted double consumption falsifies the check. Count correct rejected terms; refusing everything fails the positive controls. |
| Included | Required boundary in the proposed coverage register. |
| Excluded on authority | No authority exclusion recorded for this boundary. |
| Unresolved | Qualified source checker, complete per-value reference evidence and decisions about corpus/remainder. |
| NOT RUN | Joined execution and whole-slice comparison. |
| J · judgment | No independent joined judgment receipt supplied. |
| E · execution | No joined outside-event capture bound. |
| X · actual-build comparison | NOT RUN. |
| Sources | DES:D2188–2196, D2203–2223 · P6:L23–27 · PLAN:L76 · BASEPLAN:L36–49 |

<a id="b21-x4"></a>

### B21.x4 · Finish check 4 · root manifest names the actual tools

**Open release obligation.** Both identity and dependency checks must resolve the named text reader, lowering and backend.

| P6 field | Disposition and evidence |
|---|---|
| Governing edition / descriptor | DES and FORM R7.1 as pinned; PLAN and adopted P6. A composite descriptor and build identity must be supplied at execution. |
| Prerequisites | Resolved terms/theories/rules/store; manifest-with-uses kernel; five stage records, meaning and artifact checks, semantic and operational lock parts. |
| Intended producer and observer | Actual root manifest and checked tool identities; verify provenance through read → mean → manifest → represent → emit and replay. |
| Actual producer and observer | No joined producer/observer capture is bound for this row. |
| Case classes | Both identity and dependency checks must resolve the named text reader, lowering and backend. |
| First separating case | Substitute a same-named reader or lowering with a different dependency while retaining printed output. |
| Nominated evidence owner | Proposed: store and manifest owner with build/toolchain owner; independent manifest/replay verifier. |
| Positive controls | Plan: original root names all three and both checks/locks reconstruct actual inputs. |
| Negative, missing or unsuccessful controls | Plan: reject missing or substituted dependency and artifact-only dependency omitted from the build manifest. |
| Included | Required boundary in the proposed coverage register. |
| Excluded on authority | No authority exclusion recorded for this boundary. |
| Unresolved | Named releases and exact stage/lock receipts not supplied. |
| NOT RUN | Joined execution and whole-slice comparison. |
| J · judgment | No independent joined judgment receipt supplied. |
| E · execution | No joined outside-event capture bound. |
| X · actual-build comparison | NOT RUN. |
| Sources | DES:D2188–2196, D2203–2223 · P6:L23–27 · PLAN:L76 · BASEPLAN:L36–49 |

<a id="b21-corpus"></a>

### B21.corpus · Corpus, incomplete remainder and owner decision

**Open release obligation.** Report generated, admitted, refused, compared, mismatched and incomplete cases with causes, per subject, edge and join.

| P6 field | Disposition and evidence |
|---|---|
| Governing edition / descriptor | DES and FORM R7.1 as pinned; PLAN and adopted P6. A composite descriptor and build identity must be supplied at execution. |
| Prerequisites | Pin generator, seed, grammar/domain, input and schedule space and size bounds before interpretation. Include held byte rows and every uncovered class or subset exclusion. |
| Intended producer and observer | Each genuine producer above. Keep corpus bookkeeping separate from control runs and per-outcome observations. |
| Actual producer and observer | No joined producer/observer capture is bound for this row. |
| Case classes | Report generated, admitted, refused, compared, mismatched and incomplete cases with causes, per subject, edge and join. |
| First separating case | A later wait cannot undo an earlier mismatch. A deliberate faulty lowering is a control with an expected rejection. |
| Nominated evidence owner | Proposed: test-data lead B, G comparison, Q control verifier; owner sets the quantitative bar and acceptable incomplete remainder. |
| Positive controls | Plan: justified positive controls and enumerated coverage, independent of implementation selection. |
| Negative, missing or unsuccessful controls | Plan: expose a seeded fault; retain missing/incomplete cases and their reasons. A reached search bound is CAPPED. |
| Included | Required boundary in the proposed coverage register. |
| Excluded on authority | No authority exclusion recorded for this boundary. |
| Unresolved | Threshold, cost of further exploration, uncovered cases and tolerated incomplete remainder go to the owner. |
| NOT RUN | Joined execution and whole-slice comparison. |
| J · judgment | No independent joined judgment receipt supplied. |
| E · execution | No joined outside-event capture bound. |
| X · actual-build comparison | NOT RUN. |
| Sources | DES:D2188–2196, D2203–2223 · P6:L23–27 · PLAN:L76 · BASEPLAN:L36–49 |

## Actual-build prerequisites

**PROPOSED appointments · X NOT RUN.** The bound inputs contain no complete actual-build qualification packet. Each owner below must provide the stated identity and evidence for the claimed scope. Confirm build/phase authority before execution. A number in the last column identifies a finish check in DESIGN §19.2, not a completed result.

| Missing receipt | Nominated owner | Required evidence | Finish check |
|---|---|---|---|
| Two actual independent evaluator builds | Separate evaluator implementation owners, assigned by Claude A | Named source, executable, toolchain, configuration, independence and generated-run captures on the same scoped inputs. OCaml was chosen for the next increment; its host choice supplies no second build. | X1 |
| Resolved terms, theories and rules; content-addressed store | Store and resolution lead | Pin identities, dependencies, validated inputs, fixed bound and store revision. Equal display text is insufficient. | X1–X4 |
| Manifest computer with uses | Manifest/kernel owner | Executable Loom program, input store and separate manifest/uses outputs with provenance. | X4 |
| Narrower use-once checker | Use-once kernel owner | Bound program and reference per-value accounting, including transfers and exits. The reviewed sketch is historical. | X3 |
| Reference step/run and recorded state | Reference kernel owner | Bound reference program, state, inputs, schedule and authentic step captures. A local arithmetic model cannot supply the entire program. | X1–X3 |
| First obligation generator | Admission/kernel owner | Bound program, each application’s membership obligation and resolved premises. Separate generation from discharge. | X1, X4 |
| Read, Mean, Manifest, Represent and Emit | Compiler-stage owners | Five actual stage records joined on the same program and edition, including reader queries/answers and resolved identities. | X2, X4 |
| Two manifest checks; semantic and operational lock parts | Manifest and replay owners | Check meaning and uses, then artifact-only dependencies; bind L_s and L_o and replay without a new search. | X2, X4 |
| Checked low-level, uniform boxed/reference-counted plain AOT path | Compiler and backend owners | Bind checked representation, low-level form, lowering, machine bytes, target decoder and tool identities. Generated C is the route to qualify for the first demo; it does not itself qualify a backend. | X2, X4 |
| Scoped host, machine acts and independent watches | Runtime/host and independent diagnostic owners | Pin host permissions, requests/replies, machine decoder, real watch origin, per-activation uses and stop evidence. Require wrong-lowering and damaged-watch controls. | X2, X3 |
| Generated corpus, controls, threshold and remainder | Generator/data lead and independent reviewers; owner decides threshold and incomplete remainder | Pin generator, seed, grammar/domain/size, selections and coverage across subjects/edges/joins. Report generated, admitted, refused, compared, mismatched and incomplete with causes, first discrepancy and extension cost. | X1–X3 |

## Historical receipts and changes

**Add and Sub editions.** IMPORTS identifies historical DESIGN `e3536eba6a89fbd8296b1272212d043616e4fa567dbb18bec08dfb4081be9049` for the original Add run and Sub paper derivations. DES governs the refreshed account wording and this snapshot. A controlled stop in Add 21 distinguishes committed cumulative debit, last committed debit, event debit, held credit and settled remainder. Re-derive effects before moving a receipt across a changed edition. SUB-VERDICT records the historical paper comparison on the fixed starts. The separate outside execution is recorded under BASE.sub. Source: IMPORTS L5, PLAN-REVIEW, SUB-VERDICT and GAPS.
**B9/B10.** The source pages for F’s R1 run were R7. The installed pages carry editorial and control links on the checked-out edition. The bound model producer is `e0c4efe153c8cc45bc7e4c97085792e0525fdd7ad66d5e53e06d740116216674` and the capture is `57bd1af103259f3590ae080c40f1946281854ca335d102a6371d4f7402e5c742`. The ledger separates 51 starts from 102 observer offers, 98 reached witnesses and 4 pre-entry reports. The earlier row 07 stopped on public allowance-axis and private K-1 cleanup differences. R7 clarified these; G7 and Q8 clear the named rerun. Amount visit order remains open. The source evidence for low-to-high and high-to-low visits and the scope of physical diagnostics is in GAPS, RULING and Q8.
**Historical limits.** EV-114/115’s old scalar charge is a negative control for the paired profile. Historical RUN1 C01–C16, REC-010 C07–C09 and the 12 S-case execution statuses remain proposed or NOT RUN as GAPS records. Prior paper agreements, the language bake-off and earlier partial worksheets have no fresh Sub emitter receipt. A known mismatch remains actionable when a later event waits. Preserve any stopped, capped or failed check with the first differing field, last completed selection, bound and source edition. Missing evidence does not establish exclusion.
**Update on change.** Maintain the reverse dependency from governing clause, descriptor, start/observer, representation, producer, capture, projection and decoder to each consuming row and join. Keep a single installation queue with destination sets. At dispatch and before installation check overlaps, hash-bound preimages, changed passages, standing and consumers. Preserve the historical result on its own bytes. Reopen the affected downstream check on fresh bytes. A navigation-only edit can be disposed of by exact comparison.
**Sub outside closure.** G-COMPARE, Q-SUB-DECODE and Q-SUB-PARITY clear the fixed outside execution on SUB-CAPTURE. Keep the earlier interpreter relocation parity failure as recorded in Q-SUB-DECODE. The actual-build obligations, untested edges and corpus decision remain open. See [Sub execution](#base-sub).
**Release decision.** Report a supported subset with its cases, explicit exclusions, unresolved premises and NOT RUN items. Give the owner the uncovered subjects, edges and joins, the cost of extending them and the incomplete remainder. No numerical threshold has been chosen for the generated corpus. An isolated passing example, a complete worksheet or the count of installed batches does not close B21.

## Source editions

Locators in each row use the identifiers below and the named lines, sections or cases of that exact edition. Paths begin at the repository or the local reviews directory. The earlier DESIGN identity is transcribed from the verified import register. Sealed historical evidence is distinct from the current checkout.

| Source | Bound file | SHA-256 |
|---|---|---|
| POL | repo/AGENTS.md | `a0d8c4a6765b3b673c364495f195d5fe41ba5c109f29a1873d1de0d983bab7bd` |
| DES | repo/docs/design/DESIGN.md | `6439d9cfb70cfb02457ba06a90cfea999b7535bf9ae063cd131bd18c2fa8870a` |
| FORM | reviews/2026-11-25-CODEX-FRESH-FORMAL-R7-1/FORMAL-R7.1.md | `e35a4dcba94535868ff3d0a3d6176dc34b748a1cb8cf65efd73502cc1544bf0a` |
| FORM-SEAL | reviews/2026-11-25-CODEX-FRESH-FORMAL-R7-1/OUTPUT_BINDINGS.json | `c4a0d1b879eb5577a62fb0549a97090ec7dad6c34b355fbcd6736ab60742f281` |
| STARTS | reviews/2026-11-27-CODEX-D-EVAL-SUB-WIDTH/SUB-STARTS.md | `f4b6e6ec40f7596744d8a5e4cc5f5cba45efe818d526b6bf701a2c03d882b653` |
| VECTORS | reviews/2026-11-27-CODEX-S-EVAL-SUB-VECTORS/SUB-VECTORS.md | `8ec0f4d374b5dff8f995cc401a1abdbbb56fd9e2e38e4beb7f5acbe8bb0c22d6` |
| SUB-VERDICT | reviews/2026-11-27-CODEX-B-EVAL-SUB-DISPOSITION/SUB-VERDICT.md | `40147c2d4fd222168c68371961dcbd07d95e3f5355d9f3692e59ef9f73c75941` |
| PLAN-SEAL | reviews/2026-11-27-CODEX-FRESH-SLICE1-PLAN-REVIEW/OUTPUT_BINDINGS.json | `2f6f384e8ff1cd8a6d70d89d11a8972b8c64021ae42c96b44328143fadda5d1d` |
| PLAN-REVIEW | reviews/2026-11-27-CODEX-FRESH-SLICE1-PLAN-REVIEW/REVIEW.md | `effde0a35e2793a8a602fd08d66b6ba8ff1a247814efb2f0d111dac97674258d` |
| PLAN | reviews/2026-11-27-CODEX-FRESH-SLICE1-PLAN-REVIEW/AMENDED-PLAN.md | `492379dc26a779ebd04319203283e8e927bef00dcb6066b9feda35c959023275` |
| PLAN-INPUTS | reviews/2026-11-27-CODEX-FRESH-SLICE1-PLAN-REVIEW/INPUT_BINDINGS.json | `df4fb940760d26c8c56a18b334b93e711c71e88c9fe811accc300e9af95d69c8` |
| START-AUTH | reviews/_relay/inputs/owner-record-2026-11-28-start-b3-b21-sub-debt-web-round-later.json | `0c73d5f3f33e7b6baabe2aa1b6cf22b64ebff40aef834798483832aa6651fa80` |
| OWNER-LINE | reviews/_relay/inputs/owner-lines/owner-record-2026-11-28-start-b3-b21-sub-debt-web-round-later.jsonl | `ea547dc1117477418a634dd388e349098b86355882f4fc30b4d9a6bd8eea6e77` |
| ADOPTION-AUTH | reviews/_relay/inputs/owner-record-2026-11-27-adopt-logi-p1-p6-and-b9-b10-price-route.json | `36bc9e25e4058cac5845da8a51d379ec1d216d8fd83aed116a5dc21f1028add6` |
| ADOPTED | reviews/2026-11-27-CLAUDE-A-SLICE1-PLAN-AMENDMENT-P1-P6/ADOPTED.md | `bb09c702a2a2e440284ccbe579011bded8c2598f143f05741c290f1173a24879` |
| P6 | reviews/2026-11-27-CODEX-Z-SLICE1-PLAN-REVIEW/PROPOSED-CHANGES.md | `ae1cc8b24836f23baa084de263ed22c5005ff2074e82075bd7183728a1785027` |
| ADD | repo/docs/spec/evaluator/ADD.md | `6320f0b52fc5245b6a2a37b40f37c29fa92e6eefcb509fc2b1f8f71658c7f39f` |
| SUB | repo/docs/spec/evaluator/SUB.md | `adda5da5f052415df843a55543db98237f0348593233e5d24395a7e62af386b4` |
| MUL | repo/docs/spec/evaluator/MUL.md | `d63b6dbca474c66ef26eecee0d4793fad84f61abb213a6e5d9713d27b24e6310` |
| KIND | repo/docs/spec/evaluator/WRONG-KIND.md | `27a08bebf699fe6966357b5d1067e45190250bc7bc56186bdc740b4aadff7d84` |
| ENTRY | repo/docs/spec/evaluator/ENTRY.md | `606cff106bf4265f9e785f853a818e0e9a2a36627f3cd8ca44f39a4bf09e5c87` |
| LITERAL | repo/docs/spec/evaluator/LITERAL.md | `c59d43b93c3dc1a7c320017fa29819783849c5bef7d3f75d43154584bcab891e` |
| LOCAL | repo/docs/spec/evaluator/LOCAL.md | `7251177581b062b1c363a0375a76627322e5ad2b3b8af348e0db780719d350b5` |
| IMPORTS | repo/docs/spec/evaluator/IMPORTS.md | `c09789dcf9102ad12ca67924d2f3472599dcd40c61a060bc49bfecc5975ee120` |
| GAPS | repo/docs/spec/evaluator/COVERAGE-GAPS.md | `bc66a7c907e1019e63ef5a4b70ac4b564c46f0d0f36306cc42553841a02a64bd` |
| READ-CONTROL | repo/docs/spec/evaluator/BACKING-READ-CONTROL.md | `b5a1c9c511ffc06975b32729a48d5cb83b99fbdbcb7b5a787a8b719deca8c481` |
| B2-CASES | repo/docs/spec/evaluator/CASES-ENTRY-READ.md | `b699705cb2803d9efd169dfa3bfe25358fa341641b4f3f6a07d6075c774d8f8b` |
| PATCH-SEAL | reviews/2026-11-28-CODEX-D-B9-B10-SPEC-PATCH/OUTPUT_BINDINGS.json | `7340440982b58e49942f2a9bebd8f0e14929192c509dd1f01f6c4a2cd08b4dce` |
| LEDGER | reviews/2026-11-28-CODEX-D-B9-B10-SPEC-PATCH/LEDGER.json | `737a95b77d0b34edc9d232408730867bc77e1832b7540e16eb8cf551d16ecec5` |
| BASEPLAN | reviews/2026-11-27-CODEX-D-SLICE1-EVENT-PLAN/PLAN.md | `0bf8af1a2f95a98bd62d7a7f884db964311ec0631a2aa682751981ddbd4c420f` |
| SH | repo/docs/spec/evaluator/SHIFT.md | `a0be02fa86786614b2497747b0822e79831d9264e7b5f37dbe62b74fe9ff87da` |
| BIT | repo/docs/spec/evaluator/BITWISE.md | `b26f2ae7f003538266f231cc205b304a3cf4e3e4cbb062d54dd2876f7bb2b201` |
| B910-CASES | repo/docs/spec/evaluator/CASES-SHIFT-BITWISE.md | `6b7d8c2c2a40368fbf0839f4c7f023b9374a8bc6b24bf8e610ac5efa3c58aa15` |
| ADD-CASES | repo/docs/spec/evaluator/CASES-ADD.md | `179989203d68b11c2f99cda9aabff31975cdd9a16b18f24aba50e583b1a65daf` |
| B1-CASES | repo/docs/spec/evaluator/CASES-MUL-KIND.md | `2f285b813bd6fc8cbd71c5b5ab0ef309791f3b8ac8d8756c49ea01ee181cfae7` |
| PATCH-INPUTS | reviews/2026-11-28-CODEX-D-B9-B10-SPEC-PATCH/INPUT_BINDINGS.json | `1cb6813f958789d943d1a4bad41940b86e0d076375f043c837d9149313d7fb6e` |
| RULING | reviews/2026-11-28-CLAUDE-SPEC3-B9-B10-ROW07-RULING/RULING.md | `300c5530ffaac993404c6705685aebea93bc594bdceceb07c712e0d6d22765a5` |
| G7 | reviews/2026-11-28-CODEX-G-B9-B10-TRACE-COMPARE-R1/COMPARE.md | `083fe9cbb19de40cec67ccd9e0ec5fa417c5f4a00b9a434267859a528e2d2b4c` |
| Q8 | reviews/2026-11-28-CODEX-Q-B9-B10-WITNESS-CHECK-R1/VERDICT.md | `d74bca5e4c5c17d62a6d98c8b4703bd467e499663381b3eea7bbc5e86480f64f` |
| ADD-HIST | Earlier DESIGN edition, identified in IMPORTS L5 and PLAN-INPUTS.superseded_design_sha256 (historical identity only) | `e3536eba6a89fbd8296b1272212d043616e4fa567dbb18bec08dfb4081be9049` |
| Q8-CHECKS | reviews/2026-11-28-CODEX-Q-B9-B10-WITNESS-CHECK-R1/CHECKS.txt | `ccc9c59fca286f03c7a87aed79bfeb45c679b016f82708c0cd924af367cd2043` |
| R3-SEAL | reviews/2026-11-28-CLAUDE-A-B3-RULES-R3-APPLIED/OUTPUT_BINDINGS.json | `ac6bc31b902d9276bf18ff657bdcfdab6ba2d4ebb234f25c059eef3d02dcaa4a` |
| B3-STARTS | reviews/2026-11-28-CLAUDE-A-B3-RULES-R3-APPLIED/STARTS.md | `f79ea4e39d990b37ac07392cdf2358d5fd93037ee366cb855e852da5633b9dec` |
| B3-PRICE | reviews/_relay/inputs/owner-record-2026-11-28-call-price-a-plus-check.json | `5a309021ea37f0eff1c622ab43cbb1bdb3916717f77d9afe90fba84decace25c` |
| B3-PRICE-LINE | reviews/_relay/inputs/owner-lines/owner-record-2026-11-28-call-price-a-plus-check.jsonl | `8f2f9ac0ec194970556450ee0303ed55d8ba2851147caab4ea8fefd6ffc47613` |
| B3-SOURCE | reviews/2026-11-28-CODEX-G-B3-SOURCE-RECHECK/SOURCE.md | `095f6ad500dc365d650912a7e30a701b35ff4b3e2988759fe8a74647652695cb` |
| B3-PACKET | reviews/2026-11-28-CODEX-D-B3-PACKET-RECHECK/CLEARANCE.md | `3571c4452a5c81a2fc350e54c977c311920b6e62d44abadbd0543ea4a7d0eb53` |
| B3-ROW07 | reviews/2026-11-28-CODEX-D-B3-VECTOR-COMPARE/COMPARE.md | `417d68db7b4cc41cf92a8c6fba5e4efa62b0cd6bce5f15b11c73009445d0e894` |
| MATH2-CALL | reviews/2026-11-28-CLAUDE-MATH2-CALL-PREPAYMENT-PROOF/PROOF.md | `12ab36682e2e909b1aaeef751da093ef58eafff73ad0ffc01aa63ecf33a975a2` |
| Q-CALL | reviews/2026-11-28-CODEX-Q-CALL-PREPAYMENT-PROOF-REVIEW/REVIEW.md | `0415c275aae3258bc37d4e05adaf4ca83cb834c15580ca21b56f1a84e672f761` |
| SUB-PRELAUNCH | reviews/2026-11-28-CODEX-C-SUB-PRELAUNCH-RECHECK/PRELAUNCH.md | `bf91e3b1ab5fa96d20f7f86a504efba65f4db74244db5082594d773cf8a3acc8` |
| SUB-LAUNCH | reviews/2026-11-28-CLAUDE-A-SUB-EMITTER-LAUNCH-RECORD-R2/HANDOFF.md | `f8ebba2dbb984ec1559e644262e2ea0e5d8268afd7c0a8451e1bdd4c9fa6c62b` |
| SUB-PRODUCER | reviews/2026-11-28-CODEX-FRESH-SUB-EMITTER-AUTHOR-R1/emitter.py | `aa80b24c14b6635d99e5eee530dee09ccfdc2e10233d7dc1e0c98cefcb17b421` |
| SUB-INVOCATION | reviews/2026-11-28-CODEX-FRESH-SUB-EMITTER-AUTHOR-R1/INVOCATION.json | `b9dc8b3e7d8eb8b7acf3e05a5577ea7ac5fe5ccf2c3b8af464baf067c26bce60` |
| SUB-CAPTURE | reviews/2026-11-28-CODEX-FRESH-SUB-EMITTER-CAPTURE/CAPTURE.bin | `304d88ed3604e24d18f5b5a10c247207616e77b703bea46c7d7dd453ab110ce8` |
| G-COMPARE | reviews/2026-11-28-CODEX-G-OUTSIDE-SUB-COMPARE/COMPARE.md | `a70bbe345ae79e6de8bf0978d8cf8234b6dad90bd73ba032ad1eb4bac6a7967b` |
| G-LEDGER | reviews/2026-11-28-CODEX-G-OUTSIDE-SUB-COMPARE/LEDGER.json | `9afdc4710af49cf9c5aadfaa8095b9f767972e8970d7e40f760c5f7e834c3d99` |
| Q-SUB-DECODE | reviews/2026-11-28-CODEX-Q-OUTSIDE-SUB-DECODE/DECODE.md | `714eea2d78779fc6bbb5d657825de825fac361738c999fa7ad9c1d9d8642287c` |
| Q-SUB-PARITY | reviews/2026-11-28-CODEX-Q-OUTSIDE-SUB-DECODE-R1/DECODE-R1.md | `9a567bf89f981fcce9763a12861675521dd1ce2517e211dc32acf7d92219c8a4` |
| CALL | repo/docs/spec/evaluator/CALL.md | `0995257be207611cf1ccf7055d8a6ef78ba1b3e3458a09cbdabe5995d656d15b` |
| LET | repo/docs/spec/evaluator/LET.md | `63999982d5500c5dbb32d781b421cdfc5b238e7bd2a62c99e73c3554854cd93f` |
| ARGS | repo/docs/spec/evaluator/ARGS.md | `f6ffdbcfd647fe7f2f46d65357d429bd5b2d5b25475491628ac23b77120bed28` |
| B3-CASE-INPUTS | repo/docs/spec/evaluator/CASES-CALL-LET-ARGS.md | `65bffedca9c3cc25c22f913c266e1c940306349fc49d21e60d976942f07f6e10` |
| TUPLE | repo/docs/spec/evaluator/TUPLE.md | `1b0b9e453e66f559b9a3ae3f6b10a6358933c0ec5c5ed73e1fbdb0791decfbb9` |
| CASE | repo/docs/spec/evaluator/CASE.md | `ef70d43c359e6c12f7ba2efe313efa63378cfdf9545d9defd45066caa0e0204e` |
| B4-CASE-INPUTS | repo/docs/spec/evaluator/CASES-TUPLE-CASE.md | `746959e64db795d85b1e58ad05ec2437305d1dc4bcab0a70d0696a13e3edbfc2` |
| B4-CASE-AUTH | reviews/_relay/inputs/owner-record-2026-11-28-b4-case-row-enabled.json | `b83fa8c692b4b864bf4ce6707b52b0d4f79cb885736ff66896b769e97efead48` |
| B4-CASE-LINE | reviews/_relay/inputs/owner-lines/owner-record-2026-11-28-b4-case-row-enabled.jsonl | `163f0be0c0efd9107a08305af1d8048412e0a55d67ed41d94b11c6c3830ce008` |
| B4-STARTS | reviews/2026-11-28-CLAUDE-A-B4-RULES-R2-APPLIED/STARTS.md | `07ca0ebd3de9020264ccc67c3b9d4c523da2624274ce60cd5971d15f1bf3f387` |
| B4-RULE-SEAL | reviews/2026-11-28-CLAUDE-A-B4-RULES-R2-APPLIED/OUTPUT_BINDINGS.json | `2a849727aa0624d23ca9dcff23869b67a24c733efed011570a04fa9f584532b2` |
| B4-READER-SEAL | reviews/2026-11-28-CLAUDE-A-B4-READER-R4-APPLIED/OUTPUT_BINDINGS.json | `a4a5a70fc29a8e7059b850e04a2ccdb8e2ca625375079f9a3335297f58166dc5` |
| B4-SOURCE | reviews/2026-11-28-CODEX-G-B4-SOURCE-RECHECK/SOURCE.md | `3287e219059daab17b4c70e9cb14874eaa7219c8902872df9399bb9e57405857` |
| B4-PACKET-A | reviews/2026-11-28-CODEX-A-B4-PACKET-CLEARANCE/CLEARANCE.md | `edb59ad62c2dd96c311d87641427fb5fb501c5dcddb8e84c0883702b6f91689a` |
| B4-PACKET-Q | reviews/2026-11-28-CODEX-Q-B4-PACKET-RECHECK/CLEARANCE.md | `a88fe7cec4e27d5621a99d6137365ad736a5474a7d07c90225ad2af68d68b694` |
| B4-ROW07 | reviews/2026-11-28-CODEX-D-B4-VECTOR-COMPARE/COMPARE.md | `5796c5890ff49cc10e629bd80458017c5eda0727d175f2fee85c594be3087ce0` |
| B4-ROW07-CHECKS | reviews/2026-11-28-CODEX-D-B4-VECTOR-COMPARE/CHECKS.txt | `aded61204f3ff7956941893cc00dfa1cae1ceb4f88587a9953d601bfff4b57ee` |
| B4-ROW07-HANDOFF | reviews/2026-11-28-CODEX-D-B4-VECTOR-COMPARE/HANDOFF.md | `a263ee36689b6e3fcb9f3fb43a2caea3ca38dc33f21087c485e27fdd48f64206` |
| B4-ROW07-SEAL | reviews/2026-11-28-CODEX-D-B4-VECTOR-COMPARE/OUTPUT_BINDINGS.json | `3709679ee015930e351f9ac60a54159e92773658b4d07e2588ea49644a30b279` |

### B6 · reviewed source, reader and comparison bindings

**SOURCE.** These rows bind the rule, reader, independent review, comparison and decision evidence. The fixed input page and rule pages are the reader entry points. The coordinator evidence supplies provenance and reopening conditions.

| Item | File | SHA-256 |
|---|---|---|
| Delegated program-only decision | _relay/inputs/claude-a-delegated-decision-2026-11-28-b6-g05-program-only-admission.json | `01907e79c08fadb2f6191c327e54e4b8515e874ba718a7bb56e179d8ab34c491` |
| Owner delegation | _relay/inputs/owner-record-2026-11-28-b15-test-exempt-result-check-fails-delegation.json | `e8cb241372ef2684542b4e6ec27ebe5d51f1be16d3e8e2e775f1929d069628f8` |
| Reviewed-install preapproval | _relay/inputs/owner-record-2026-11-27-restart-b1-bakeoff-batch-installs.json | `658cf2675a77f5f29a510b505ea2a03be06b700ebd1ec29c5e148b6bbe68cdb8` |
| Row 03 source seal | 2026-11-28-CLAUDE-A-B6-RULES-R2-APPLIED/OUTPUT_BINDINGS.json | `84ac74071d13ca84e043d440e061525c7a2cd1907e8fba8c72d3d58fe1e63601` |
| Row 03 source recheck | 2026-11-28-CODEX-G-B6-SOURCE-RECHECK/SOURCE.md | `8c26dff4897844eeacf06a09503663c9ec40e7fa81076ff9f5b5e7956ff37584` |
| Row 04 reader seal | 2026-11-28-CLAUDE-A-B6-READER-R4-APPLIED/OUTPUT_BINDINGS.json | `87a4f4937b77f48610f4d2dad4813d6ee764de8cc6b0c490f9e6d567d778e661` |
| Row 04 result-cue findings | 2026-11-28-CODEX-Q-B6-PACKET-CLEARANCE/CLEARANCE.md | `fb788c26016d72cdbd082b946632ede1e99fcc873d323834be7fc62fb4e68494` |
| Row 04 locator findings | 2026-11-28-CODEX-C-B6-PACKET-RECHECK/CLEARANCE.md | `fc0a4ad4d68c97042c99effa016f9c3d36cc11c7c40796b1f2f210c75ec992ee` |
| Row 04 final clearance | 2026-11-28-CODEX-B-B6-PACKET-RECHECK/CLEARANCE.md | `9b7efd9e5422f021e0f6f600c4ab1ef6fea40abf8b7128ce89248b030a026cda` |
| Row 07 comparison | 2026-11-28-CODEX-B-B6-VECTOR-COMPARE/COMPARE.md | `4cf91ac02b9532e535308763d94fc9b880f092cc2973fdf7374840c24a7b3a68` |
| Row 07 check receipt | 2026-11-28-CODEX-B-B6-VECTOR-COMPARE/CHECKS.txt | `a19a35a42da1316b7f51a235ae1d652808318691ca845f6f5cfb707e29048264` |
| B6-ANALYSIS | repo/docs/spec/evaluator/ANALYSIS.md | `69912093bf4bb85cb5a8ed0f2a87b8fed40ca45e78987e0d497f73c620c8d18a` |
| B6-CHOICE | repo/docs/spec/evaluator/CHOICE.md | `4903164c2a37ef879b95a2aa53e06665e368e954e2760d7e89630aee4bf4a42a` |
| B6-CASE-INPUTS | repo/docs/spec/evaluator/CASES-ANALYSIS-CHOICE.md | `842f63cab9719a882aabf8275e2e5b2575237d54dd523da81055570a5a401af9` |

### B16 · reviewed source, reader and comparison bindings

| Item | File | SHA-256 |
|---|---|---|
| Row 03 applied source seal | reviews/2026-11-28-CLAUDE-ARCH-B16-RULES-R4/OUTPUT_BINDINGS.json | `8729ccbfef748c6cbeff8b2e0cd71cf0af854badd7c8e08879435097cdd75f18` |
| Row 04 reader basis | reviews/2026-11-28-CODEX-B-B16-PACKET-RECHECK/reader/ADMISSION.md | `73a6b41f1542ab8273ca76cb1ef498f54ca21f5aaa5e8ae4036afad5ebc67c14` |
| Row 04 clearance | reviews/2026-11-28-CODEX-G-B16-PACKET-RECHECK-R1/CLEARANCE.md | `84aa13f47daac1612e1fcd139368b6f6bad429ed60a0bd16dc3a32fab39b895a` |
| Row 07 comparison | reviews/2026-11-28-CODEX-S-B16-VECTOR-COMPARE/COMPARE.md | `4c84096630f4bddca400f09db972edb5348fe243b6a20d340771bb1bbf9940d9` |
| Row 07 check receipt | reviews/2026-11-28-CODEX-S-B16-VECTOR-COMPARE/CHECKS.txt | `cc6958c4ddc3d01ab38c5240aacac5c611534ad6fc62bb47b4ad9fd44591ac36` |
| Row 07 comparison seal | reviews/2026-11-28-CODEX-S-B16-VECTOR-COMPARE/OUTPUT_BINDINGS.json | `38c27892f2202578c7942ea5e500f85e1a2bf9cb7a809186c1755c36acb5061f` |
| Row 04 evidence | reviews/2026-11-28-CODEX-B-B16-PACKET-RECHECK/reader/EVIDENCE.md | `efac2fdbf128adba6c9e55ddc02ccff62c50e696d84976d9d3bf276ad6498954` |
| Row 04 imports | reviews/2026-11-28-CODEX-B-B16-PACKET-RECHECK/reader/IMPORTS.md | `dd2307120b837bc44e2268c8dc64ff3e5ccde51a2cec44be6888d057fe882240` |
| Row 04 starts | reviews/2026-11-28-CODEX-B-B16-PACKET-RECHECK/reader/STARTS.md | `eb1595a2dc2649b076951bd06883ff14f6eb51459a17d901f923129c08e643da` |
| Row 04 start premises | reviews/2026-11-28-CODEX-B-B16-PACKET-RECHECK/reader/STARTS-NOTE.md | `25bc0157f49165e9a24a638b74915abdb88736809768c4c099e6d21764291980` |
| R5 key seal | reviews/2026-11-28-CLAUDE-ARCH-B16-KEY-R5/OUTPUT_BINDINGS.json | `4a2ff622199a110c5daa1ca10c5b33c8afa6fe2da6fa4ff913b0a46cc9394acc` |
| R5 corrected key | reviews/2026-11-28-CLAUDE-ARCH-B16-KEY-R5/EXPECTED.md | `f8949e58c2f404b5069b1920267771c806f59b938e79dc75e998ef28aa3d706a` |
| Owner first refusal | reviews/_relay/inputs/owner-record-2026-11-28-b16-stop-at-first-refusal.json | `3554a37ea1bd07588910593513069177debb0a54ce9e405ec77fd11896636773` |
| Owner guard and check failure permission | reviews/_relay/inputs/owner-record-2026-11-28-unmatched-pay-first-guard-failure-yes-report-free.json | `77d05935ad19970fb925548f5b47794dcf3fcea67b8d59139afa1991e6d4914f` |
| B16 ADMISSION.md | repo/docs/spec/evaluator/ADMISSION.md | `fde6e19a24a9ddb83015c37b31e55c8e7fc4f4a87476e6f31d59293ba072ff36` |
| B16 EVIDENCE.md | repo/docs/spec/evaluator/EVIDENCE.md | `cda92c9b2148931275b8a518d177e360b2534978bc92ec99c51ec89bfe1bc2d6` |
| B16 CASES-ADMISSION.md | repo/docs/spec/evaluator/CASES-ADMISSION.md | `f0da7f1363df9b82ed2b5fd679e17f3d058a70e5c083d6f92109174d639e63a0` |

### B14 · reviewed source, reader and comparison bindings

| Item | File | SHA-256 |
|---|---|---|
| Row 03 applied source seal | reviews/2026-11-28-CLAUDE-A-B14-RULES-R2-APPLIED/OUTPUT_BINDINGS.json | `226fd402b2d1073e88617a94218eca813b87d98c1ad949a7c99a50c45057be44` |
| Row 04 reader basis | reviews/2026-11-28-CODEX-C-B14-PACKET-RECHECK/OUTPUT_BINDINGS.json | `ea62df4685b20c0b26936d0099c753e4962d97f89a1f98e164ed1f96639bb18e` |
| Row 04 clearance | reviews/2026-11-28-CODEX-G-B14-PACKET-RECHECK-R1/CLEARANCE.md | `e37c243842adf1a29a11c718df5f2d2aef1bcc41713ef5bdeaedf8fc1096cdbc` |
| Row 07 comparison | reviews/2026-11-28-CODEX-Q-B14-VECTOR-COMPARE/COMPARE.md | `2e6d21792c83a7c1dc61357cdfd7f57b8e71f8f52975b664ef1d7660cb52b5fc` |
| Row 07 check receipt | reviews/2026-11-28-CODEX-Q-B14-VECTOR-COMPARE/CHECKS.txt | `4ab05b7f9d85e219304a02a410f626d90a70fab122678530883a05d7f2cadd2a` |
| Row 07 comparison seal | reviews/2026-11-28-CODEX-Q-B14-VECTOR-COMPARE/OUTPUT_BINDINGS.json | `5c3c77dbc9b1d2f1fb6414929a643644e70a15da04bb7ea017b60254077ba6b2` |
| Applied key | reviews/2026-11-28-CLAUDE-A-B14-RULES-R2-APPLIED/EXPECTED.md | `2be58cd12b099733766ff804496100632365989aa70e12b2c8bb056d1f60ef2a` |
| Delegated pre-entry convention | reviews/_relay/inputs/claude-a-delegated-decision-2026-11-28-b14-preentry-subject-and-locus.json | `a1acbb487cea765a8395bdb526d32db8502c48d48d26eb23fd921e6605c4e093` |
| Owner U2 and reference report | reviews/_relay/inputs/owner-record-2026-11-28-unmatched-pay-first-guard-failure-yes-report-free.json | `77d05935ad19970fb925548f5b47794dcf3fcea67b8d59139afa1991e6d4914f` |
| B14 MATCH.md | repo/docs/spec/evaluator/MATCH.md | `d623c78c29588644d154c4591e1f770809e40b784fe099ac8b52e222f6e15e19` |
| B14 UNMATCHED.md | repo/docs/spec/evaluator/UNMATCHED.md | `21936c2525ab4fd96c6e9d91f66d8c8ae47d978900c14ea3988a525c6dbbb3cf` |
| B14 CASES-MATCH.md | repo/docs/spec/evaluator/CASES-MATCH.md | `cf36b4bf32359420e58c9a38197fc252118433dbdbaed7827ae9480f662ed029` |

### B11 · reviewed source, reader and comparison bindings

| Item | File | SHA-256 |
|---|---|---|
| Row 03 applied source seal | reviews/2026-11-28-CLAUDE-A-B11-RULES-R2-APPLIED/OUTPUT_BINDINGS.json | `1db7d4f0930c24d27d623b0925b137c632334911005800afa91ef48cd8959da8` |
| Row 04 reader basis | reviews/2026-11-28-CODEX-G-B11-PACKET-CLEARANCE/OUTPUT_BINDINGS.json | `c65d5c512d478f507b8f2db1ff42f6ab4fa8cbef229683071eefc1564e044f37` |
| Row 04 clearance | reviews/2026-11-28-CODEX-Z-B11-PACKET-RECHECK/CLEARANCE.md | `96fe8fdeed3bcf3c8a6296d88b920e0bf0b882a3f72a06d8c1d7fcf22d90a9bc` |
| Row 07 comparison | reviews/2026-11-28-CODEX-S-B11-VECTOR-COMPARE/COMPARE.md | `6bec5ff8bc70402b66d603bbba9eb274c0c7d777cab03a0e80505db6c8350355` |
| Row 07 check receipt | reviews/2026-11-28-CODEX-S-B11-VECTOR-COMPARE/CHECKS.txt | `33fc26e38563bc335b75383761862694b47d07bd49e6756f0938ee555ea237f6` |
| Row 07 comparison seal | reviews/2026-11-28-CODEX-S-B11-VECTOR-COMPARE/OUTPUT_BINDINGS.json | `4fc5567d85e853c3996377248f4e39b6d488c7b9daf58c6cd3f6980145fd49c2` |
| Scoped get | reviews/_relay/inputs/b11-reader-r1/reader/GET.md | `f0b85f24ff2bc1690af41ca006ef5d6161566b4024850cf5ab26b89d9078935b` |
| Scoped length with read qualifier | reviews/_relay/inputs/b11-reader-r1/reader/LENGTH.md | `0147dea7691a4b27248c2fb201e761164bf620479b10be8873da78e20d293990` |
| Scoped imports | reviews/_relay/inputs/b11-reader-r1/reader/IMPORTS.md | `43f9e0e5b5043c6f443c17e51291834b7440debe3b983a5d10754cce13efcabf` |
| Scoped starts | reviews/_relay/inputs/b11-reader-r1/reader/STARTS.md | `6adb801e28ca0625ac9dc485491a34841b18552caf6df1f18e73cb7870af1876` |
| Applied key | reviews/2026-11-28-CLAUDE-A-B11-RULES-R2-APPLIED/EXPECTED.md | `69348f556f51485e3c072c92ab6d775243a79a20b8994e689b2f5be4cec45245` |
| Delegated G1 and L1 | reviews/_relay/inputs/claude-a-delegated-decision-2026-11-28-b11-get-length-prices.json | `534b226a0736a561fbaeda650b95a3b97b2cb3ce32103d56f7750350d6917d6a` |
| B11 GET.md | repo/docs/spec/evaluator/GET.md | `15872fd5ee54a34a813db081846522a1d00a9f884e446b1eadad3f0fd20b50a9` |
| B11 LENGTH.md | repo/docs/spec/evaluator/LENGTH.md | `323c7f3a6d44dcbc0de770071c63b0222bb65623e585b13ae17ff91ad4dbf994` |
| B11 CASES-GET-LENGTH.md | repo/docs/spec/evaluator/CASES-GET-LENGTH.md | `48a38f7ed01a99ded7c91aa79b88f44e83cb0bbbc94f14c029a43effd2d72af1` |

### B13 · reviewed source, reader and comparison bindings

| Item | File | SHA-256 |
|---|---|---|
| Applied source and repaired key seal | reviews/2026-11-28-CLAUDE-A-B13-RULES-R3-APPLIED/OUTPUT_BINDINGS.json | `d19dc4c4fc97b35bc2dd2574dbe8d1780b5311647ede9504590db2c80c0b94d2` |
| Reader basis seal | reviews/2026-11-28-CODEX-C-B13-PACKET-CLEARANCE/OUTPUT_BINDINGS.json | `be9f831c4485485857efc1d76ff884f11e394fcd6334d09b603e4fba332f99f1` |
| Row 04 recheck | reviews/2026-11-28-CODEX-Z-B13-PACKET-RECHECK/CLEARANCE.md | `6ed6e75d4cb3cc1e7fa7bd20efb9d0ba1a8613aef49d59200fd2c1b3bc0fe64b` |
| Reader concordance | reviews/2026-11-28-CODEX-C-B13-PACKET-CLEARANCE/CONCORDANCE.md | `055746be95cb520d7ce04a34a04d3b088563b348f67a15544dff078fe2d6cc8a` |
| Original row 07 comparison | reviews/2026-11-28-CODEX-D-B13-VECTOR-COMPARE/COMPARE.md | `90129f8665b1c10b236f4400bc3d1265b3b6b5ef0eba9210e7eb901148813385` |
| Row 07 comparison seal | reviews/2026-11-28-CODEX-D-B13-VECTOR-COMPARE/OUTPUT_BINDINGS.json | `958200fa529c0294993d6f674f933f79705e1b07b67321aaf1cc5a84d442a40b` |
| Paper check receipt | reviews/2026-11-28-CODEX-D-B13-VECTOR-COMPARE/CHECKS.txt | `edfc6a2075cde406ed9e55fa3d5c848f02e4ecf56e6b4b3cc373e3eef2af639c` |
| Repaired key | reviews/2026-11-28-CLAUDE-A-B13-RULES-R3-APPLIED/EXPECTED.md | `33cad25999b377e4b25d9b9e40db0cfc43c07959a2abfd0e41f00dc739cd1068` |
| One-cell change record | reviews/2026-11-28-CLAUDE-A-B13-RULES-R3-APPLIED/APPLIED.md | `4adc4e4f345718a73819fd7eb776b1501bfd58f82fb342e20bc779d9ae7d1d93` |
| Delegated sample | reviews/_relay/inputs/claude-a-delegated-decision-2026-11-28-b13-sampling-instant.json | `efbf1d9d9e398397e6c4a8c33e769f86ee950e3959f1d16b74de3e11f054343d` |
| B13 CERTIFICATE.md | repo/docs/spec/evaluator/CERTIFICATE.md | `a25ee8d3c2e01393e6164c8bbdb66145cbc4d28222017e7ed88abe07fb8e71ef` |
| B13 FUELED-RUN.md | repo/docs/spec/evaluator/FUELED-RUN.md | `62d2b2a32f74c822d6329fc8b984f055077c277748d657585fa7d6aa4cae182a` |
| B13 CASES-CERTIFICATE-RUN.md | repo/docs/spec/evaluator/CASES-CERTIFICATE-RUN.md | `d6373866f6687ea84ee514c58c43047d5a75da5fa843cf43b123dce5e3fee2cd` |

### B15 · reviewed source, reader and comparison bindings

| Item | File | SHA-256 |
|---|---|---|
| Applied source seal | reviews/2026-11-28-CLAUDE-A-B15-RULES-R2-APPLIED/OUTPUT_BINDINGS.json | `fe8461d30b8f2948f423515c6a8a9e4babe15b30546876720734f2bc6da3aa8d` |
| Reader concordance seal | reviews/2026-11-28-CODEX-D-B15-PACKET-CLEARANCE/OUTPUT_BINDINGS.json | `d5d3b6e73f73f0a48779bfafe89e0fe05ea47572f08124911d5e4d87f4a685e0` |
| Reader concordance | reviews/2026-11-28-CODEX-D-B15-PACKET-CLEARANCE/CONCORDANCE.md | `a67ba03e120c68a35a3f78754806209439c0e946b97a5a139e3362aa6d153a07` |
| Final reader seal | reviews/2026-11-28-CODEX-Y-B15-PACKET-RECHECK/OUTPUT_BINDINGS.json | `699cfffdc2c49dd6806c741b15c7ff0c2cf8d949327a199188b65a77427c1572` |
| Row 04 recheck | reviews/2026-11-28-CODEX-Y-B15-PACKET-RECHECK/CLEARANCE.md | `63816b959539aa092f3d0755d3980cbf5b65d78b273f913f1b0a4aec5308b86a` |
| Row 07 comparison | reviews/2026-11-28-CODEX-B-B15-VECTOR-COMPARE/COMPARE.md | `e406cb34ee48f989c1dc375e6fe85ad2ddbe818f777f0b8ea853a218d1276a61` |
| Row 07 comparison seal | reviews/2026-11-28-CODEX-B-B15-VECTOR-COMPARE/OUTPUT_BINDINGS.json | `ea227883d98f7203e20b438c492a7bf377a319c846018d02cc48e5134d3013cf` |
| Paper check receipt | reviews/2026-11-28-CODEX-B-B15-VECTOR-COMPARE/CHECKS.txt | `1c697009e1fbc4ebecbceb20b2458c9fbfcb2304113d905127ad97a53b9cd2ec` |
| Applied key | reviews/2026-11-28-CLAUDE-A-B15-RULES-R2-APPLIED/EXPECTED.md | `15f5ba465cb6343cc1cbfaa3fb9b202cad5ca3e52d851e1b5d06deba9ec4253c` |
| Delegated RJ1 | reviews/_relay/inputs/claude-a-delegated-decision-2026-11-28-b15-rj1-rejected-result-payload.json | `74a3c0313ad359962fa3c0f345e1f23c2be6ca16f3581db0fae4a9d006cf36ca` |
| Owner D324, U2 and reference report | reviews/_relay/inputs/owner-record-2026-11-28-unmatched-pay-first-guard-failure-yes-report-free.json | `77d05935ad19970fb925548f5b47794dcf3fcea67b8d59139afa1991e6d4914f` |
| B15 GUARDS.md | repo/docs/spec/evaluator/GUARDS.md | `5d7c8a5ada33b3b4e48965f84d9a07c4cbceaa137cebfbb6ac8226abd2b7905e` |
| B15 MEMBERSHIP.md | repo/docs/spec/evaluator/MEMBERSHIP.md | `304dc9b5b07195eb20202d20f38dc81e056b50cc04ed10526b64d314d8afb580` |
| B15 RESULT.md | repo/docs/spec/evaluator/RESULT.md | `8e5035916e249b0bb0bcc367592c3d1b25266640c50ab31063bab2fee00bde92` |
| B15 CASES-GUARDS.md | repo/docs/spec/evaluator/CASES-GUARDS.md | `f25289fb1d891ac6b412af6c3992169cdf754415fd7f1c81233a6b1a22842ce8` |

### B7 · reviewed source, reader and comparison bindings

| Item | File | SHA-256 |
|---|---|---|
| Row 03 applied source seal | reviews/2026-11-28-CLAUDE-A-B7-RULES-R4-APPLIED/OUTPUT_BINDINGS.json | `d79fca966069fa44c6ec9c1ed32f3ea7f60fcfa806a8b2eab495e314000e2011` |
| Row 03 applied changes | reviews/2026-11-28-CLAUDE-A-B7-RULES-R4-APPLIED/APPLIED.md | `b83e6269b233f2af1960073225fab539a101e7db83db4f7116aee255a7e741e2` |
| R4 rule and program-order receipt | reviews/2026-11-28-CLAUDE-A-B7-RULES-R4-APPLIED/HANDOFF.template.md | `d929eec419a3f730126d5ed004e77bc272f52a7acbca95aff2a7de3a567cedfa` |
| Repaired control account seal | reviews/2026-11-28-CLAUDE-A-B7-LOOP-CONTROL-R1-APPLIED/OUTPUT_BINDINGS.json | `a716f931324fd7136e32dd012512d2993c6aee39235b8a4fb035dde08b2f6a3b` |
| Repaired control account | reviews/2026-11-28-CLAUDE-A-B7-LOOP-CONTROL-R1-APPLIED/ACCOUNT.md | `f7ae3fb6edd32aecd7c76277ea5c282f61cea3aa33ffce3a33441eca2005b4f7` |
| Row 03 targeted recheck | reviews/2026-11-28-CODEX-C-B7-RECHECK-AND-READER-R1/RECHECK.md | `0bc33bf26a6909d785e1a8c71aed5977e28e04bd067e4d144225482d98f61322` |
| Reader preparation seal | reviews/2026-11-28-CODEX-C-B7-RECHECK-AND-READER-R1/OUTPUT_BINDINGS.json | `0731340b82ef652ca1a93f9bbd5f3e3aa85a038f22e851b9210cc2669efaec7e` |
| Reader concordance | reviews/2026-11-28-CODEX-C-B7-RECHECK-AND-READER-R1/CONCORDANCE.md | `74dfd8b519a7ffda19275d3b0bf72d66d99017aeeb2e5cda5033c9af6691343b` |
| Row 04 final recheck | reviews/2026-11-28-CODEX-Z-B7-PACKET-RECHECK/CLEARANCE.md | `76553614e7f28a79d18b4873bd7bdb8b0363d8ad1edf22b3a76dc96bd6642c23` |
| Row 04 dispatch iteration | reviews/_relay/inputs/b7-reader-r1/iteration.md | `2f10bcb700e4f6387da9c257b68504ee4db91e47fb96624178b7324653eb9083` |
| Row 04 dispatch operations | reviews/_relay/inputs/b7-reader-r1/operations.md | `fbbc0917c5b8121996eb8858af364f85bc4f5e8a7eb1dedbebbaf091d1b0c028` |
| Row 04 dispatch records | reviews/_relay/inputs/b7-reader-r1/records.md | `2d5e3967d74cda0b3551d441395b01f0d17d5b2a7bfd6d88a8b593d576b3ad61` |
| Row 07 comparison seal | reviews/2026-11-28-CODEX-D-B7-VECTOR-COMPARE/OUTPUT_BINDINGS.json | `beb75c0de32fb56737fec27d058f7f136d2952f3b566792762625ba61b81f212` |
| Row 07 comparison | reviews/2026-11-28-CODEX-D-B7-VECTOR-COMPARE/COMPARE.md | `543608bb2ba46bd9dc57707ac7f82549d0bd2fbe074a89da503f7fbc5f70fd89` |
| Paper checks | reviews/2026-11-28-CODEX-D-B7-VECTOR-COMPARE/CHECKS.txt | `b9dd0c21717b49dd42dad77c870c43780f0f9c3a51d6fdd8c42de592252997ac` |
| Scoped Q0 and WD | reviews/_relay/inputs/claude-a-delegated-decision-2026-11-28-b7-edge-q0-turn-wd.json | `3c8e73e77fd19d5ff1fefdb7dc79a905733cd73329602aeb56ce4254c3bedfaa` |
| Scoped C1 | reviews/_relay/inputs/claude-a-delegated-decision-2026-11-28-b7-c1-loop-control-auxiliary.json | `f7f311e0e0af7106f11db2e821973d8a0ac28243510cc2d826e80ff68d42e4cf` |
| B7 LOOP.md | repo/docs/spec/evaluator/LOOP.md | `b92db1d38fc7079b90c2a0ab88b41fb8c1c7f2c5c4646fe0eaef0d579b8953d0` |
| B7 TURN.md | repo/docs/spec/evaluator/TURN.md | `5cef55d884a9009c34bf25aef85bd90753dfa3887f93f43f19d81e9fd585ac03` |
| B7 CASES-LOOP.md | repo/docs/spec/evaluator/CASES-LOOP.md | `9b69f023fc0f43900049c0d1d7a713e4e3dc90ec5a1a2d65d53b715f9343830a` |
