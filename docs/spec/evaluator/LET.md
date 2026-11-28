# Core let, binding and forwarding

**SOURCE · Meaning.** A core let has an initializer, a resolved binder and a body. An *environment* maps the binders in scope to obtained value references within an activation. P-Let evaluates the initializer, binds its value, and evaluates the body from the remaining balance. D1860 marks P-Let decided. D2474 decides that the body belongs to the enclosing use-once scope and leaves the general record, checking and inlining contracts open. D2477–83 give the proposed source-level account in §21.4. [D1142, D1832–33, D1860, D2474–83]

**PROPOSED · Paired instance.** With caller environment η, evaluate the initializer with the incoming state and balances. An initializer cut propagates its original site, visit, primary axis and prefix. The body has not started and the binder has no obtained value. On initializer return v with state s₁ and balances K₁, extend that same activation’s environment by the resolved let-binder identity mapped to the immutable reference v. Evaluate the body in the extension from s₁ and K₁. Discharge the lexical binding on leaving its scope. Propagate the body’s obtained return or its original cut together with its state and balances. Initializer evaluation occurs even if the body never refers to the binder. Let extension neither queries the value payload nor creates a new node or activation. Keep distinct bindings when display names coincide. [D1846–50, D1860, D1866, D1888, D2477–85]

**INFERENCE · Composition law.** If the initializer returns (v, K₁, s₁) with fragments H₁ and the body under η[x ↦ v] returns (r, K₂, s₂) with H₂, the let returns (r, K₂, s₂) with H₁ followed by H₂. A terminal cut from the body retains that same concatenation and its original reason. An initializer cut returns its own fragments directly. The extension observes lexical scope on both paths. [D1848–50, D1860, D1866, D2477–83]

**INFERENCE · Reads and repetition.** A written local in the body selects the already-bound reference by its resolved binder. Its own P-Var read is a reached event each time the occurrence runs. It does not rerun the initializer. The trial extends the installed entry-parameter LOCAL rule to callee parameters and let binders. Calling a function inside a let still creates the ordinary call activation. A let must retain any existing call’s reference activation if it is later used in a lowering. This trial exercises evaluation of the source core let and makes no lowering claim. [D1142–52, D1850–54, D1860, D2474–83]

**SOURCE / INFERENCE · P1 classification.** P-Let threads the entire remaining pair through the lexical extension. Extension, forwarding, discharge and propagation are structural and introduce no separate event. Top entry, literal and local reads keep the D1962 candidate (1,0) row. An ordinary call in the initializer or body uses the trial pair q(k) = (1,0), with the adopted positive-arity work rate and the prepayment check in CALL. D1888 gives returning an obtained value no event at proposed standing. D1927 treats a missing required price as a profile refusal before execution at proposed standing. [D1850–60, D1888, D1927, D1946, D1958, D1962, D1970]

**PROPOSED · Private sequence.** Concatenate initializer fragments and, if the initializer returned, the reached body fragments. The binding transition, forwarding and lexical exit each contribute the empty fragment list. The initializer’s obtained result and the resolved let site establish the extension privately. When a let result is obtained as a call argument, use the body’s result-producing event under CALL’s assignment rule. The let binding itself supplies no paid event. A later body read carries the resolved binder and its bound reference from that extension. On a propagated stop the enclosing let emits no additional cleanup or release. These logical fragments describe this trial’s evidence. General let record layout and inlining remain open. [D1860, D1866, D1925–29, D2474–83]

**PROPOSED · Scope.** Use the natural-valued programs, unmarked definitions, fixed selection, serial root and two linked observer runs in [B3 case inputs](CASES-CALL-LET-ARGS.md). Let nodes never change the public contract. [D643–58, D1850–60]

## Fragments and projections for this trial

**PROPOSED · Common leaf transitions.** Entry is the installed trial P-Top applied to the already admitted handle at the unary top definition. At Commit bind that parameter to its immutable reference. A paid literal selects its pooled node through the resolved literal occurrence. A paid local selects its bound reference in the current activation; the resolved target is either a formal parameter or an enclosing let binder. On work refusal none of those bindings or selections is published. The (1,0) prices for top entry, literal and local read retain their candidate standing, and P-Top remains a trial rule. [D1846–54, D1898, D1946, D1962, D1970; installed ENTRY, LITERAL and LOCAL]

**PROPOSED · Complete private fragment grammar.** A fragment is one logical step in the evidence for a reached event. The arrows below give the entire ordered list. At Quote the entry and both read events use their candidate b3-pair row. An ordinary call uses the trial pair q(k) = (1,0) and carries the prepayment assignment specified in CALL. WorkCheck compares the work invoice with the pre-attempt W. The construction test for these rows is constant and has no size pass. A hold reserves credit for this event. The staged binding or reference remains private until Commit publishes it with the debit and mandatory record. [D1848–58, D1925–29, D1952–56, D1962]

| Reached event | W insufficient | Pair affordable |
|---|---|---|
| Top entry | Quote → WorkCheck | Quote → WorkCheck → hold → stage entry binding → Commit |
| Literal read | Quote → WorkCheck | Quote → WorkCheck → hold → stage pooled reference → Commit |
| Local read | Quote → WorkCheck | Quote → WorkCheck → hold → stage resolved binding’s reference → Commit |
| Ordinary call | Quote → WorkCheck | Quote → WorkCheck → hold → stage ordered parameter bindings → Commit |

**PROPOSED · Settlement.** The call’s adopted work rate and its trial construction cost give (1,0). Entry and the two reads have the candidate pair (1,0). WorkCheck ends the refusal branch at pre-attempt (0,C) with exact deficits (1,0). Live and released holds are empty, both debits are zero, and the paid prefix survives. Retain the limiting root, original site and visit, unchanged balances and visible work axis. On an affordable event at (W,C), W ≥ 1, hold (1,0) while the cumulative debit stays fixed. Commit consumes the hold, increases the cumulative debit by (1,0) and leaves (W−1,C) available. Commit ends the semantic fragment list with outstanding hold (0,0). Physical scratch reclamation has private instrumentation only. [D1888, D1925–29, D1952–56, D1962]

**PROPOSED · Evidence.** Bind each event to its program, definition and occurrence, visit, activation, resolved source identities, prior prefix, requested pair and effective balances, ordered fragments, hold, stage, terminal record, debit and settled balances. Include the binding created or reference selected at Commit. For a reached call quote retain or recover the ordered earlier-event assignments. A cut in a premise keeps the original witness. No event here appends a semantic request or trail item, or changes the held use-once account. Check actual origin and missing-event coverage separately from comparison of the public fields. [D1850–58, D1866, D1925–29, D1956; frozen b3-pair contract]

**SOURCE / PROPOSED · Observable record.** D643–51 give the ordinary public fields and per-boundary opt-in. In this trial the ordinary projection at b is the returned natural in the result slot **or** the allowance stop with its primary axis in the stop slot, together with empty public actions and empty later-readable state. The other slot is absent. A propagated work refusal therefore projects a **work stop**. Linked-exact includes that identical ordinary projection, the debit of the selected event and the available pair after its commit or after run-stop cleanup. The start fixes the same selected site and visit in each comparable run. A refused or unreached selection in an admitted run has selected debit (0,0). A pre-entry report has no event projection under either observer. The first unpaid site, axis deficits, holds, phase, bindings, cumulative and latest debit stay private unless already part of those expressly listed fields. The trial buys no separate held-value disposition. [D643–58, D1200–03, D1925–29; installed ENTRY L26–36 and frozen b3-pair contract]


## Governing DESIGN passages

**SOURCE.** Current DESIGN SHA-256 `6439d9cfb70cfb02457ba06a90cfea999b7535bf9ae063cd131bd18c2fa8870a`. Line numbers and exact excerpts follow.

> D1860 · (P-Let) If $e_1 \Downarrow^{k \to k_1} v_1$ and $\eta[x := v_1] \vdash e_2 \Downarrow^{k_1 \to k'} r$, then `let x = e1; e2` $\Downarrow^{k \to k'} r$. `[decided]`

> D1850 · Forwarding a result or binding an obtained value constructs nothing.

> D1888 · Returning an already obtained value adds no event.

> D2483 · A source core let begins no activation: $b$ runs in the activation of the scope the let stands in.

> D1962 · | Top entry, local read, literal read, ordinary call after its argument, or completed eligible memo hit | $1$ per indicated event. Body entry is not charged a second time for the same call. | $0$ |
