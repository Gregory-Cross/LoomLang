# Independent formula/body-only review • 0667

Read only delivery/FORMULA20.md (SHA256 5d3a10f752203760945f979921e73970b00fadd6cbd31346ab18a4deceee31d4) and delivery/BODY20.json (SHA256 83f6bf77373e8672b960f54205e24ce4e4c3cc8383bdf0ae4302bc6b9d547a13). Did not read STATIC20.json, source, author results or price files. Arithmetic derived by hand and independently checked by Python exact integer multiplication/sums from BODY20 alone.

## Independent calculation n=42, s=t=5

The abstract full branching node count is

    choose(43,5) = (43×42×41×40×39)/120 = 962598
    N(42,5) = 2×962598−1 = 1925195
    N(42,s)+N(42,t) = 3850390

For ordinary graph rows each <2^42 the envelope B=max(3,43,bits(43),bits(5),bits(5),row widths≤42)=43. This does not automatically hold for arbitrary wrong numeric rows with width>43.

Body sizes are sums of the supplied per-kind caps (not an actual trace):

| Body | per-body count | multiplicity | aggregate |
|---|---:|---:|---:|
| Entry | 1 | 1 | 1 |
| main | 99 | 1 | 99 |
| validRows | 53 | 43 | 2279 |
| sym | 43 | 42×43=1806 | 77658 |
| search | 114 | 3850390 | 438944460 |
| Total | | | 439024497 |

Compute cap vector by 1 entry + V_main + 43 V_validRows + 1806 V_sym + 3850390 V_search. Exact resulting vector:

| Operation | cap |
|---|---:|
| add | 7702629 |
| and | 7704435 |
| call | 42363587 |
| case | 1 |
| compare | 53912998 |
| entry | 1 |
| get | 3854092 |
| length | 2 |
| or | 3850390 |
| read | 288829541 |
| shl | 7700824 |
| shr | 7704435 |
| sub | 11551172 |
| xor | 3850390 |
| **sum** | **439024497** |

The standalone eq, lt, bit and neighbors body rows are not added a second time: the formula says the supplied larger vectors expand nonrecursive callees already. The 439,024,497 is a count-envelope sum, NOT work units, exact paid events, or a witnessed trace. Likewise a coefficientwise branch maximum need not be simultaneous, and early successful return reduces search.

## Scope and verdict

PASS for independent conditional arithmetic only. The closed formula for abstract nodes agrees with the recurrence via Pascal's identity and boundary k=0 or k>r. The source association requires actual source body counts and recursive decreases/control; a proof about the recurrence alone is not a proof of termination or of a sufficient grant for all typed/wrong starts. I cannot audit the supplied body counts or expansion against the actual source from these two files. To derive a pair (W,C), one needs verified upper pairs for each actual E4 operation with width≤B and valid structural headings, plus reaching the advertised operations and staying within the envelope. The exact final E4 price source is unbound here; no numerical W or C derived. Native/installed execution, actual source theorem, price model and author outcomes NOT RUN / not inspected.
