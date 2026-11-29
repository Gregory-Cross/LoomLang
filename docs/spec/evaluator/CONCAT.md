# Concatenation of two bytes values

**SOURCE · Domain.** A bytes value is a finite octet sequence. Write ε for the empty sequence and x·y for juxtaposition of two sequences. The [get rule](BYTE-GET.md) and the [common account](CASES-BYTES.md#account-and-dispatch) define the operand and allowance terms.

**SOURCE · Arity.** The adopted equation applies to two operands. To combine more values, write nested binary occurrences. The program fixes the association. A variable-arity row remains a future choice.

**SOURCE / PROPOSED · Premises.** Obtain the written operands in order, first x and then y, including repetitions. If an operand cuts, retain its originating site and visit and the paid prefix. The enclosing concat has no quote.

## Meaning

**SOURCE · Equation.** The owner adopted concat(x,y)=x·y for two bytes operands. Its length is |x|+|y|. Its octet at k is xₖ for k<|x| and y at k−|x| otherwise.

**INFERENCE · Laws.** Juxtaposition is associative, and ε is its two-sided unit. These are equations on values. The event and allowance accounts use the written occurrences and their own ordered operands.

**SOURCE · Wrong kind.** With contributions for both operands, a non-bytes operand selects the admitted none.

## Transition

**PROPOSED · Wrong kind.** Let the operands deliver references to x and y, both with a contribution, with remaining pair K = (W,C). If either is not a bytes value, quote q = (a(x)+a(y)+1, 0): the proposed edge charge, with zero construction for selection of the admitted none. WorkCheck tests a(x)+a(y)+1 against W; the construction test 0 ≤ C holds for every admitted C.

- If W < a(x)+a(y)+1, the event is refused for work. The record keeps the checked kinds, the widths and lengths the quote used, the requested pair, the balances before the attempt and the deficits (a(x)+a(y)+1−W, 0). Nothing is held, staged, debited or selected.
- Otherwise hold q, stage the admitted none's reference, and commit q, that reference and the mandatory record together. Settle to (W−a(x)−a(y)−1, C).

**PROPOSED · Two bytes values.** If x and y are bytes values of lengths jx and jy, read both lengths from the validated headers and quote

    q = (a(x) + a(y) + 2(1 + jx + jy), 1 + jx + jy).

**PROPOSED · Account.** Let c=1+jx+jy. Construction pays one header cell and one cell for each octet. The work has three terms: a(x)+a(y) for the arguments, c to reserve the result, and c for one emission pass. Emission stages the header and copies the octets in written-operand order. A bounded cursor suffices for the logical copy. The headers give exact sizing, so no separate size pass runs. This logical account leaves physical storage and workspace qualification open.

**PROPOSED · PairCheck.** PairCheck tests the work against W, then the exact construction size 1+jx+jy against C, in the decided funding order. The hold is a separate later fragment, taken only when both tests pass; PairCheck itself holds nothing.

- If the work test fails, the event is refused with work as the primary axis; if only the construction test fails, it is refused on construction. On either refusal nothing is held, read, staged, debited or built. The record keeps the checked kinds and lengths, the requested pair, the balances before the attempt, both deficits and the primary axis. If both fall short, work is the primary reason and the construction shortfall is retained under the decided priority rule.
- If both pass, hold q, stage the header and then the octets of x followed by those of y, and commit q, the new bytes value and the mandatory record together. Settle to (W−a(x)−a(y)−2(1+jx+jy), C−1−jx−jy).

**INFERENCE · Quote inputs.** The quote reads only the two kinds, the widths of natural operands and the lengths of bytes operands, from validated headers. It needs no octet.

**PROPOSED · Administrative bound.** The check decodes a fixed number of header fields: two kinds and at most two lengths or widths. Let m ≥ 3 bound the bit lengths of a(x), a(y), jx, jy, W and C. Then each request and its comparison fit in m+3 bits. This bounds administrative work only.

## Equal content

**SOURCE / PROPOSED.** Equal contents identify one node. The owner chose to construct and pay the full invoice at every paid two-bytes occurrence, including for empty operands and pooled-equal results. Physical merging and allocation are private. The construction and its two written operand sources remain in the logical account.

## Price and evidence

| Edge or rule | Standing and price |
|---|---|
| A non-bytes operand, both with a contribution | Decided result equation. Proposed trial edge (a(x)+a(y)+1,0). |
| Two bytes operands | Adopted binary equation. Owner-chosen trial price (a(x)+a(y)+2c,c), where c=1+jx+jy. |
| Operand with no contribution | Absent row under this descriptor. Use the [common pre-entry rule](CASES-BYTES.md#values-and-admission). |

**PROPOSED · Record.**

| Item | Wrong kind | Two bytes values |
|---|---|---|
| Domain and prerequisites | Two obtained operands with a contribution, at least one not a bytes value, in written order | Two obtained bytes values of lengths jx and jy, in written order |
| Rate and unit | Work a(x)+a(y)+1 units; construction 0 cells | Work a(x)+a(y)+2(1+jx+jy) units; construction 1+jx+jy cells |
| Quote-time inputs and bound | Two kinds and at most two widths or lengths, from headers | Two kinds and two lengths, from headers; m+3 bits |
| Funded size pass | None | None: the headers give the exact size |
| Temporary reservation | None beyond the hold | None beyond the hold and a bounded cursor |
| Exact construction | 0: the admitted none is selected | 1+jx+jy cells: one header and the octets |
| Refusal evidence | WorkCheck refusal: kinds, widths or lengths, requested (a(x)+a(y)+1, 0), balances before the attempt, deficits | PairCheck refusal: kinds, lengths, requested pair, balances before the attempt, both deficits, primary axis |
| Observer | Ordinary and linked-exact, as on [BYTE-GET.md](BYTE-GET.md) | The same |

**PROPOSED · Resource and origin.** A paid concat stages one header and jx+jy octets and reserves the mandatory record privately, after PairCheck passes. Physical node space, record backing and clean host-stop qualification need their own evidence. A returned value alone cannot show which operand's octets were read, or in what order.

## Access discipline

**PROPOSED.** For a build that claims a backing-read discipline:

| Phase | Left operand x | Right operand y |
|---|---|---|
| Quote and WorkCheck or PairCheck, including the whole refusal | None: header only | None: header only |
| Paid wrong kind: hold, stage the admitted none, Commit | None | None |
| Paid two bytes values: stage | **Required:** each octet of x once, positions 0 to jx−1 in order | **Required:** each octet of y once, positions 0 to jy−1 in order, after those of x |
| Commit | None | None |

**PROPOSED.** When one reference occupies both operand positions, each position's reads are required separately: the octets of that value are read twice, once for each position. An empty operand contributes zero such reads. Every other backing read is forbidden.

## Fragments and projections for this trial

**PROPOSED · Complete private fragment grammar.** The table gives each path's entire ordered sequence.

| Path | Fragments |
|---|---|
| Wrong kind, work insufficient | Quote → WorkCheck |
| Wrong kind, paid | Quote → WorkCheck → hold → stage the admitted none → Commit |
| Two bytes values, pair insufficient | Quote → PairCheck |
| Two bytes values, pair affordable | Quote → PairCheck → hold → stage the header and octets in order → Commit |

**PROPOSED · Settlement.** WorkCheck and PairCheck are terminal on refusal. No hold is taken, so there is no release fragment. The attempted event's debit is zero on both axes, the cumulative debit of the paid prefix stands, the balances stay as they were before the attempt, and the original site and visit are kept. On a paid path the hold reserves q without changing the cumulative debit, and Commit increases the cumulative debit by q, with no credit outstanding. Commit is the last semantic fragment: there is **no postcommit release fragment**. This trial has no host interruption.

**PROPOSED · Composition.** The operands' events and fragments precede the concat's quote in written order. A concat that is an operand of another concat, a get or a length is a complete event before the enclosing quote; its result is a bytes value whose length metadata comes from its paid construction. The result forwards to the parent or out of the root with no extra event.

**PROPOSED · Evidence and observable record.** As on [BYTE-GET.md](BYTE-GET.md), with two operands. Bind both operand sources in order, even when they refer to one node. The source of the returned reference is private: the admitted none, or the new bytes value. The ordinary projection writes a returned bytes value in the notation given with [the starts](CASES-BYTES.md#observer-and-record-contracts).
