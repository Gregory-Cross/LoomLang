# B20.outcome · Classifying a run's end and its reports (reader copy)

**Words.** A *start* is the finite tuple of a resolved program, its offered handles and complete admission map, a grant, an initial state and a schedule. A *state* is a finite record; a *run* is a finite or infinite sequence of states from one start. An *event* is one reached, priced step at a definition, site and visit, with ordered fragments ending in a check refusal or a Commit. A *trace* is the ordered list of reached events of one run. A *prefix* of a list is an initial segment of it. A *record* is a finite map from field names to values that a named producer supplies or a rule derives. A *subject* is the thing a report is about: a run, an admission, a build of one definition, one result check, or one request. A *phase* is the last fragment or stage a subject actually reached. The *enclosing run* of a subject is the run in which the subject's phase occurred. An *outcome* is one element of the sort of ends quoted at [L03]. *Holdings* are the finite map from each use-once name the run had and did not consume to its holder activation. A *premise* is an input taken as true for one start and not derived. A *function* below means a total map from the stated inputs to the stated outputs, computable by a finite procedure.

**Standing.** SOURCE identifies governing text, INFERENCE its consequences and PROPOSED additional candidate clauses. The logical report layout, separate check fields, memory-pilot qualification and asked-record form govern this batch. The build-order and phase comparisons retain the scope stated below.

## Governing text

**SOURCE.** "Every admission, build attempt or run report identifies its subject and phase and links to its enclosing run when there is one. `[decided]` Report the enclosing run’s outcome separately when available. … Reports distinguish refusal, a stopped build attempt, an ordinary result such as `none`, failure and fuel exhaustion." [L04]. "Refusing initial admission prevents that subject's execution; it is not an ordinary returned value." [L05]. "A failed first-call build is reported as a failed build attempt together with the stopped run that §12.4 requires. It presupposes neither a completed build of every part nor an answer to whether such a failure is a resource stop." [L06]. "A controlled physical interruption of the evaluator is recorded by its runner as host-stop(memory) or host-stop(stack), with the last committed prefix and any outstanding holdings. This is outside the ideal evaluation judgment. … An uncontrolled allocator failure, stack overflow, killed process or missing record gives a host/tool fault or incomplete evidence. A clean host stop requires an already prepared way to preserve the prefix and held account." [L07, proposed]. "outcome ::= returned(value) | failed(payload, held) | asked(request, continuation) | out of fuel(primary axis, held) | stopped(resource, held)   -- the latter is a permitted compiled stop" [L03]. "A result its check refuses, and a check that runs out of its allowance, are outcomes of the action." [L02]. Open: "the result-check and literal-check outcomes and manifest entries of §7.7 are not chosen here; whether each admission refusal is carried in a record or only in a diagnostic, and the forms of these reports, remain open." [L08].

**SOURCE · inherited.** The batch 19 handoff carries "the asked end, the committed request prefix without the continuation argument, saved frames, held names and remaining grant. Carry marker phase and any enclosing host end separately from the outstanding request. Refused attempts belong to the attempt observer." Markers fire as FUNCTION-HOLDINGS.md *Where a marker applies* and ASK.md K7 say. Result-check records follow RESULT.md RC0.

## The state the rules read

**PROPOSED · Input σ.** Each rule below is a function of one run's state σ, which carries:

1. `pre`: the pre-entry facts: the export's required axes, fixed values and published defaults, and the supplied grant; the offered handles and the complete admission map; the program's admission result.
2. `trace`: the ordered reached events, each ⟨definition, site, visit, activation, kind, ordered reached edges, terminal fragment, debit, pair after, private attempt evidence if reached⟩.
3. `end`: the ideal evaluator's end, one of returned(v), failed(payload, held), asked(request, E), cut(axis, locus), checkstop(check, locus), or none when a supplied end came first.
4. `marker`: the reached scheduled interruption ⟨locus, edge, outstanding reservation⟩, or none.
5. `runner`: the supplied runner records for this start, each with producer, observer, matched start and ordered facts.
6. `build`: the supplied deferred-build records, and `checks`: the supplied result-check lookups and their records.
7. `account`: holdings, consumptions per name and activation, request prefix, committed pair and available pair.
8. The evidence for physical qualification, the selected observer and any expressly requested paper comparison. The failed-build account has a separately labelled order premise.

A *locus* is ⟨definition, site, visit⟩, with the activation when known. Only records whose matched start and observer equal this start and observer participate.

**PROPOSED · Price premise.** In the supplied checked-action descriptor D1, top entry, each resolved local or pooled natural literal read, and an ordinary unary call on its obtained argument each quote (1,0). The call keeps its preceding paid argument witness. Let binding and forwarding have no separate event. A result-map lookup uses the separately supplied check allowance. This scoped transfer from b4-pair supplies no price for building a definition or resuming a request.

## Rules

**Rule O1 · Pre-entry.** If a required grant axis is absent from the supplied grant and the export publishes neither a fixed value nor a default for it (an omitted axis otherwise takes that value, [L01]), or a selection is out of range, or the profile does not resolve, the run report is `pre-run(configuration, locus = export, cause)`. If an offered handle has no entry in the complete admission map, or admission refuses the program or input, the report is `pre-run(admission, locus = handle or definition, cause)`. Either report has no trace, no outcome, no allowance axis, no holdings and no event projection under any observer. A grant of 0 on an axis is not absent [L01]. The order between a configuration fault and an admission fault on one start stays open (ENTRY.md); a start with both faults reports both causes in the fixed order configuration, admission, and marks the order unresolved.

**Rule O2 · Ideal end.** If O1 does not apply and neither a marker nor a supplied runner or build record ends the run first (O7), the run report's end class and outcome come from `end`:

| `end` | End class | Outcome slot |
|---|---|---|
| returned(v) | returned | returned(v), with v in full content; a v equal to the built-in `none` (option.none holding the empty tuple, [L32]) is an ordinary result, never a failure or refusal |
| failed(payload, held) | failed | failed(payload, held) |
| asked(request, E) | asked | asked(request, E); waiting when no offer is committed |
| cut(work, ℓ) / cut(construction, ℓ) | cut-W / cut-C | out of fuel(axis, held), at ℓ, with the requested pair, the pre-attempt pair and both deficits kept private |
| checkstop(c, ℓ) | check-stop | the stop on check c's own allowance, naming c; no W or C axis (RESULT.md) |

**Rule O3 · Scheduled interruption.** If `marker` is reached at locus ℓ and edge e:

- At a port request with e = after_commit, the outcome stays asked(request, E) with the request outstanding and every live name held (asked) (ASK.md K7). The run report adds a separate *enclosing host end* ⟨host interruption, ℓ, e⟩. The outcome slot is not replaced.
- Otherwise the end class is host-stop. The outcome slot is the stop *host interruption* with the holdings; it names no allowance axis (scheduled-boundary rule of B8-RECORDS.md, with FUNCTION-HOLDINGS.md at a function-value boundary and OWNERSHIP.md for any live names). The report keeps ℓ, e, the committed pair, the outstanding reservation at the interruption and its release (B8-RECORDS.md). A before_attempt marker preempts the event's Quote, so no deficit is computed even where the event would have been refused.
- A marker carries no physical cause. A supplied runner record that names a cause at the same locus and edge adds the attributed report (O4).

**Rule O4 · Runner records.** For each participating record r whose producer kind is runner and whose subject is runner, read all its facts; records whose subject is deferred build are read only by O5.

- *Controlled.* r has a resource fact naming ρ and a guard, a boundary fact naming an edge e actually reached at locus ℓ (including a reached marker before Quote), and a `preserve` fact covering both the prefix and the holdings. The run has a reported host interruption at ⟨ℓ, e⟩ subject to O7. Record r’s attributed resource and preservation claim. Use host-stop(ρ) as a qualified cause for the prepared memory branch only with an independently observed guard at this boundary, retained prefix and allowance/holdings evidence covering cleanup. Stack needs a separately qualified equivalent guard and cleanup proof. Without that evidence retain the attributed cause as unqualified. A reached scheduled interruption retains its own edge.
- *Uncontrolled.* r reports a killed process, a closed record channel, a stack overflow without a guard, or any signal without a `preserve` fact covering both prefix and holdings. Then the enclosing host end is uncontrolled, the evidence status is incomplete, and the report names the signal and locus. If a port request has already committed and remains outstanding, the run end class stays asked and the outcome stays asked(request, E) as in O3 and the signal is recorded as the enclosing host end with evidence incomplete. Otherwise the run end class is uncontrolled with no ideal outcome. A prefix listed in r is reported as *last recorded prefix (r)*; it establishes neither controlled cleanup nor a holdings account ([L07]). The phase at the signal's locus is *unverified* unless independently established, for example by an already committed request.
- A runner record whose locus the run never reaches is listed as unreached and changes nothing.
- A record without facts for either case is diagnostic only. Conflicting reports at one edge retain their attribution and leave the disputed cause unverified.

**Rule O5 · Deferred build.** For a participating build record b naming definition f, a service error and a locus ℓ that calls f, emit ⟨build of f, first-call build, ℓ, cause, failed⟩. The enclosing run stops cleanly at ℓ before entering f. Report its committed prefix, committed pair and available pair. The synthetic first-call build belongs to the end of slice 3. Slice 2 reads a record of a failed one, written by hand (DESIGN section 12.4). Its resource classification and the general order of the call debit remain open. [L06, L20, L34, L35, L36].

**Paper premise · build before call Quote.** Under this premise the failed build precedes Quote and the call contributes no debit. For the alternative conditional account, commit the ordinary call before attempting the build and include that debit. Identify the assumed order and distinguish the supplied prefix from any hypothetical added Commit. Defer a general charge order.

**Rule O6 · Result check.** For each reached call of a definition f that has a supplied result map with check c (RESULT.md RC0):

- **Inherited (RESULT.md decision 2a and RJ1, revisable trial; [L38] stays open).** If f's body returned r, read the map at r. Emit ⟨check c of f, phase result check, call locus, verdict⟩ with verdict accepted, rejected or exhausted. Accepted forwards r. Rejected makes the run's end failed((f, result, ⟨r⟩), held). Exhausted makes the run's end checkstop(c, call locus) with the pair after the body's last event. For a reached result or literal check, the subject record carries the ordered occurrence and the reported value when available. Give result refusal and check-allowance exhaustion separate fields. For the supplied map, acceptance asserts neither, rejection sets the refusal field, and exhaustion sets the allowance field. The map supplies its check and status under RC0.
- A body cut, failure, interruption or a build failure before entry bypasses the result check. Identify the bypass from the enclosing run and its reached phase. Neither check field asserts a refusal or an exhaustion on a bypass. A supplied map lookup alone cannot establish that the check ran.
- Reading the map is no event, has no debit and spends no W or C.

**Rule O7 · Assembly and precedence.** The run report is ⟨end class, outcome slot or none, locus, edge or phase reached, axis or cause, private attempt record ⟨requested pair, pre-attempt pair, deficits, primary axis⟩ or none, reservation at the interrupting edge and its release or none, holdings, request prefix, committed pair, available pair, enclosing host end or none, evidence ids⟩. Keep private evidence when its phase was reached, including a symbolic or partial deficit where the price rule requires one. Only an opted-in projection purchasing the field exposes it ([L23], [L33]). The subject reports form a list in the order their phases occurred. The end is the first of these, in this fixed order: O1; then whichever of a marker (O3), a runner signal (O4) or a build failure (O5) is reached first along the trace; then O2. At a shared boundary preserve the individual reports: a marker fixes the edge and O4 tests the attributed cause. Uncontrolled evidence cannot certify a clean stop. A marker or signal at after_commit of a port request is the one case that adds an enclosing end without replacing the outcome. An allowance cut that happens before a scheduled locus is reached keeps the cut as the originating end (B8-RECORDS.md).

**Report representation.** Use the O7 tuple and ordered subject list as the logical report. At B21 replay use linked records keyed by run, subject, occurrence and phase, with an independently keyed enclosing run when one exists. Decoding must recover every logical field, subject order and association, including admission diagnostics, the edge, private attempt and reservation/release. Re-encoding must preserve those links and fields. Each observer sees precisely its purchased projection. The B20 logical choice binds no serialized bytes.

**Rule O8 · Subject and enclosing run kept apart.** A subject report never overwrites the run report and the run report never overwrites a subject report. In particular: a build failure is not a run failure; a refused reply attempt adds no outcome [L09] and belongs to the attempt observer; an admission refusal is not a returned value; a host end after a request Commit is not the request's disposition.

For every outstanding request keep one asked record with the request and its committed prefix, saved continuation and frames, held names and remaining grant. Link its separate runner-end field by run, request and occurrence. With no enclosing end that field is empty. Keep the attempt ledger separate, including refused offers under the attempt observer.

## Ordered phase reporting · open comparison

For the phase comparison, list argument admission, the build, the body, the result check and any literal check in order, with reached phase or the preventing end. The current deferred rule keeps the flat conservative manifest and the installed result-check reading. It adds no phase-account purchase.

- **Scoped relation with exclusion certificates.** Add a body-to-check relation. Excluding an entry requires a certificate covering every admitted start and a versioned translation for a separately authorized consumer. Bypassing a phase on one run cannot discharge this obligation.
- **Diagnostics beside the conservative manifest.** Add the ordered accounts for diagnostics. The installed manifest and its first licensing check stay in force.

## Observers

**PROPOSED.** *Ordinary* projects the outcome slot of O2–O6, or the host-interruption stop of O3, with public actions and later-readable state; a pre-run report has no projection. *Linked-exact* adds the selected debit and available pair under LINKED-EXACT.md. *Account* adds the per-name record of OWNERSHIP.md. *Subject reports* projects the O5–O7 list and the run report's end class, locus and cause. *Enclosing run* selects the run report with the fields its contract buys. In the absence of a purchased private field both the field and its value stay private. *Ordered phase account* projects the additional list only when deriving a comparison reading. The deferred behaviour supplies no extra field.

## Numbers and limits

**INFERENCE.** [L37] proposes a grant for reference events with auxiliary costs bounded separately. [L24] describes reporting outside fuel in the built partial scalar driver. O7 uses the first reached end, following B8-RECORDS.md and ASK.md K7. [L04] distinguishes refusal, stopped build, ordinary result, failure and fuel exhaustion. [L33] fixes the primary axis of a cut. [L01] and [L05] separate configuration from admission refusal. [L07] separates controlled host interruption from uncontrolled evidence. RESULT.md adds the trial check stop. The eleven labels and their display order are proposed.

## Open

The general debit for a failed first-call build, its possible resource classification and the unpaid-preparation boundary remain open. The logical report shape binds the future replay representation. Concrete replay bytes, physical qualification of a particular route, and a broader phase-account purchase still require their own evidence or decision.

## Rule standing by subject and edge

| Subject | Standing | Bound scope |
|---|---|---|
| O1 | Candidate report over the installed pre-entry rule | ENTRY refusal and fixed/default import; no new price. |
| O2 | Candidate report using scoped installed trial prices | One ideal end and its reached ledger. |
| O3 | Batch rule | Installed interruption rule in scope. Preserve the asked record, its separate linked runner end and the attempt ledger. |
| O4 | Batch rule | Memory-pilot rule. A physical cause needs the prepared guard, retained prefix and account evidence. Stack qualifies separately. |
| O5 | Batch rule | Build-stop report in scope. Both call accounts are conditional on order. |
| O6 | Batch rule | Installed RC0 transitions and separate result-refusal and check-allowance fields. The lookup has no event price. |
| O7, O8 | Batch rule | Logical tuple in B20 and lossless linked records at B21 replay. |
| Ordered phases | Comparison only | Neither phase reading changes the installed meaning manifest. |
