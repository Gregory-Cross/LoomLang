# Ordered evaluation of written arguments

**SOURCE · Meaning.** An argument list is a sequence of written expression occurrences. An *obtained reference* names the value already supplied by one occurrence. The reference run evaluates arguments left to right in call-by-value order. Repetitions remain separate positions. Binders identify values in their own activations. [D1128–37, D1142, D1848, D1850, D1854, D1858]

**PROPOSED · List judgment for `b3-pair`.** Start with the caller’s binder map, reference state, balances and committed prefix. The empty list delivers the empty vector and that same state. For a nonempty list, evaluate its head under the current state. On return append the obtained reference and its paid event reference in that position, then evaluate the tail under the returned state, balances and prefix, in the caller’s scope. An obtained leaf contributes its own read Commit. A returned call contributes its own call Commit and a returned let carries the event of its body under CALL’s rule. A nested callee has its own frame. Its return resumes the pending argument position. After the last argument, deliver the full ordered vector and its event references to the enclosing call for the run-wide prepayment check. On a cut in any child, preserve all earlier committed events, stop at that child’s original site and visit, and propagate the visible primary axis. Subsequent argument positions, the enclosing call event and its body are unreached. No rollback of earlier commits occurs. [D1128–37, D1848–58, D1866, D1925–27]

**INFERENCE · Composition law.** Write L(xs, K, s) for the ordered list judgment in a fixed caller activation. L([], K, s) returns ([], K, s) with an empty fragment list. If the head returns (v, K₁, s₁) with fragments H₁ and L(tail, K₁, s₁) returns (vs, K₂, s₂) with H₂, then the whole list returns (v :: vs, K₂, s₂) with H₁ followed by H₂. If the head cuts, the result is that cut and its fragments. If the tail cuts, return that cut with H₁ followed by the reached tail fragments. Carry an ordered paid event reference for each completed argument position. These references accompany the vector as private evidence for Quote. D1848–50 and D1854–58 supply the thread of state and balances.

**INFERENCE · Occurrence and identity.** Use a fresh visit for an event each time its own site is reached. A repeated argument with the same binder still occupies two positions and its two written reads are evaluated separately. Two syntactically separate calls are evaluated separately in this trial. If one call’s result is bound by a let and later read twice, evaluate the initializer once and evaluate each written local in the extended environment. Keep the ordered reference vector even if both positions point to one node. The conditions on optional reuse in D1144–52 are outside this fixed schedule. [D1142–54, D1846–52, D1860, D2483]

**SOURCE / INFERENCE · P1 classification.** The list judgment composes D1854’s child judgments. Traversing list links, appending obtained references and delivering the vector are structural within that judgment. They add no priced occurrence. Entry and both read events use the specified candidate (1,0) row at D1958, D1962 and D1970. Every ordinary call uses the trial pair q(k) = (1,0), with the adopted positive-arity work rate and the prepayment check in CALL. A written tuple constructor would instead use its own rule and price. D1927 places any missing required price at profile refusal before execution at proposed standing. [D1850, D1854–58, D1862, D1888, D1946, D1962–63]

**PROPOSED · Private sequence.** Concatenate exactly the fragment lists of reached children, in written order. The list itself emits the empty fragment list. There is no synthetic successful event for a partly evaluated vector and no additional cleanup, release or return fragment at the parent on a child cut. Preserve, as recoverable evidence, the caller activation, completed positions with their references and the current position at a stop. Resolved program links and preceding committed records can establish these fields. [D1850, D1854–58, D1866, D1925–27]

**PROPOSED · Scope.** Use the programs, admission table, initial state and serial schedule in [B3 case inputs](CASES-CALL-LET-ARGS.md). No optional reuse, memo hit or host interruption is selected. Only the effects named in the common trial contract below enter the public projection. [D643–58, D1142–52, D1915–19]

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

> D1128 · It is call by value: the arguments of an operation run before it, left to right.

> D1850 · Each written occurrence runs once, left to right, including repeated arguments.

> D1850 · Earlier argument events keep their charges, state and observable prefix when a later event cuts.

> D1866 · A cut from a premise propagates at its original occurrence.

> D1962 · | Top entry, local read, literal read, ordinary call after its argument, or completed eligible memo hit | $1$ per indicated event. Body entry is not charged a second time for the same call. | $0$ |
