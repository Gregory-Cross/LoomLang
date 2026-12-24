# Independent blind derivation — ten E3 starts

SOURCE: Only the ten JSON documents and EDITION.md in review-only were inspected. SHA256SUMS verified all eleven. No expected/model/prior results or author material used.

E3-b line 23 defines bits(0)=1 and h(tuple)=1, p=bits(2(a+b+2)). Lines 39–41 give get inside/outside price (2+bits(i),0) for a tuple with natural index, both sides equal. Lines 45–46 and 52 price each literal, local and top entry (1,0). Line 57 says fund common request before deciding position, under hold; only inside reads a slot. Row 39 is zero-based, so arity itself is outside. E3-e line 130 says selected Commit debit and availability after it, otherwise zero debit and final availability. Lines 140–144 define hold and commit interruption, release full pair once; commit stop preserves debit/sample. Result pairs below are [work,construction]; final availability subtracts actual total paid, not temporarily held funds.

| Start | Public result or stop (both observers) | Total paid | Commit count | Selected debit (linked-exact) | Linked-exact availability |
|---|---|---:|---:|---:|---:|
| get-7-6 | 106 (label v6) | [8,0] | 4 | [5,0] | [999992,1000000] |
| get-8-8 | option.0(empty) | [9,0] | 4 | [6,0] | [999991,1000000] |
| get-9-4 | 104 (v4) | [8,0] | 4 | [5,0] | [999992,1000000] |
| get-15-14-hold | stop cause synthetic-test at d.r visit 1 after_full_hold; no result | [3,0] | 3 | [0,0] | [999997,1000000] |
| get-16-15 | 115 (v15) | [9,0] | 4 | [6,0] | [999991,1000000] |
| get-31-30 | 130 (v30) | [10,0] | 4 | [7,0] | [999990,1000000] |
| get-32-32 | option.0(empty) | [11,0] | 4 | [8,0] | [999989,1000000] |
| get-33-16-nested | 116 (v16) | [14,0] | 6 | [7,0] | [999986,1000000] |
| get-64-63-nested-commit | stop cause synthetic-test at d.r visit 1 after_commit; no public result | [15,0] | 6 | [8,0] | [999985,1000000] |
| compare-80 | order.2(empty) | [363,2] | 4 | [360,2] | [637,998] |

INFERENCE: Ordinary omits sample. Selected position in every start is d.r visit 1. Direct get paid prefix is entry + local + index literal = [3,0], then one get. For inside indices 6,4,15,30 the widths are 3,3,4,5; outside 8 and 32 have widths 4 and 6, respectively. Outside returns existing admitted none, not a formation, no slot read. For hold interrupt, quote [6,0], fully reserved at balance [999997,1000000], then release once and no paid get, no Stage/Commit or selected debit. No position-derived result is published. The pending hold's unreserved availability would be [999991,1000000], but that is not the final sample.

INFERENCE: Nested starts admit outer tuple [a,v0]. Entry, local outer, literal zero (standing canonical zero), get outer index0 with bits(0)=1 (price [3,0]) yields inner tuple a, then literal i. Thus selected get prefix is [7,0] with five commits. Final inside indices 16 and 63 width 5 and 6, return labels v16 and v63, respectively. At commit stop the private paid event's result source is v63 and selected price retained but public stop has cause only/no return. Final outstanding [0,0]. No formation in any get.

SOURCE: Compare price E3-b line37 + line23: widths a=b=m=80, p=bits(324)=9. Work 80+80+3+4*9+1+2*80=360, construction2. First differing bit index0 because inputs are 2^79+1 and 2^79. E3-b line55 yields order.2, empty payload, and E3-c line67 gives the first formed name [formed,1]. E3-h line295 requires digit_reads from 79 down through0, left then right, 160 reads; method digits, first_difference 0, widths known. Entry, local and literal debit3 preceding this, total [363,2]. All price and public result computations exact from stated document, not a runtime execution.

UNSURE: no attempt to derive complete canonical JSON line membership, hidden holder cleanup, or actual emitted records from the page only. E3-h gives the private record fields; these are independent public prediction checks.
