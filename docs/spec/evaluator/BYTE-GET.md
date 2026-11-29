# Get on a bytes value

**SOURCE · Domain.** An *octet* is a natural from 0 through 255. A *bytes value* is a finite sequence of octets. Its length j counts octets. The position i of an octet counts from zero. An *obtained value* is the result of a completed premise. A *node* holds one value, and a *reference* identifies that node. An *occurrence* is a written site in a definition. A *visit* counts its reaches in the run, starting at one.

**SOURCE / PROPOSED · Trial.** A *header* is validated metadata prepared at admission or paid construction, including the kind, the width of a natural and the length of a bytes value. A *backing read* inspects payload or derives a fact from it. The [common account](CASES-BYTES.md#account-and-dispatch) defines the contribution a(v), grant, hold, settlement and operand dispatch. The owner chose contribution one for bytes of every length in this trial. Write bits(n) for a natural's binary digit count, with bits(0)=1.

## Meaning

**SOURCE · Premises.** Obtain the written operands in order, first the value t and then the position i, including repeated occurrences. Each premise supplies a reference and the remaining pair. A cut in an operand propagates at its original site and visit, retaining earlier charges. The enclosing get then has no quote. The first operand's obtained kind determines the row. For tuple and wrong-kind rows outside this page's domain, use the [common dispatch](CASES-BYTES.md#dispatch).

**SOURCE · Result.** For a bytes value t of length j and an obtained position operand i:

1. A position of a wrong kind selects the admitted none.
2. A natural i ≥ j selects the admitted none.
3. A natural i < j produces the natural tᵢ at position i.

The built-in none is option.0(⟨⟩), a case over the empty tuple distinct from natural zero. The equations are decided. The following quote and access clauses apply at trial standing.

## Transition

**PROPOSED · Header class.** For a natural position the quote classifies the operands from their headers alone:

- *outside by headers*: j = 0, or bits(i) > bits(j);
- *inside by headers*: j > 0 and bits(i) < bits(j);
- *equal widths*: j > 0 and bits(i) = bits(j).

**INFERENCE.** Outside by headers implies i ≥ j, and inside by headers implies i < j, because 2^(bits(j)−1) ≤ j < 2^bits(j) for j > 0. At equal widths either branch can hold.

**PROPOSED · Quote.** Let the operands deliver references to t and i, with remaining pair K = (W,C). Read both kinds, the length j of t and, if i is a natural, its width, from the validated headers. The quote reads no octet and no digit.

- **Position of a wrong kind.** Quote q = (w, 0) with w = a(t)+a(i)+1. The proposed edge work charges the arguments and one. Selecting the admitted none uses zero construction.
- **Natural position.** First quote w = a(t)+a(i)+1 work. This is the outside edge price in every header class. An inside finding under the first hold triggers a second quote for 8 more work, so the inside branch requests w+8 in all. The extra work reserves the upper bound bits(255)=8 for the natural that the event may produce. The construction request is zero on the outside branch and bits(tᵢ) on the inside branch. Both work quotes precede the octet measurement on the inside branch.

**PROPOSED · Phases.**

1. **First WorkCheck.** If W < w, the event is refused for work. No hold is taken, and no backing read, staging, debit or selection occurs. The record keeps the checked kinds, the length and width the quote used, the header class, the requested work w, the work deficit w−W, the balances before the attempt, and the construction evidence below. The position check, the size pass and the result source are unreached. The attempted event's debit is zero on both axes, and the cumulative debit of the paid prefix stands.
2. **Position of a wrong kind, paid.** If W ≥ w, hold (w,0), stage the admitted none's reference, and commit (w,0), that reference and the mandatory record together. No position check runs. Settle to (W−w, C).
3. **Natural position, paid work.** If W ≥ w, hold (w,0) and run the position check, which decides whether i < j.
   - **Outside.** Stage the admitted none's reference and commit (w,0), the reference and the mandatory record together. No octet is read. Settle to (W−w, C).
   - **Inside.** The second quote requests 8 more work units, and the second WorkCheck tests w+8 against W. If W < w+8, the event is refused for work: record the position check's finding, the requested work w+8, the work deficit w+8−W, the balances before the attempt and the construction evidence below, then release the first hold and commit nothing. Otherwise hold the 8 and make the size pass: read the one octet tᵢ and measure c = bits(tᵢ). Then the ConstructionCheck compares c with C. If C < c, the event is refused for construction: record the requested pair (w+8,c), the deficits (0, c−C) and the exact c with its provenance, the size pass, then release both work holds and commit nothing. Both balances and the prefix stay as they were. Otherwise hold the construction c, which completes the pair (w+8,c), stage the natural tᵢ, and commit (w+8,c), the natural and the mandatory record together. Settle to (W−w−8, C−c).

**SOURCE / PROPOSED · Ordering.** The decided funding order is work, exact size and joint commit. The chosen trial holds the first work request before reading a position and holds the added 8 before the exact size pass. Failure to fund either axis releases the outstanding provisional holds and commits neither debit.

**PROPOSED · Construction evidence on a work refusal.** The size pass is unreached. At the first WorkCheck let S be the construction requests the quote's evidence allows. Use S={0} for a wrong kind or a natural outside by headers, S=[1,8] for a natural inside by headers, and S=[0,8] at equal widths. The intervals contain integers. The second WorkCheck has established i<j and uses S=[1,8]. Record the endpoints of D={max(0,s−C) | s ∈ S}. Construction is sufficient when max D=0, short when min D>0 and undetermined otherwise. On a natural-position refusal retain “max(0,bits(tᵢ)−C) if i<j, and 0 otherwise”, bound to the descriptor, row, reached event and ordered operands. On a wrong-kind refusal the construction shortfall is exactly zero. The image is a trial enclosure of what is unmeasured. No octet read supports either work refusal.

**PROPOSED · Administrative bound.** The quote decodes a fixed number of validated header fields. It compares bits(i) with bits(j) and makes two additions. The second quote makes one further addition. Let m ≥ 4 bound the bit lengths of a(t), a(i), bits(j) and W. Then w, w+8 and their work comparisons fit in m+2 bits. The refusal record holds a fixed number of header fields, computed amounts, interval endpoints and references. This bound concerns the arithmetic on the quoted metadata and does not bound the physical store.

**PROPOSED · Position check.** Under the first work hold the position check reads the length j from t's header. Outside by headers, it needs no digit of i: reading i is permitted but not required. Inside by headers, it still reads the value of i, to locate the octet. At equal widths it reads the value of i to decide. It never reads an octet.

## Equal content

**SOURCE / PROPOSED.** Equal contents identify one node. The paid inside branch logically constructs the natural tᵢ for bits(tᵢ) cells, including when the value is already pooled. The wrong-kind and outside edges select the admitted none at zero construction. Physical node sharing is private.

## Price and evidence

| Edge or rule | Standing and price |
|---|---|
| Non-natural position with a contribution | Decided result equation. Proposed trial edge (a(t)+a(i)+1, 0). |
| Natural position outside | Decided result equation. Proposed trial edge (a(t)+a(i)+1, 0), with the first hold funding the position check in every header class. |
| Natural position inside | Decided result equation. Owner-chosen trial invoice (a(t)+a(i)+9, bits(tᵢ)), from two work checks and the paid size pass. |
| Position with no contribution | Absent row under this descriptor. Use the pre-entry rule in the [common account](CASES-BYTES.md#values-and-admission). |
| Operand events and other obtained kinds | [Common dispatch](CASES-BYTES.md#dispatch). |

**PROPOSED · Private record.**

| Item | Position of a wrong kind | Natural position |
|---|---|---|
| Domain and prerequisites | An obtained bytes value and an obtained non-natural position with a contribution, in written order | An obtained bytes value and an obtained natural, in written order |
| Edge | Selection of the admitted none | Outside or inside, fixed by the position check under the work hold |
| Rate and unit | Work a(t)+a(i)+1 units; construction 0 cells | Work a(t)+a(i)+1 units, and 8 more on the inside branch; construction 0 cells outside and bits(tᵢ) cells inside |
| Quote-time inputs and bound | Two kinds and the length from validated headers; m+2 bits for the work request | Two kinds, the length and the width, from headers; the header class; at the second quote, the position check's finding; m+2 bits |
| Funded size pass | None | Inside only: one octet read under both work holds |
| Temporary reservation | None beyond the hold | None beyond the two work holds, the construction hold and the mandatory record |
| Exact construction | 0: the admitted none is selected | 0 outside; bits(tᵢ) inside, measured by the size pass |
| Refusal evidence | WorkCheck refusal: kinds and relevant metadata, requested (w, 0), balances before the attempt, deficits (w−W, 0) | First WorkCheck refusal: kinds, length, width, header class, requested work w, deficit w−W, S, D and status, the bound expression; second WorkCheck refusal: the position check's finding, requested work w+8, deficit w+8−W, S = [1, 8], D and status, the bound expression, the released first hold; ConstructionCheck refusal: requested (w+8,c), deficits (0, c−C), c and its provenance, the released work holds |
| Observer | Ordinary and linked-exact, as [the starts](CASES-BYTES.md) give them | The same |

**INFERENCE · Structural steps.** Forwarding an obtained value and propagating a return or cut add no priced event. The descriptor must supply a row for each priced operation that applies.

**PROPOSED · Resource and origin.** A paid get stages one reference or constructs one natural of at most eight digits. It reserves the mandatory record privately after the applicable funding checks. Physical node space, record backing and clean host-stop qualification need separate evidence. Witnesses of position and octet access identify the backing value, phase and operand role.

## Access discipline

**PROPOSED.** For a build that claims a backing-read discipline, each phase's reads of each operand are required, permitted or forbidden. A permitted read is a permission, not a minimum: two records that differ only in permitted reads agree for this discipline.

| Phase | Value operand t | Position operand i |
|---|---|---|
| First quote and WorkCheck, including the whole refusal | None: header only | None: header only |
| Paid position of a wrong kind: hold, stage the admitted none, Commit | None | None |
| Position check, outside by headers | None: the length is in the header | **Permitted, not required:** the value of i |
| Position check, inside by headers or at equal widths | None | **Required:** the value of i |
| Outside: stage the admitted none, Commit | None | None |
| Inside: second quote, second WorkCheck and second hold, and the release on a refusal there | None | None |
| Inside: size pass | **Required:** the octet at position i, once | None |
| Inside: ConstructionCheck, and the release or the construction hold | None | None |
| Inside: stage the natural | **Permitted, not required:** the octet at position i again | None |
| Commit | None | None |

**PROPOSED.** Forbidden on every branch: reading any octet other than the one at position i, and reading any octet when i ≥ j or when the position is of a wrong kind.

## Fragments and projections for this trial

**PROPOSED · Complete private fragment grammar.** A fragment is one logical step in the evidence for a reached event. The table gives each path's entire ordered sequence. A hold reserves credit for this event alone. Checked, measured and staged content is private until Commit publishes it with the debit and the mandatory record. A refusal at the first WorkCheck has not established the branch, so its two fragments are the same on every branch.

| Path | Fragments |
|---|---|
| Work refusal at the first WorkCheck, any branch | Quote → WorkCheck |
| Paid, position of a wrong kind | Quote → WorkCheck → hold → stage the admitted none → Commit |
| Paid, outside | Quote → WorkCheck → hold → position check → stage the admitted none → Commit |
| Work refusal at the second WorkCheck, inside | Quote → WorkCheck → hold → position check → second quote → second WorkCheck → release |
| Construction refusal, inside | Quote → WorkCheck → hold → position check → second quote → second WorkCheck → second hold → size pass → ConstructionCheck → release |
| Paid, inside | Quote → WorkCheck → hold → position check → second quote → second WorkCheck → second hold → size pass → ConstructionCheck → hold → stage the natural → Commit |

**PROPOSED · Settlement.** The first WorkCheck is terminal on a refusal there: no hold is taken, so there is no release fragment. On a refusal at the second WorkCheck the release fragment returns the first hold, and on a construction refusal it returns both work holds; a hold never changes the cumulative debit. On every refusal the attempted event's debit is zero on both axes, the cumulative debit of the paid prefix stands, the balances stay as they were before the attempt, and the original site and visit are kept. On a paid path the first hold reserves (w, 0); on the inside branch the second hold reserves 8 more work units and a third hold the construction c. Commit increases the cumulative debit by the pair and leaves (W−w, C) or (W−w−8, C−c) available, with no credit outstanding. Commit is the last semantic fragment: there is **no postcommit release fragment**. This trial has no host interruption.

**PROPOSED · Composition.** The operands' events and fragments precede the get's quote in written order. The result forwards to the parent or out of the root with no extra event.

**PROPOSED · Evidence.** Bind the program, definition, occurrence, visit, activation, prior prefix, requested pair, effective balances, ordered fragments, holds, debit and settled balances. Bind the resolved sources of both operands in order, even when they refer to one node. At payment record the branch, the header class, the reads that occurred and the source of the returned reference: the admitted none, or the natural constructed from the octet at position i. At a refusal record the evidence named in the phases above. A cut in an operand keeps that operand's witness. Public projections, event coverage and private access evidence are checked separately.

**SOURCE / PROPOSED · Observations.** Use the [observer contracts](CASES-BYTES.md#observer-and-record-contracts). Neither observer sees the branch, header class, octet read, measured size, result source, site and visit, requests, deficits, holds, phases, node sharing or cumulative account. Linked-exact adds the selected debit and the available pair under [linked-exact sampling](LINKED-EXACT.md).
