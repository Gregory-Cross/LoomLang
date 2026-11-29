# Length of a bytes value

**SOURCE · Domain.** The length j of a bytes value is its number of octets, without the header. *Arity* is the number of positions in a tuple. The [get rule](BYTE-GET.md) defines obtained values and backing reads, and the [common account](CASES-BYTES.md#account-and-dispatch) defines the contribution, phases and grant.

## Meaning

**SOURCE.** For an obtained bytes value t of length j, length returns the natural j. This equation is decided. Evaluate the written operand first. An operand cut propagates at its original site and visit, with earlier charges intact and the enclosing quote unreached. The obtained kind selects the row, as in the [common dispatch](CASES-BYTES.md#dispatch).

## Transition

**PROPOSED · Paired instance.** Let the operand deliver a reference to t with available pair K=(W,C). Read the kind and j from the validated header and quote

    q = (a(t) + bits(j), bits(j)).

**SOURCE / PROPOSED · Trial price.** The owner chose this instance. With the bytes contribution a(t)=1 it is (1+bits(j), bits(j)). This uses the same numerical price that the tuple rule uses for arity. Work includes reservation for the result's logical size, and construction pays one cell per binary digit, with bits(0)=1.

**PROPOSED · PairCheck.** Check work against W first, then the exact construction request against C, as one recorded fragment. The hold follows a successful check.

- If the work test fails, the event is refused with work as the primary axis. If only the construction test fails, it is refused on construction. On either refusal nothing is held, staged, debited or built. The record keeps the checked kind and length, the requested pair, the balances before the attempt, both deficits max(0, a(t)+bits(j)−W) and max(0, bits(j)−C), and the primary axis. If both fall short, work is the primary reason and the construction shortfall is retained (the decided priority rule).
- If both pass, hold q, stage the natural j, and commit q, the value and the mandatory record together. The returned reference is the node holding j. Settle to (W−a(t)−bits(j), C−bits(j)).

**INFERENCE · Quote inputs.** The kind and length come from validated metadata. Compute bits(j) from j. The header gives the exact size. The event has no size pass, work-only hold or octet access.

**PROPOSED · Administrative bound.** The check decodes a fixed number of header fields: the kind and the length. Let H bound the bit length of the length field, and let m ≥ 2 bound the bit lengths of W and C. Then u = bits(j) ≤ H is computed by inspecting at most the H bits of the validated length, 1+u fits in bits(u)+1 bits, and each comparison with W or C uses at most max(bits(H)+1, m) bits. The check runs even on a refusal. Digit emission, its private workspace and the record's capacity are reserved only after PairCheck passes and the hold is taken. This bounds administrative work only.

## Equal content

**SOURCE / PROPOSED.** Equal content identifies one node. A paid length logically constructs the natural and pays its full digit count, including when the result is pooled. Record the event debit apart from the result content.

## Price and evidence

**PROPOSED · Record.**

| Item | Length of a bytes value |
|---|---|
| Domain and prerequisites | One obtained bytes value of length j |
| Rate and unit | Work a(t)+bits(j) units; construction bits(j) cells |
| Quote-time inputs and bound | The kind and the length j from the header; bits(j) from j; at most max(bits(H)+1, m) bits per comparison |
| Funded size pass | None: the header gives the exact size |
| Temporary reservation | None beyond the hold; digit emission is staged after it |
| Exact construction | bits(j) cells: the natural j |
| Refusal evidence | PairCheck refusal: the checked kind and length, requested (a(t)+bits(j), bits(j)), the balances before the attempt, both deficits, the primary axis |
| Observer | Ordinary and linked-exact, as on [BYTE-GET.md](BYTE-GET.md) |

**PROPOSED · Resource and origin.** A paid length stages the bits(j) digits of one natural and reserves the mandatory record privately, both after the hold. Physical node space, record backing and clean host-stop qualification need their own evidence. A returned value alone cannot show that no octet was read.

## Access discipline

**PROPOSED · Backing reads.** For a build that claims a backing-read discipline, only the validated kind and length metadata are used. All octet reads of the operand are forbidden at every phase. Digit emission for the new natural reads no operand payload.

## Fragments and projections for this trial

**PROPOSED · Complete private fragment grammar.** The table gives each path's entire ordered sequence. Checked and staged content is private until Commit publishes it with the debit and the mandatory record.

| Path | Fragments |
|---|---|
| Pair insufficient | Quote → PairCheck |
| Pair affordable | Quote → PairCheck → hold → stage the natural → Commit |

**PROPOSED · Settlement.** PairCheck is terminal on refusal. No hold is taken, so there is no release fragment. The attempted event's debit is zero on both axes, the cumulative debit of the paid prefix stands, the balances stay as they were before the attempt, and the original site and visit are kept. On an affordable event the hold reserves q without changing the cumulative debit. Commit increases the cumulative debit by q, with no credit outstanding, and leaves (W−a(t)−bits(j), C−bits(j)). Commit is the last semantic fragment: there is **no postcommit release fragment**. This trial has no host interruption.

**PROPOSED · Evidence and observable record.** As on [BYTE-GET.md](BYTE-GET.md), with one operand. The source of the returned reference is private: the natural j constructed from t's length. The ordinary projection writes a returned natural in decimal.

## Inherited tuple row

**SOURCE / PROPOSED · Scoped composition.** For an obtained tuple the validated arity supplies j. Use the same PairCheck, hold, staging of the natural and settlement with tuple contribution one. The inherited path reads no field slot. The [common dispatch](CASES-BYTES.md#dispatch) gives the wrong-kind edge. The bytes widening changes which applicable row is reached and leaves the inherited tuple price at its trial standing.
