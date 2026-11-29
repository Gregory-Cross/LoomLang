# Tuple get on obtained operands

**SOURCE · Domain.** A *tuple* is several values in fixed positions; it never changes and is read by position (L01, proposed; the owner adopted the tuple as one of four basic kinds, decided). Its *arity* j is its number of fields. `get` and `length` are the two primitives on tuples (L02); their rule text and the primitive table are proposed (L03). A *position* is a natural that names one field. An *obtained* value is one an evaluated premise has already returned. The *built-in none* is `none`, the built-in `option.none` holding the empty tuple (L04, decided), case 0 of option (L05), written `option.0(⟨⟩)`. An *occurrence* is a written site in a definition; a *visit* counts reaches of that site within the run, starting at one. In `get(e₁, e₂)` the *tuple operand* is the first and the *position operand* the second; a *field slot* is the stored reference at one position of a tuple.

**SOURCE / PROPOSED · References and reads.** A node holds one value. Non-sequence nodes are equal exactly when their contents are equal (L06, decided). A reference names a node. A header holds validated metadata prepared at admission or paid construction, including a natural’s width and a tuple’s arity (L07). The trial also stores the kind in the header (PROPOSED). A backing read inspects payload content or derives a property from it. Reading a header or copying an obtained reference consumes no payload. Fetching a reference from a tuple’s field slot is a read of the tuple.

**SOURCE · Trial price.** Claude A chose G1, work 2+bits(i) and construction 0 for successful in-range get under the owner’s delegation. The choice applies to this trial and is revisable (L08).

**PROPOSED · Trial boundary.** Use the resolved programs, immutable natural inputs, complete admission maps and sole serial root scope in [Case inputs](CASES-GET-LENGTH.md). The profile is `b11-pair`. W and C are both required at export b. Admission and configuration precede the run; an absent required limit, or an offered handle outside the complete input map, gives the corresponding pre-entry report with no event sequence and no event projection. This trial supplies no ordering between two simultaneous pre-entry faults. All definitions are unmarked, the memo map is empty, optional reuse is off and no external interruption is scheduled. An operand obtained in this trial is a natural, a tuple or a case. Its *argument contribution* a(v) is the validated width of a natural, with bits(0) = 1; one for a tuple; and one for an operand whose content is the built-in none, however it was obtained (L09). Any other case has no argument contribution in this descriptor. [L10, L06, L11, L09, L04]

**PROPOSED · Admission.** For the resolved fragment in [Case inputs](CASES-GET-LENGTH.md), admission uses the program, its declarations and the admitted natural input to fix the form of each operand of a get before execution. This applies the field and payload rule in [Case formation](CASES-GET-LENGTH.md#selector-case) by analogy. A case other than the built-in none lacks an argument contribution. A missing operation row yields a pre-entry profile report naming the descriptor, operation occurrence and operand occurrence. It has no event, projection or primitive witness. An unpriced frontier is a judgment held on an explicit prerequisite. This admission rule is scoped to the supplied syntax. (L12, L09)

## Meaning

**SOURCE · Premises.** Evaluate the written operands in the current activation, first the tuple operand and then the position operand, including repeated occurrences (proposed). Each contributes its reference and the remaining allowance pair. An operand cut propagates at its original site and visit. Earlier charges stand and evaluation stops before the enclosing quote. (L14, L13, L16, L17, L11, L15)

**SOURCE · Result.** Let t and i be the obtained operands. `DISPATCH.md` fixes which page's rows apply to the operands' kinds; this page's rows apply when t is not a bytes value. For those operands the three branches below are exhaustive and exclusive.

1. **Wrong kind.** If t is neither a tuple nor a bytes value, or t is a tuple and i is not a natural, get gives the built-in none (L18, decided).
2. **Out of range.** If t is a tuple of arity j, i is a natural and i ≥ j, get gives a bare none (L19, decided).
3. **In range.** If t is a tuple of arity j, i is a natural and i < j, get gives the field at position i: the reference in t's field slot at i.

**SOURCE.** A read returning a stored none cannot be told by its result from an out-of-range read (L04, decided).

**SOURCE · Position base.** The owner chose zero as the position origin. This existing decision includes immutable rows. A tuple of arity j has positions 0 through j−1. (L20, L21, L22, L23)

## Transition

**SOURCE / PROPOSED · Paired instance.** Let the operands deliver references to t and i, with remaining pair K = (W,C). Read the kinds of both operands, and the width of each operand that is a natural, from their validated headers. On every route the quote is

    q = (a(t) + a(i) + 1, 0).

**SOURCE · Quote.** On the wrong-kind and out-of-range routes this is the source's edge charge, "An edge result is charged its arguments and one" (L04, proposed), with zero construction for an edge that selects the already admitted none (L26, proposed). On the in-range route it is the trial price, which keeps the zero construction the source proposes for a selected tuple field (L27, proposed). WorkCheck tests a(t)+a(i)+1 against W; the construction test 0 ≤ C holds for every admitted C.

- If W < a(t)+a(i)+1, the event is refused for work. The record keeps the checked kinds, the widths the quote used, the requested pair, the balances before the attempt, the work deficit a(t)+a(i)+1−W and the construction deficit 0, and it marks the position check and the result source unreached. No hold is taken, and nothing is staged, debited or selected. The attempted event's debit is zero on both axes, and the cumulative debit of the paid prefix stands.
- Otherwise hold q and take one of three paid routes. **Wrong kind:** stage the admitted none's reference; no position check runs. **Out of range:** run the position check, which finds i ≥ j, then stage the admitted none's reference; no field slot of t is read. **In range:** run the position check, which finds i < j, then stage the reference in t's field slot at position i. On each route commit q, the staged reference and the mandatory record together, and settle to (W−a(t)−a(i)−1, C).

**PROPOSED.** Get constructs nothing on any route. [L28, L17, L29, L12, L27, L07, L30, L09, L19, L18, L04, L26]

**INFERENCE · Quote inputs.** The quote inspects headers and consumes no payload. It uses both kinds and the width of each natural operand, including both widths when both operands are natural. A tuple contributes one regardless of arity. The formula applies before the work test on every route. The paid position check performs any required value-dependent comparison under the hold. (L07, L31, L09)

**PROPOSED · Administrative bound.** The source requires that "The elementary check of the invoice itself has a separate, proved, terminating space and effort bound on the admitted metadata and grant widths, including the very first refusal" (L31, proposed). Here the check decodes a fixed number of header fields: two kinds and at most two widths. Let m ≥ 1 bound the bit lengths of both contributions and of W. Then a(t)+a(i)+1 and its comparison with W fit in m+2 bits. The check runs even on a refusal. This bounds administrative work only: a logical price gives no host-time or slot-access performance guarantee.

**PROPOSED · Position check.** Under the hold, the position check decides whether i < j and, in range, locates the field slot. It reads the arity j from t's header. If j = 0 or bits(i) > bits(j), the headers alone show i ≥ j: the check needs no digit of i, and reading i is permitted but not required. If j > 0 and bits(i) < bits(j), the headers show i < j, but the check still reads the value of i to locate the slot. If j > 0 and bits(i) = bits(j), the check reads the value of i to decide. It never reads the content of a field, and it reads no field slot when i ≥ j. [L07, L31]

## Equal content

**SOURCE / PROPOSED · Reference identity.** Equal non-sequence contents share a node (L06, decided). Get selects an existing reference. Equal returned content alone determines neither the source of the reference nor the debit or remaining balances. The private record retains the actual route, operand origins and slot access where reached. Physical node sharing is outside both allowances. (L27, L04)

## Price and evidence

**SOURCE · Price classification.**

| Edge or rule | Class | Source |
|---|---|---|
| Get on a wrong kind: t neither a tuple nor a bytes value, or t a tuple and i not a natural, both operands with a contribution | Candidate awaiting review, used as the `b11-pair` trial price (a(t)+a(i)+1, 0) | L18 (result, decided); L04 edge charge and L26 zero construction (proposed); L09 contributions (proposed) |
| Get out of range: t a tuple of arity j, i a natural, i ≥ j | Candidate awaiting review, used as the trial price (a(t)+a(i)+1, 0) | L19 (result, decided); L04, L26, L09 (proposed) |
| Get in range: i < j | Specified trial price (2+bits(i), 0), a delegated owner choice tracked for revisit | L08; L27 zero construction for a selected field (proposed) |
| Get with an operand that is a case other than the built-in none | Absent row under this descriptor: a pre-entry profile report | L12, L09 (proposed); operand admission in [Case formation](CASES-GET-LENGTH.md#selector-case) by analogy |
| Positions from zero | Adopted for immutable rows under the owner’s position-origin decision | L20, L21, L22, L23 |
| Imported operand events | As [Operand rules](CASES-GET-LENGTH.md#operand-rules) lists them | Trial operand rules |

**PROPOSED · Private record.**

| Item | All routes |
|---|---|
| Domain and prerequisites | Two obtained operands with argument contributions, in written order; the route is fixed by their kinds and, for a tuple and a natural, by i < j |
| Edge | On payment, record which of the three routes ran. A refusal ends at WorkCheck. |
| Rate and unit | Work a(t)+a(i)+1 units; construction 0 cells |
| Quote-time inputs and bound | The kinds of both operands and the width of each natural operand, from headers; m+2 bits per quote integer, with m bounding both contributions and W |
| Funded size pass | None. The position check is a value check under the hold, not a size pass |
| Temporary reservation | None beyond the hold of q and the mandatory record |
| Exact construction | 0: the result is an existing reference |
| Refusal evidence | WorkCheck refusal: the checked kinds and widths, requested (a(t)+a(i)+1, 0), the balances before the attempt, deficits (a(t)+a(i)+1−W, 0), the site and visit; the position check and the result source unreached |
| Observer | Ordinary and linked-exact, below |

**INFERENCE · Structural steps.** Forwarding an obtained value, propagating a return or a cut, and returning the root's value introduce no priced event. None of these conclusions assigns zero to an unspecified primitive tariff. [L14, L17]

**PROPOSED · Resource and origin.** The quote uses the row, the two kinds and at most two validated widths. A paid get stages one reference and reserves the mandatory record privately; staging and record capacity are reserved only after the work test passes. Physical node space, record backing and clean host-stop qualification need their own evidence. A returned value or a self-reported counter alone cannot show which route ran or which field slot was read. [L29, L07, L30]

## Access discipline

**PROPOSED.** For a build that claims a read discipline for backing reads, each phase's reads of each operand are required, permitted or forbidden. A permitted read is a permission, not a minimum: a record may contain it or not, and two records that differ only in permitted reads agree for this discipline. [L07, L31]

| Phase | Tuple operand t | Position operand i |
|---|---|---|
| Quote and WorkCheck, including the whole refusal | None: header only | None: header only |
| Paid wrong kind: hold, stage the admitted none, Commit | None | None |
| Paid position check, j = 0 or bits(i) > bits(j) | None: the arity is in the header | **Permitted, not required:** read the value of i |
| Paid position check, j > 0 and bits(i) ≤ bits(j) | None | **Required:** read the value of i |
| Paid stage, in range | **Required:** exactly one field slot, at position i | None |
| Paid stage, out of range | None | None |
| Commit | None | None |

**PROPOSED.** Forbidden on every route: reading the content of any field, the selected field included; reading a field slot other than the one at position i; and reading any field slot when i ≥ j.

## Fragments and projections for this trial

**PROPOSED · Complete private fragment grammar.** A fragment is one logical step in the evidence for a reached event. The table gives each reached event's entire ordered sequence. A hold is reserved credit, available for this event alone. Checked and staged content is private until Commit publishes it with the debit and the mandatory record. A refused get has not established its route, so its two fragments are the same on every route. [L28, L29, L07, L31, L30]

| Reached event | W insufficient | Paid |
|---|---|---|
| Get on a wrong kind | Quote → WorkCheck | Quote → WorkCheck → hold → stage the admitted none → Commit |
| Get out of range | Quote → WorkCheck | Quote → WorkCheck → hold → position check → stage the admitted none → Commit |
| Get in range | Quote → WorkCheck | Quote → WorkCheck → hold → position check → stage the field slot's reference → Commit |

**PROPOSED · Settlement.** WorkCheck is terminal on refusal. No hold is taken, so live and released holds are empty and there is no release fragment. The attempted event's debit is zero on both axes, the cumulative debit of the paid prefix stands, the balances stay as they were before the attempt, and the original site and visit are kept. On a paid route the hold reserves q without changing the cumulative debit. Commit increases the cumulative debit by q and leaves (W−a(t)−a(i)−1, C) available, with no credit outstanding. Commit is the last semantic fragment: there is **no postcommit release fragment**. This trial has no host interruption. [L17, L29, L12, L07, L30]

**PROPOSED · Composition.** The operands’ events and their fragments precede the get quote in written order. The result forwards to the parent or out of the root with no extra event. Apply the operand rules in [Operand rules](CASES-GET-LENGTH.md#operand-rules). (L14, L17, L15)

**PROPOSED · Evidence.** Bind the program, definition, occurrence, visit, activation, prior prefix, requested pair, effective balances, ordered fragments, hold, debit and settled balances. Bind the resolved sources of both operands in order even when they refer to one node. At payment record the route, actual required and permitted reads, and the source of the returned reference. At refusal record the checked kinds and widths, request, balances and deficits. Mark the position check and result source unreached. A cut in an operand keeps that operand’s witness. Public projections, event coverage and private access evidence are checked separately. (L29, L12, L07, L30)

**SOURCE / PROPOSED · Observations.** Use the two projections in [Case inputs](CASES-GET-LENGTH.md). The private route, result source, accesses, stop site and visit, request, deficits, holds, phases, node sharing and cumulative account are outside the ordinary observation. Linked-exact adds the selected debit and available pair under [linked-exact sampling](LINKED-EXACT.md). (L32, L33, L34, L29, L12)
