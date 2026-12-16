# B20.comparison · The comparison verdict (reader copy)

**Words.** A *comparison* is a function from a pair of observations of one start, a reference observation and a compiled observation, together with the set F of checked fields, to a *verdict*. A *verdict* is one of three values: agreement, established mismatch, incomplete. A *witness* is a finite part of the two observations that shows a violation. A *continuation* of an unfinished run is any run of which it is a prefix. A violation is *irremovable* when every continuation of both runs keeps it. A run is *finished* when it returned or failed; *unfinished* when it waits, was cut, stopped or ended in a fault. A *safety* property is one whose every violation has a finite bad prefix; *progress* says on every fair maximal run every duty is discharged [L31].

**Standing.** SOURCE identifies governing text, INFERENCE its consequences and PROPOSED additional candidate clauses. Ordinary publication and the corpus rule below govern this batch.

## Governing text

**SOURCE.** "Agreement: established only when both runs have returned or ended in corresponding failures and all requirements have been checked … Established mismatch: one checked violation of those requirements, or of the applicable stop requirements (§8.12), that no continuation of the unfinished runs could remove. One suffices, even when other parts remain unexamined. Incomplete: otherwise, with what remains unexamined or unchecked and why. This includes a fuel cut, a host wait, a permitted resource stop, a first-call build stop whose comparison is unfinished, and a match of requests and outcome with use not checked." [L14]. "A mismatch is established when no continuation of the cut run could remove it: a request in the compared prefix that differs in order, in operation or in an observed argument, or a use-once value consumed twice." [L13, decided]. "An incomplete comparison never establishes agreement or withdraws an established mismatch." [L15, decided]. "a request the host never answers remains recorded as $\mathsf{asked}(\mathit{rq}, E)$, waiting; for comparison it shows neither agreement nor disagreement, and never erases a mismatch already seen." [L16, decided]. "A fault diagnostic alone supplies no such checked violation (under review)." [L21, proposed]. "A *safety* property is a set G ⊆ O^∞ that is closed in the prefix topology: every violation has a finite bad prefix." [L31].

**SOURCE · Inherited.** REPLY.md Y7 compares the published request prefix under the checked observation. A differing observed argument in the prefix is a persistent witness. Waiting with no such witness remains incomplete.

## Inputs

**PROPOSED.** The input is one matched-start state containing the two finite observed prefixes, participating evidence, checked fields, selected readings, any supplied use-change licence and premise status, and any checked finite bound. V2 normalises each run separately. The verdict reads this pair and V8. No rule consults another start or searches future executions.

## Rules

**Rule C1 · Witnesses.** Collect every witness below, in this fixed order, each with its locus:

1. **Request order or argument.** F contains request, and at some position i at most the shorter length, Q_c(i) and Q_r(i) differ in port, occurrence or an argument byte. The witness is the first such i, with field, argument index and byte offset. This is irremovable: both requests are already published [L13].
2. **Request count at a finished end.** F contains request, one run has a finished and completely observed request sequence and the other has published more requests than that sequence contains. Witness: the first unmatched position.
2b. **Request count beyond a certified bound.** F contains request, a checked premise for this start bounds every reference continuation by n publications, and the compiled prefix contains more than n. Witness: position n+1. Without that premise this test produces no witness.
3. **Double consumption.** F contains use, and for some use-once x either run's per-value total u(x) is at least 2 ([L13]). Witness: x and its activations.
4. **Outcome.** Both runs finished, the field required by each reported end belongs to F, and the ends differ in kind (return against failure) or in value or payload.
5. **Holdings at failure.** Both runs failed, holdings remains in the effective checked fields after V5, and H_c ≠ H_r under the checked name correspondence.
6. **Use per activation.** Both finished, F contains use, and u_c(x, α) ≠ u_r(x, α) for some x and α with a checked difference outside every valid licence and no unresolved licence premise covering it [L10].
   A valid licence excuses only the covered change. A disproved or inapplicable licence excuses nothing. An unresolved licence premise leaves this difference unchecked.
7. **Stop requirements.** The compiled end is a stop and V8 gives *violation*: an established denial of permission, a failed prefix check, or some u_c(x) > u_r(x).

A fault, a runner signal or a missing record is never itself a witness [L21].

**Rule C2 · Verdict.** If C1 found a witness, the verdict is *established mismatch*, citing the first witness and listing the rest. Otherwise, if both runs are finished and every applicable licence premise and the required end correspondence are checked, and the effective F contains request, value or payload as the ends require, use and origin, and holdings when they failed, the verdict is *agreement*. Otherwise the verdict is *incomplete*.

**Rule C3 · Reasons for incomplete.** List every applicable reason in this fixed order, each applying under the stated condition:

1. *host wait*: either end is asked;
2. *fuel cut*: either end is a cut;
3. *permitted resource stop*: V8 status permitted;
4. *resource stop diagnostic only*: V8 status diagnostic only, naming each missing or pending part of (a)–(d);
5. *uncontrolled fault*: either end is uncontrolled;
6. *first-call build stop*; 7. *check stop*: either end is of that kind;
8. *end not reported*: either record has no end fact;
8a. *record inconsistent*: the record has incompatible end facts or conflicting bindings;
8b. *reference resource stop*: the reference reports a physical stop outside the ideal evaluation.
9. *request not checked*: request ∉ F;
10. *value or payload not checked*: both finished and the needed field ∉ F;
11. *holdings not checked*: both participating ends are semantic failures and holdings is absent from the effective checked fields after V5;
12. *use not checked*: use ∉ F;
12a. *licence not checked*: the premise of a supplied use-change licence is pending;
12b. *end correspondence not checked*: both runs are finished, their reported end kinds differ, and the checked fields do not cover that difference under C1.4.
13. *origin not checked*: origin ∉ F.

A mismatch verdict also lists applicable reasons for unexamined fields. Record the first witness and first reason in the fixed presentation order. Compare the verdict and the complete sets of witnesses and reasons. Their order is a presentation convention.

**Rule C4 · Persistence.** For two observations of the same pair of runs where one extends the other under the same matched start, checked contract, licence and field bindings, a mismatch witness found in the shorter is found in the longer, so the verdict never moves from mismatch to incomplete or agreement. A later wait, cut, stop or fault adds a reason and leaves the witness.

**Rule C5 · Output record.** ⟨verdict, first witness or none, other witnesses, reasons, F, unchecked fields, common published-request extent n, stop status⟩. The extent is a finite-input descriptor (V6). The first differing position, when present, stays in the existing C1.1 witness. The extent gives no count of checks performed. The verdict covers the named start, the named producers and the checker record; it says nothing about another start, another build or a corpus [L28].

**Rule C6 · Use-once source check kept apart.** The narrower use-once check of [L26] compares the source judgment with the reference count; it is not this verdict and supplies neither F nor a witness here.

## Ordinary publication and prefix safety

A candidate offer is evidence of an offer. Ordinary Ask counts each actual publication in sequence. A repeated request key alone cannot collapse publications. Compare published acts using the checked request field. The pre-publication harness is deferred.

Distinguish (i) C2’s completed ordinary comparison, (ii) safety of the published prefix, refutable by a finite bad prefix, and (iii) eventual publication, which requires a separate fair-progress contract. An absent publication alone establishes neither progress nor completion. [L31].

## Numbers and limits

**Corpus rule (T2).** For every required positive release obligation \(e\), fix before test generation a nonempty set \(W(e)\) of starts and purchases eligible to demonstrate it. Require at least one member of \(W(e)\) to be admitted, compared and in genuine agreement under C2 with all required fields, with evidence that it exercised \(e\). A listed member that misses the required edge cannot satisfy it. Missing or unjustified eligibility leaves the obligation open. Record why any required obligation lacks an eligible completing case and obtain the owner's decision. A result can support multiple obligations only when its evidence checks each one. Count it once in the totals. Boundary and negative tests have their own predeclared expected dispositions. The candidate must have no established mismatch, and each seeded wrong lowering must establish its expected mismatch. Separately require the independently justified positive source controls and the use-once misuse controls of [DESIGN §19.6](../../design/DESIGN.md#19-the-first-five-slices) to have their declared outcomes. Count refused right source terms. On the exhaustive-to-size and then sampled corpus, report generated, admitted, refused, compared, mismatched and incomplete counts per subject, edge and join. Report admitted members with missing comparisons separately from incomplete verdicts. Enumerate the incomplete remainder by reason and obtain owner sign-off on it. Witness and reason orders are display conventions and preserve their sets. [Owner decision](<C:/Users/grego/.codex/reviews/_relay/inputs/owner-record-2026-12-15-release-rule-eligible-tests-and-coff-split.json>)

## Rule standing by subject and edge

| Subject | Standing | Bound scope |
|---|---|---|
| C1–C5 | Candidate awaiting review | Finite checked witnesses, conditional agreement, reasons, persistence and local record. No new price. |
| C6 | Governing equation only | Narrower source check versus per-value count. |
| Publication | Ordinary Ask in this batch | Actual publications and checked origins determine the prefix. Completed comparison, prefix safety and fair progress require separate evidence. |
