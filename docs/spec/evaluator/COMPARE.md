# Natural comparison

The *order result* is a case of the admitted order choice. Its *ordinal* is the case number in that choice. A *comparison witness* binds the ordered operands and what establishes their relation, including the relevant width or digit evidence. It lives in the private record.

## Judgment and representation

**SOURCE / PROPOSED.** Natural comparison returns a case of the admitted order choice. Use ordinals 0, 1 and 2 for x<y, x=y and x>y, respectively. Its payload is the empty tuple. Admission resolves the choice identity. The order witness records the evidence establishing the relation of the two obtained naturals.

**PROPOSED · Result construction.** Construct the order case over the admitted empty tuple. Its header and payload slot cost c=2, including on a content hit. Record the resolved choice, ordinal and payload source. The primitive commits the result in one event.

## Work row

Let a=bits(x), b=bits(y), m=max(a,b), and p=bits(2(a+b+2)). The quote uses validated widths. Use α=a+b, R=3 as the row's safe result bound (the case constructs two cells), and T=4p. The temporary fields hold the two indices, comparison state and a finite staging cursor. Mandatory records, existing operands and validated grant storage use their own bounds.

| Row | Prescribed rate γ | Work w |
|---|---:|---:|
| Width dispatch | 1 when a≠b and 1+2m when a=b | a+b+3+4p+γ |

**PROPOSED.** Different validated widths determine the natural relation before payload access. Equal widths can compare corresponding digits from high to low, using one paired visit for the two digits and their bounded position/control updates, or a qualified identity proof where applicable. A first differing digit and the preceding equality evidence certify strict order. A complete equality witness certifies equality. The fixed reference debit includes the scheduled allowance even when a qualified build's witness has fewer inspected positions.

With a qualified O(p) digit/cursor operation, the paid equal-width path takes O(mp) bit operations with 4p scratch bits, plus the bounded result and record. The width-dispatched path uses bounded sized metadata and a fixed number of result assembly actions. Its preflight arithmetic on O(p)-bit metadata costs at most O(p²) time and O(p) scratch plus the cost of comparing the sized grants and validated identities. R covers the new logical staging, and c=2 is the exact construction charge. A refusal at the checks requests no payload access or result backing.

**PROPOSED · Reached phases.** Quote → PairCheck records work first and the exact construction deficit for c=2. No funding or payload scan follows a refusal. On payment take the full hold and mandatory resources, obtain the order witness under it, stage the case and Commit. The exact size is fixed for all three ordinals, and no additional size pass follows the hold.

**SOURCE / PROPOSED · Trial standing.** The natural-domain restriction governs this comparison. Cw is the selected trial rate and O2 the selected result construction on the admitted empty tuple. [Records and composition](B8-RECORDS.md) · [Fixed inputs](CASES-DIVMOD-COMPARE.md)
