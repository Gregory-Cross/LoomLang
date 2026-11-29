# Tuple formation on obtained fields

**SOURCE · Domain.** A *tuple* is several values in fixed positions; it never changes and is read by position (D1994, proposed; the owner adopted the tuple as one of four basic kinds, decided). Its written form is `tuple(e, .., e)` (D1834). A *field* is one written position. An *obtained* value is one an evaluated premise has already returned. A *node* holds a value, and for values that are not sequences two nodes are equal exactly when their contents are equal (D1846, decided). P-Tuple is DESIGN's rule for this form (D1862, proposed; built in the partial milestone B profile). An *occurrence* is a written site in a definition; a *visit* counts reaches of that site within the run, starting at one.

**PROPOSED · Trial boundary.** Use the resolved programs, immutable natural inputs, complete admission maps and sole serial root scope in [fixed case inputs](CASES-TUPLE-CASE.md). The profile is `b4-pair`. W and C are both required at export b. Admission and configuration precede the run; an absent required limit, or an offered handle outside the complete input map, gives the corresponding pre-entry report with no event sequence and no event projection. This trial supplies no ordering between two simultaneous pre-entry faults. All definitions are unmarked, the memo map is empty, optional reuse is off and no external interruption is scheduled. A field obtained in this trial is a natural, a tuple or a case. The *built-in none* is `none`, which DESIGN decides is `option.none` holding the empty tuple (D2054, decided): by content it is the one node holding `option.0(⟨⟩)` (D1846, decided), whether an earlier step selected the admitted value or built it with `option.0(tuple())`. A field whose content is the built-in none has contribution one; a field that is any other case has no row under `b4-pair`: see [CASE.md](CASE.md), section on argument forms. [D654, D1846, D1862, D1898, D1958, D2054]

## Transition

**SOURCE · Premises.** Evaluate the written fields in order, in the current activation, repetitions included. Each successful field contributes its obtained reference and the updated pair. A cut in a field propagates from its original site and visit, and later fields are not reached. [D1862, D1864, D1866, D1898]

**PROPOSED · Paired instance of P-Tuple.** Let the fields deliver the references v₁, …, vⱼ in written order, with remaining pair K = (W,C). For each field let a(vᵢ) be its *argument contribution*: the validated width of a natural, one for a tuple, and one for a field whose content is the built-in none, however it was obtained. Let s = a(v₁) + … + a(vⱼ), counting each position separately even when two positions hold the same node. Quote q = (s+j+1, j+1). PairCheck is one recorded fragment that runs DESIGN's order: first the work test against W; then, with the exact construction size the header gives, the construction test against C; and only when both pass, the hold. No hold is taken before both tests pass. If the work test fails, the event is refused with work as the primary axis; if only the construction test fails, it is refused on construction. On either refusal nothing is held, staged, debited or built, and the record keeps both deficits, max(0, s+j+1−W) and max(0, j+1−C). If both components pass, hold q, stage one header and j slots in position order, each slot referring to its field's node, and commit q, the value and the mandatory record together. The returned reference is the node holding ⟨v₁, …, vⱼ⟩. j = 0 forms the empty tuple ⟨⟩ at q = (1,1). [D1846, D1848, D1862, D1888, D1900, D1927, D1941, D1946, D1952, D1956, D1958, D1963, D2054]

**INFERENCE · Quote inputs.** The quote reads j from the resolved occurrence and s from the obtained fields' validated size metadata, accumulated in bounded frame fields as each field is obtained. Construction j+1 is the exact size from the header. The quote needs no digit or payload-body scan. The header-known size needs no sizing pass or provisional work-only hold. If both tests pass, reserve the full pair, private workspace and mandatory record capacity before staging. [D1927, D1935, D1941, D1952, D1972]

**INFERENCE · PairCheck order.** D1952 orders the work check before the construction check and joint commitment. D1927 permits the exact construction amount from the header to be retained on a work refusal. The trial records these checks in one PairCheck fragment, with work primary and both deficits retained. Take the full hold after both checks succeed. [D1927, D1952, D1956]

## Equal content: the interning rule lives here

**SOURCE.** Equal contents share one node (D1846, decided). A construction pays on every occurrence, even if its content is already interned (D1946, decided). The tuple pays for every slot, including two references to the same child, and its children paid at their own construction events (D1946, proposed).

**PROPOSED · Rule for `b4-pair`.** A paid tuple formation whose content equals a node already held commits its full quote and returns that node's reference. Whether a build allocates and then merges, or finds the node first, is private physical behavior, outside both allowances. No observer at export b distinguishes a fresh node from an interned one. [CASE.md](CASE.md) applies this section to case formation unchanged. [D1846, D1935, D1946]

## Price and evidence

**SOURCE · P1 classification.**

| Edge | P1 class | Source |
|---|---|---|
| Tuple formation of natural, tuple and built-in none fields | Candidate awaiting review, used as the `b4-pair` trial price | D1963 under D1958, proposed; D1958 calls these candidate paired prices for a new reference profile |
| Tuple formation with a field that is a case other than the built-in none | Absent row under this descriptor; its general contribution stays open, an owner matter | D1958; [CASE.md](CASE.md) |
| Top entry, pooled literal and entry-parameter read | Specified trial price (1,0) on the installed batch 2 pages. The same price for a let-bound or callee-parameter read is a conditional batch 3 extension in this trial. | D1962 and the relevant ENTRY, LITERAL and LOCAL scope |
| Ordinary unary call on its obtained argument | The composed trial uses the installed ordinary-call transition. The unary rate is one work unit with its argument prepayment check. Zero construction is the paired trial convention. | D1854, D1962 and batch 3 R3 CALL |
| Let | P-Let is the governing equation. In this trial the installed structural transition applies to tuple-valued bindings and adds no event or fragment. | D1860, decided; batch 3 LET |

**INFERENCE · Structural steps.** Forwarding an obtained value, transfer into a called body and propagating a return or a cut introduce no priced event. None of these conclusions assigns zero to an unspecified primitive tariff. [D1854, D1860, D1888]

**PROPOSED · Resource and origin.** The quote uses the row, the arity and the accumulated contribution sum. The frozen programs have at most two fields per tuple. A paid formation stages one header and j reference slots and reserves the mandatory record privately. Physical node space, interning tables, record backing and clean host-stop qualification need their own evidence. A diagnostic probe should observe real backing access, with a positive control on the same route where the implementation actually reads. A returned value or a self-reported counter alone cannot show which event ran or whether a node was shared. [D1925, D1952, D1956]

## Fragments and projections for this trial

**PROPOSED · Complete private fragment grammar.** A fragment is one logical step in the evidence for a reached event. The table gives each event's entire ordered sequence. A hold is reserved credit, available for this event alone. Staged content is private until Commit publishes it with the debit and the mandatory record. [D1848, D1925, D1952, D1956, D1962, D1963]

| Reached event | Pair insufficient | Pair affordable |
|---|---|---|
| Tuple formation | Quote → PairCheck | Quote → PairCheck → hold → stage header and slots in position order → Commit |

**PROPOSED · Settlement.** PairCheck is terminal on refusal. No hold is taken, so live and released holds are empty and there is no release fragment. Both debits are zero, the paid prefix stands, the balances stay as they were before the attempt, and the original site and visit are kept. On an affordable event the hold reserves q without changing the cumulative debit. Commit increases the cumulative debit by q and leaves (W−s−j−1, C−j−1) available, with no credit outstanding. Commit is the last semantic fragment: there is **no postcommit release fragment**. Reclaiming physical scratch may be instrumented privately. This trial has no host interruption. [D1888, D1925, D1927, D1952, D1956]

**PROPOSED · Composition.** A field’s events and fragments precede the tuple’s quote in written order. In this B4 trial a unary ordinary call evaluates its one argument in the caller. When that argument returns, quote (1,0) at the caller’s site and visit. Bind position 1 to the earlier paid event of its evaluation. A local read supplies its own Commit. Require distinct assigned events across reached call quotes in the run, including a refused quote. If work is short, stop at WorkCheck before any hold or binding. On payment, hold the pair and stage the resolved parameter binding. Commit the binding, debit and record and enter the body in a fresh activation with the settled pair. Forward the body’s obtained reference without a second entry or return debit. For a let, evaluate its initializer once. On return, bind the obtained reference at the resolved let site in the same activation and run the body with the initializer’s remainder. Retain its lexical source, activation, reference and prefix position. Discharge the binding on leaving scope. The extension and exit add no event or fragment. Each written read of a callee parameter or let binder uses the trial (1,0) and records its resolved source. An argument or initializer cut prevents the enclosing quote or let extension respectively. An enclosing expression propagates a child cut at its original occurrence with its paid prefix. [D1854, D1858, D1860, D1862]

**PROPOSED · Evidence.** Bind each event to its program, definition and occurrence, visit, activation, the resolved source identities of its fields, prior prefix, requested pair and effective balances, ordered fragments, hold, staged header and slots, terminal record, debit and settled balances. Include the node returned at Commit. A cut in a field keeps that field's witness. No event here appends a semantic request or trail item, or changes holdings. Check actual origin and missing-event coverage separately from comparison of the public fields. [D1925, D1927, D1956]

**SOURCE / PROPOSED · Observable record.** D643 to D651 give the ordinary public fields and per-boundary opt-in. At export b the ordinary projection is the returned value in the result slot, written as its full content in field order, **or** the allowance stop with its primary axis in the stop slot, together with empty public actions and empty later-readable state. The other slot is absent. A refusal inside a field, or at an inner tuple, propagates and projects the same axis at the outer expression. Linked-exact adds exactly two fields: the selected event's debit, and the available pair after its commit or after run-stop cleanup. Each start fixes the selected site and visit. A refused or unreached selection in an admitted run has selected debit (0,0). A pre-entry report has no event projection under either observer. The stop site and visit, requested pairs, deficits, holds, phases, bindings, node sharing, cumulative and latest debit stay private. [D643, D651, D1200, D1925, D1927; installed ENTRY]

## Governing DESIGN passages

**SOURCE.** The following DESIGN excerpts give the cited principles and keep their original standing.

> D1862 · (P-Tuple) If $\vec e \Downarrow^{k \to k_1} \vec v$ and $k_1 \ge c_{\mathsf{tup}}(\vec v)$, then `tuple(e, ..)` $\Downarrow^{k \to k_1 - c_{\mathsf{tup}}(\vec v)} \langle \vec v \rangle$.

> D1900 · For a tuple of $j$ obtained fields, $s$ sums their argument parts, counting each position even if its node is shared.

> D1941 · | Tuple of $j$ obtained fields | $1+j$, including one slot at every position |

> D1946 · A construction pays on every occurrence, even if its content is already interned, happens to equal an operand, or dies at once.

> D1946 · The tuple in an expression pays for every slot, including two references to the same child. Its children paid at their own construction events.

> D1958 · For naturals use their digit counts. For the argument contribution of an obtained tuple or the built-in none use one.

> D2054 · `none` is the built-in `option.none` holding the empty tuple.

> D1963 · | Form a tuple of obtained fields | $s+j+1$ | $j+1$ |

> D1956 · A successful event commits the exact pair, value or mutation and mandatory record together.
