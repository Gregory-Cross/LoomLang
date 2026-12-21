# Hand derivations before replay

**SOURCE:** Fixture lines 64, 66–69 are exactly the descriptors with explicit `through` or `fault_at`. METER.md:7–22,30–42 supplies the proposed tariff and sequential stop rules; meter_probe.ml:90–127 distinguishes requested and effective invoices and prep/callback intervals. All indices below are zero-based. Balance is used, remaining; insertion counts exclude operand preparation.

**INFERENCE:**

| Fixture line and funding | Step | Requested invoice A,R,T,W | Outcome / effective index | Balance | Calls / callback balance / insertions |
|---|---:|---|---|---|---|
| 64, one-less through 3: 1+1+26−1=27 | 0 entry | 0,0,0,1 | paid / 0 | 1,26 | 1 / 1,26 / 0 |
| | 1 variable | 0,0,0,1 | paid / 1 | 2,25 | 1 / 2,25 / 0 |
| | 2 mul[9,5] | 7,7,0,12 | insufficient / 2 | 2,25 | 0 / absent / 0 |
| | 3 return | 0,0,0,0 | latched insufficient / 2 | 2,25 | 0 / absent / 0 |
| | 4 entry | 0,0,0,1 | latched insufficient / 2 | 2,25 | 0 / absent / 0 |
| 66, one-less through 1: 26−1=25 | 0 mul[9,5] | 7,7,0,12 | insufficient / 0 | 0,25 | 0 / absent / 0 |
| | 1 variable | 0,0,0,1 | latched insufficient / 0 | 0,25 | 0 / absent / 0 |
| | 2 return | 0,0,0,0 | latched insufficient / 0 | 0,25 | 0 / absent / 0 |
| 67, exact: 1+8+0+1=10; fault at 1 | 0 entry | 0,0,0,1 | paid / 0 | 1,9 | 1 / 1,9 / 0 |
| | 1 tuple[3,4] | 5,3,0,0 | callback-fault / 1 | 9,1 | 1 / 9,1 / 0 |
| | 2 return | 0,0,0,0 | paid / 2 | 9,1 | 1 / 9,1 / 0 |
| | 3 variable | 0,0,0,1 | paid / 3 | 10,0 | 1 / 10,0 / 0 |
| 68, exact: 1+0+1=2; fault at 1 | 0 entry | 0,0,0,1 | paid / 0 | 1,1 | 1 / 1,1 / 0 |
| | 1 return | 0,0,0,0 | callback-fault / 1 | 1,1 | 1 / 1,1 / 0 |
| | 2 literal | 0,0,0,1 | paid / 2 | 2,0 | 1 / 2,0 / 0 |
| 69, exact through 2: 1+1=2 | 0 entry | 0,0,0,1 | paid / 0 | 1,1 | 1 / 1,1 / 0 |
| | 1 variable | 0,0,0,1 | paid / 1 | 2,0 | 1 / 2,0 / 0 |
| | 2 unavailable mul | absent / protocol-only | bound_unavailable / 2 | 2,0 | 0 / absent / 0 |
| | 3 return | 0,0,0,0 | latched bound_unavailable / 2 | 2,0 | 0 / absent / 0 |

Mul[9,5] uses operand widths 4 and 3, so cost 7+7+12=26; both inputs are interned in prep on lines 64 and 66 (+2), even though the result never enters the store. Tuple[3,4] uses parts 2 and 3, reservation 3, and no structural-only debit: +2 prep nodes, no callback insertion because the injected fault precedes tuple lookup. The zero-cost callback fault on line 68 still counts as a callback and does not latch a meter stop. When the meter is stopped, the next request still passes through prep and quotation in this probe but cannot execute its constructor. Every stopped attempt retains the first effective location, bill and zero failed-operation debit; an unavailable estimate has no invoice.

**Limit:** These are separate manual readings of the listed descriptors. They do not claim native timing, allocation or behavior of an unlisted driver.
