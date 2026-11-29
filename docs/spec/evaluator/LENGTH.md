# Tuple length on an obtained operand

**SOURCE · Domain.** Tuple length is its arity j, the number of top-level positions (L02, L24, L35). Counting top-level positions and the construction unit of one cell per binary digit are decided. The natural j occupies bits(j) cells, with bits(0)=1 (L36). The terms for operands, references, headers, backing reads and argument contributions are defined in [GET.md](GET.md).

**SOURCE · Trial price.** Claude A chose L1, work 1+bits(j) and construction bits(j) for a successful tuple length under the owner’s delegation. This revisable trial price constructs the natural j, with bits(0)=1. (L37)

**PROPOSED · Trial boundary, premises and admission.** The trial boundary, the admission of operand forms and the composition rules are those of [GET.md](GET.md), with the single operand in place of two. Evaluate the written operand in the current activation. It contributes its obtained reference and the updated pair. A cut in the operand propagates from its original site and visit, and the length is not reached. An operand that is a case other than the built-in none has no argument contribution, and its profile is rejected for that operation before execution, as on GET.md: a missing operation row, reported before entry. [L14, L13, L16, L12, L09, L15]

## Meaning

**SOURCE / PROPOSED · Result.** Let t be the obtained operand. `DISPATCH.md` fixes which page's rows apply to the operand's kind; this page's rows apply when t is not a bytes value. For those operands the two branches below are exhaustive and exclusive.

1. **Wrong kind.** If t is neither a tuple nor a bytes value, length gives the built-in none (L18, decided).
2. **Tuple.** If t is a tuple of arity j, length gives the natural j.

**SOURCE · Operand kind.** Classification uses the kind of the obtained operand itself. A case and its held payload are distinct values. (L01, L05, L18, L04)

## Transition

**PROPOSED · Paired instance, wrong kind.** Let the operand deliver a reference to t, with remaining pair K = (W,C), and read t's kind, and its width if it is a natural, from its validated header. If t is neither a tuple nor a bytes value, quote q = (a(t)+1, 0): the source's edge charge (L04, proposed), with zero construction for an edge that selects the admitted none (L26, proposed). WorkCheck tests a(t)+1 against W; the construction test 0 ≤ C holds for every admitted C.

- If W < a(t)+1, the event is refused for work. The record keeps the checked kind, the width the quote used, the requested pair, the balances before the attempt and the deficits (a(t)+1−W, 0). Nothing is held, staged, debited or selected.
- Otherwise hold q, stage the admitted none's reference, and commit q, that reference and the mandatory record together. Settle to (W−a(t)−1, C).

[L17, L12, L07, L30, L09, L18, L04, L26]

**SOURCE / PROPOSED · Paired instance, tuple.** If t is a tuple of arity j, read j from t's validated header and quote the trial price

    q = (a(t) + bits(j), bits(j)) = (1 + bits(j), bits(j)).

**PROPOSED · PairCheck.** PairCheck is one recorded fragment that runs the source's order: it tests the work against W, then the exact construction size bits(j), which the header gives, against C. The hold is a separate later fragment, taken only when both tests pass; PairCheck itself holds nothing.

- If the work test fails, the event is refused with work as the primary axis. If only the construction test fails, it is refused on construction. On either refusal nothing is held, staged, debited or built. The record keeps the checked kind and arity, the requested pair, the balances before the attempt, both deficits max(0, 1+bits(j)−W) and max(0, bits(j)−C), and the primary axis.
- If both pass, hold q, stage the natural j, and commit q, the value and the mandatory record together. The returned reference is the node holding j. Settle to (W−1−bits(j), C−bits(j)).

[L06, L17, L12, L35, L36, L27, L07, L30, L09]

**INFERENCE · Quote inputs.** The quote reads only the operand's kind and, for a tuple, its arity, or, for a natural, its width, all from validated size metadata (L07), and it computes bits(j) from j. "Where the header supplies the exact size, the row can read it directly" (L07, proposed), so the tuple branch needs no size pass and no provisional work-only hold, and the quote consumes no payload. [L07, L31]

**PROPOSED · Administrative bound.** The source bounds the check of the invoice itself "including the very first refusal" (L31, proposed). Here the check decodes a fixed number of header fields: the kind, and the arity or the width. Let H bound the bit length of the arity field, and let m ≥ 1 bound the bit lengths of a natural operand's width, of W and of C. On the wrong-kind branch a(t)+1 fits in m+1 bits. On the tuple branch u = bits(j) ≤ H is computed by inspecting at most the H bits of the validated arity field; then 1+u fits in bits(u)+1 bits and u in bits(u) bits, so each comparison with W or C uses at most max(bits(H)+1, m) bits. The check runs even on a refusal. Digit emission, any private workspace for it and the record's capacity are reserved only after PairCheck passes and the hold is taken. This bounds administrative work only: a logical price gives no host-time or slot-access performance guarantee.

**INFERENCE · Result source.** The tuple branch constructs the result from the arity metadata. The selected trial row accounts for the digits emitted in that construction. (L36, L27)

## Equal content

**SOURCE / PROPOSED · Equal content.** Equal contents share one node (L06, decided). Each construction pays the full invoice even when an equal node is already held (L27, decided). The build’s physical sharing is private. Prefix costs and event debits are recorded separately from result content.

## Price and evidence

**SOURCE · Price classification.**

| Edge or rule | Class | Source |
|---|---|---|
| Length on a wrong kind: t a natural or the built-in none | Candidate awaiting review, used as the `b11-pair` trial price (a(t)+1, 0) | L18 (result, decided); L04 edge charge and L26 zero construction (proposed); L09 (proposed) |
| Length of a tuple | Specified trial price (1+bits(j), bits(j)), a delegated owner choice tracked for revisit | L37; L35, L36 (decided); L27 (proposed) |
| Length with an operand that is a case other than the built-in none | Absent row under this descriptor: a pre-entry profile report | L12, L09 (proposed); operand admission in [Case formation](CASES-GET-LENGTH.md#selector-case) by analogy |
| Operand events | As on [GET.md](GET.md) | GET.md |

**PROPOSED · Record for length.**

| Item | Wrong kind | Tuple |
|---|---|---|
| Domain and prerequisites | One obtained operand with a contribution that is neither a tuple nor a bytes value | One obtained tuple of arity j |
| Rate and unit | Work a(t)+1 units; construction 0 cells | Work 1+bits(j) units; construction bits(j) cells |
| Quote-time inputs and bound | The operand's kind and, for a natural, its validated width, from the header; m+1 bits | The kind and the arity j from the header; bits(j) from j; at most max(bits(H)+1, m) bits per comparison |
| Funded size pass | None | None: the header gives the exact size |
| Temporary reservation | None beyond the hold | None beyond the hold; digit emission is staged after it |
| Exact construction | 0: the admitted none is selected | bits(j) cells: the natural j |
| Refusal evidence | WorkCheck refusal: the checked kind and width, requested (a(t)+1, 0), the balances before the attempt, deficits (a(t)+1−W, 0) | PairCheck refusal: the checked kind and arity, requested (1+bits(j), bits(j)), the balances before the attempt, both deficits, the primary axis |
| Observer | Ordinary and linked-exact, as on GET.md | The same |

**PROPOSED · Resource and origin.** A paid length on a tuple stages the bits(j) digits of one natural and reserves the mandatory record privately, both after the hold. Physical node space, record backing and clean host-stop qualification need their own evidence. A returned value or a self-reported counter alone cannot show which branch ran or whether any field was read. [L29, L07, L30]

## Access discipline

**PROPOSED · Backing reads.** For a build that claims a backing-read discipline, only validated kind, width or arity metadata is used as applicable. Under that discipline all operand backing reads are forbidden at every phase, including tuple field slots and field contents. Digit emission for the new natural reads no operand payload. (L35, L07)

## Fragments and projections for this trial

**PROPOSED · Complete private fragment grammar.** The table gives each reached event's entire ordered sequence. Checked and staged content is private until Commit publishes it with the debit and the mandatory record. [L28, L29, L07, L30]

| Reached event | Pair insufficient | Pair affordable |
|---|---|---|
| Length on a wrong kind | Quote → WorkCheck | Quote → WorkCheck → hold → stage the admitted none → Commit |
| Length of a tuple | Quote → PairCheck | Quote → PairCheck → hold → stage the natural → Commit |

**PROPOSED · Settlement.** WorkCheck and PairCheck are terminal on refusal. No hold is taken, so live and released holds are empty and there is no release fragment. The attempted event's debit is zero on both axes, the cumulative debit of the paid prefix stands, the balances stay as they were before the attempt, and the original site and visit are kept. On an affordable event the hold reserves q without changing the cumulative debit. Commit increases the cumulative debit by q, with no credit outstanding. It leaves (W−a(t)−1, C) on the wrong-kind branch and (W−1−bits(j), C−bits(j)) on the tuple branch. Commit is the last semantic fragment: there is **no postcommit release fragment**. This trial has no host interruption. [L17, L29, L12, L07, L30]

**PROPOSED · Evidence and observable record.** As on [GET.md](GET.md), with one operand. For a length, the branch and the source of the returned reference are private: the admitted none, or the natural j constructed from t's arity. The ordinary projection writes a returned natural in decimal. [L33, L34, L29, L12]
