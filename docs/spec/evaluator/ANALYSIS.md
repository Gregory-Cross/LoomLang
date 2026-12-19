# Case analysis: selection, binding and the none answer

**SOURCE · Meaning.** One `case` names one choice a. J is the set of case numbers that have a branch `a.j(x_j) => e_j`, and w is the subject's value (R06). Q-Case evaluates the subject, then the branch for w's number with its binder bound to w's payload, or else when that number has no branch (R14). Q-CaseNone: when w is not a case of a (a value of another kind, or a case of another choice), the result is `none` and no branch runs (R15, R11). Whether else should also take subjects outside the choice is open and returns to the owner (R11). An *environment* maps the binders in scope to obtained value references within an activation, as in the [lexical let clause](CASES-ANALYSIS-CHOICE.md#lexical-let).

**PROPOSED · Trial boundary.** Use the programs, pool, maps, grants, observers and schedule of [case inputs](CASES-ANALYSIS-CHOICE.md). Every program is `let r = case ..; r` in one unary definition: the let is the structural transition in the [lexical let clause](CASES-ANALYSIS-CHOICE.md#lexical-let), and the selected event is the read of r. Admission, including that every case number of an admitted analysis has a branch or an else, is on [CHOICE.md](CHOICE.md). Subjects outside the choice take Q-CaseNone; this trial does not decide the open owner question of R11.

## Transition

**PROPOSED · Paired instance of Q-Case and Q-CaseNone.** With environment η, the analysis is *entered* when its subject starts to run. Evaluate the subject with the incoming state and balances.

1. *Subject cut.* A cut in the subject propagates with its original site, visit, primary axis and prefix. No branch is chosen, nothing is bound and no else runs.
2. *Subject returns.* Let w be its value and K₁ its balances. Take the analysis's choice a, with its retained branch map and else target, as admission resolved them (CHOICE.md); no name is looked up again.
   - If w is a case of a with number j, and the retained map gives j the written branch position i, extend η by the binder d0.n.bi (n the analysis's site) mapped to the reference of w's payload. Evaluate that branch's body in the extension from K₁. Admission makes this branch unique.
   - If w is a case of a with number j and the map gives j no branch, evaluate the else body in η, unchanged, from K₁. Admission makes the else present.
   - If w is not a case of a, the result is the bare none, the admitted constant, with balances K₁ and state unchanged. Neither a branch nor the else runs.
3. *Result.* Propagate the chosen body's obtained return or its original cut, together with its state and balances. Discharge the binder on leaving the branch body.

Binding selects the payload already held by w. It neither queries the payload's content nor creates a node or an activation.
- The subject and the else body use the incoming environment. Only the selected arm extends it with this analysis's payload binder. All three retain any enclosing bindings in scope.
- A written local in the body that names the binder selects the bound reference by its resolved binder. Its own P-Var read is a reached event each time the occurrence runs.
- Binders are identified by site and position, never by display name. So an inner analysis's body that names the outer binder reads the outer payload. [R12, R16, R17, R18, R19, R20, R21]

**INFERENCE · Composition law.** If the subject returns (w, K₁, s₁) with fragments H₁ and the chosen body returns (r, K₂, s₂) with fragments H₂, the analysis returns (r, K₂, s₂) with H₁ followed by H₂. On Q-CaseNone it returns (none, K₁, s₁) with H₁ alone. A cut from the chosen body keeps that same concatenation and its original reason; a subject cut returns its own fragments. [R14, R15, R18]

## Trial price

**PROPOSED · Trial reading A.** Case analysis reaches no event of its own. Selecting a branch, binding its payload, choosing else and yielding the bare none each add the empty fragment sequence and charge neither allowance. Only the subject's events and the chosen body's events are priced, each by its own row.

**SOURCE · Basis for the trial reading.**
- Q-Case threads the budget from k to k₁ through the subject and from k₁ to k′ through the chosen body, with no charge term (R14). Q-CaseNone threads it from k to k′ through the subject alone (R15).
- P-Let, which is decided, has the same shape (R18), and the [lexical let clause](CASES-ANALYSIS-CHOICE.md#lexical-let) reads it as no separate event.
- The rules' charges are q, c_var, c_lit, c_call, c_turn, c_tup and c_con (R22, proposed). None is an analysis charge.
- The events whose fee the fuel must cover are a variable, a literal, a tuple, a case, a call or a loop turn (R23, proposed). The case there is P-Con, construction.
- Binding an obtained value constructs nothing (R16, proposed).
- R19 decides the two separate finite allowances. It proposes that every reached event has a positive work price and that returning an already obtained value adds no event.
- R20 proposes zero construction for selection of an already admitted constant. It decides that an actual construction pays even when its content is already interned.
- The candidate price table has no analysis row (R24).

**SOURCE / INFERENCE.** R16 leaves an absent required tariff unspecified. R19 proposes positive work for a reached event. Reading A treats analysis as structural. It adds no event and establishes no separate numeric tariff. A different descriptor could charge a separate event after a completed subject or only on the outside-choice path. Neither fee has a row in this trial. If a profile requires a separate event and lacks its row, R25 proposes profile refusal before execution.

**SOURCE / INFERENCE · P1 classification.**

| Rule or charge | P1 class | Source |
|---|---|---|
| Q-Case, Q-CaseNone | Governing equation only, applied in this trial; the else-scope question is open (R11) | R21 |
| Selection, binding, else choice, the none answer | Structural, no separate event: PROPOSED reading A | R22, R16, R23, R19, R20, R14, R15 |
| Subject and body events: top entry, literal read, local read | Specified trial price (1,0), candidate row | R26 |
| A constructed subject | Case formation uses the enabled R27 trial row in b4-pair. | R27 and the [case formation clause](CASES-ANALYSIS-CHOICE.md#case-formation) |
| A separate analysis fee | This descriptor supplies no such tariff. | R24 |

## Fragments and projections for this trial

**PROPOSED · Complete private fragment grammar.** A fragment is one logical step of a reached event. Each row gives that event's entire ordered sequence. Case analysis and let concatenate the fragments of their reached premises, with no separate fragment for selection or binding (the [lexical let clause](CASES-ANALYSIS-CHOICE.md#lexical-let)).

| Reached event | Refused | Paid |
|---|---|---|
| Top entry | Quote → WorkCheck | Quote → WorkCheck → hold → stage entry binding → Commit |
| Literal read | Quote → WorkCheck | Quote → WorkCheck → hold → stage pooled reference → Commit |
| Local read (parameter, let binder or branch binder) | Quote → WorkCheck | Quote → WorkCheck → hold → stage resolved binding's reference → Commit |
| Case formation (composition table) | Quote → PairCheck | Quote → PairCheck → hold → stage case header and payload slot → Commit |

PairCheck is one recorded fragment: the work test, then the known header-size construction test, with both deficits recorded on a shortage (R25, R28 and the [case formation clause](CASES-ANALYSIS-CHOICE.md#case-formation)). No fragment follows Commit. The sequence of a run is the concatenation, in evaluation order, of its reached events' sequences: the top entry; then the subject's; then, unless Q-CaseNone, the chosen body's; then the tail read of r. A run ends at its first refused event, or after the tail read commits.

**PROPOSED · Settlement.** Reads and the entry quote (1,0). WorkCheck compares 1 with the pre-attempt W, and the constant construction test is part of affordability. A refusal ends at the check with the pre-attempt balances kept, no hold and no release, and deficit (1,0); it commits neither axis and produces no binding or value. A paid event holds (1,0). Commit consumes the hold, adds (1,0) to the cumulative debit and leaves (W−1, C), and publishes the debit, the binding or reference, and the mandatory record. Case formation quotes (a(v)+2, 2) and settles by the [case formation clause](CASES-ANALYSIS-CHOICE.md#case-formation); when both axes fall short, work is the primary reason (R25). No event here appends a request or trail item, and none is released after Commit. [R19, R29, R25, R28, R26, R27]

**PROPOSED · Evidence.** Bind each reached event to the following:
- its program, definition, occurrence and visit;
- its resolved source identity (for a branch binder, the analysis site and branch position);
- the prior prefix, the requested pair and the balances;
- its ordered fragments, hold, stage, terminal record, debit and settled balances.

Each paid local, literal and formation event also names what it staged, so the record can be reconstructed deterministically from the exact start. For a local, that is the binder and the origin of its value; for a literal, its pooled reference; for a formation, the origin of its payload. A refused read keeps its source identity, which is not a backing access.

For each analysis, record privately that it was entered when its subject starts to run. If the subject cuts, record the originating cut and the reached prefix of the subject, and no selection. Only after the subject returns, record the subject's reference and origin, the resolved choice, and which of branch position i with its payload binding, else, or Q-CaseNone was taken. An analysis the run never reaches has no record. This record has no fragment and no price. [R29, R14, R15]

**SOURCE / PROPOSED · Observable record.** R30 decides the default public behaviour, and R31 decides exposure per boundary. R32 gives the projection, and R29 the proposed private record. The exact fields bought at b and the fragment names are trial choices.
- **Ordinary** at export b gives the returned value in [value notation](CASES-ANALYSIS-CHOICE.md#value-notation) or the allowance stop with its primary axis. Public actions and later-readable state are empty.
- **Linked-exact** adds the debit of the selected event, the tail read d0.n0 at visit 1, and the available pair under [linked-exact sampling](LINKED-EXACT.md).

A pre-entry refusal has no event projection under either observer. Which branch ran, the bindings and the first unpaid site stay private. [R30, R33, R31, R29, R25]

## Governing clauses

**SOURCE.** The following excerpts retain their local standing.

> R06 · One `case` names one choice $a$; let $J$ be the case numbers that have a branch `a.j(x_j) => e_j`, and $w$ the subject's value.

> R11 · In Q-CaseNone $w$ is a value of another kind or a case of another choice, and no branch runs.

> R11 · Whether `else` should also take subjects outside the choice returns to the project owner before either design or implementation closes. `[open]`

> R16 · Forwarding a result or binding an obtained value constructs nothing. A missing tariff entry is never a zero price.

> R23 · Under the stated meter profile the result is $\mathsf{oof}$ when a premise gives $\mathsf{oof}$ or the fuel left is below the charge of the event reached: a variable, a literal, a tuple, a case, a call or a loop turn.

> R19 · Returning an already obtained value adds no event.

> R25 · A missing row rejects the profile for that operation before execution.

> R18 · (P-Let) If $e_1 \Downarrow^{k \to k_1} v_1$ and $\eta[x := v_1] \vdash e_2 \Downarrow^{k_1 \to k'} r$, then `let x = e1; e2` $\Downarrow^{k \to k'} r$. `[decided]`

## Using a structural return

When Q-CaseNone returns the admitted none, the result carries its held reference, validated contribution of one and structural origin at the resolved analysis. A tuple field or case payload can use that reference and contribution. An enclosing analysis can use it as its obtained subject. Record the structural origin and the reached subject evidence. Forwarding contributes no new debit.
**PROPOSED · Private evidence.** For an obtained subject, each completed formation operand in a pending prefix and each operand at a reached formation quote, retain the producing Commit's paid witness or, for a bare structural return, the returning Q-CaseNone's resolved site, activation and visit. Preserve that origin through forwarding by selected bodies and let bodies and wherever the evidence is copied. A separately paid read has its own producing Commit.

At a reached written ordinary-call or application quote, each obtained argument position requires a designated earlier Commit of that argument's evaluation. Verify an injective assignment across all such positions in the run, including nested quotes and the final refused quote. Any assignment satisfying these obligations may witness the quote. Equality of references alone cannot discharge an assignment. A separately paid local that reads the held reference may supply its own Commit. A bare structural return and an implicit guard's reuse supply no new paid event. Where the required assignment cannot be verified, the offer at that quote stays outside this trial. [Earlier payment](CALL.md#prepayment-check) · [Application](FUNCTION-APPLICATION.md) · [Guard reuse](GUARDS.md)

## Rule and analysis binders with one spelling

A local denotes one resolved binder by its kind and components. A rule variable uses (definition, rule position, variable). An analysis payload binder uses (definition, analysis site, written arm position). Preserve that identity through the local read. If a mixed-binder input edition needs to distinguish the two for another reader, it may label their kinds and carry those components. The current untagged program reader diagnoses a spelling with two in-scope resolutions.

Use two separately keyed controls on the same graph. A rule of `d1` binds variable `b0` at rule position 0 to `option.1(3)`. Its analysis at `r0` reads that whole case as subject and enters the number-1 branch at written position 0. Only the branch local differs. Both possible identities print as `d1.r0.b0`.

| Control | Resolved branch local | Returned content |
|---|---|---|
| outer-rule-variable | rule-variable(d1,0,b0) | option.1(3) |
| inner-analysis-payload | analysis-arm(d1,r0,0) | 3 |

Bind each control to its resolved alternative when exchanging it. A display string cannot substitute for that binding. [Rule variables](MATCH.md#patterns)

The unambiguous replay inputs for these alternatives are in `2026-12-01-CODEX-C-TEXT-FIRST-I2-R1-SOURCE-RECHECK/cases`. In both, the rule variable is spelled `whole`. The branch local selects the rule variable in `10-outer-local.json` (SHA-256 `cfba4c0331c608bad2b3054747529ab5c1f4eb6907693f823cd3dac9392e6658`) and the analysis arm in `11-branch-local.json` (SHA-256 `c842e7bb44d6ca3d96b38c9caa82d7d2a4e3ebaa03a34bfcfc2774e279474d07`). The ambiguous-spelling input `09-ambiguous-local.json` (SHA-256 `4932866ab37c2c056e61e0f0717564bff46de243a9e1497ffd011ce79b4a0bdc`) exercises the current reader diagnostic.
