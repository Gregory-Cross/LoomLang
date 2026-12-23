# Measured smallest sufficient logical live limit (units, not bytes)
Exact W/C fully funded, both arms at N return and at N−1 live-refuse. All rows are model results; 22 numbered rows also matched return and W/C in separate *old E3* native evaluator.
| Program | Scope S | Last-read R | W,C | S/R | Frozen guess |
|---|---:|---:|---|---:|---|
| 01-alias | 9 | 9 | [9, 4] | 1.000 | [9, 9] |
| 02-jump | 4 | 4 | [5, 0] | 1.000 | [4, 4] |
| 03-rule-id | 7 | 7 | [4, 0] | 1.000 | [7, 7] |
| 04-MixA | 8 | 8 | [56, 4] | 1.000 | R≤S, likely equality: add and compare results |
| 05-MixB | 11 | 11 | [43, 6] | 1.000 | R≤S, likely smaller because ruled/let binders |
| 06-BareArg | 6 | 6 | [4, 0] | 1.000 | R=S or one-cell drop: bare none and call |
| 07-chain-named | 263 | 135 | [1178, 256] | 1.948 | [263, 135] |
| 08-chain-inline | 132 | 132 | [1174, 256] | 1.000 | [132, 132] |
| 09-unused | 133 | 69 | [590, 128] | 1.928 | [133, 69] |
| 10-harmless-read | 134 | 134 | [591, 128] | 1.000 | [134, 134] |
| 11-helper | 137 | 137 | [884, 192] | 1.000 | R≤S, likely equal V128 |
| 12-branch-read | 69 | 69 | [297, 64] | 1.000 | [69, 69] |
| 13-branch-else | 133 | 69 | [590, 128] | 1.928 | [133, 69] |
| 14-nested-argument | 17 | 14 | [339, 9] | 1.214 | S>R, maximum difference at tuple/call |
| 15-aliased-call | 138 | 138 | [592, 128] | 1.000 | S=R or room/value overlap reduction |
| 16-rule-unused | 75 | 74 | [363, 67] | 1.014 | R<S |
| 17-sum | 49 | 49 | [579, 45] | 1.000 | R<S or equality when pending add operands retain previous n |
| 18-parity | 10 | 10 | [276, 19] | 1.000 | R≤S; tail jump both end old frames |
| 19-accumulator | 23 | 23 | [627, 52] | 1.000 | R≤S, possible earlier old s release |
| 20-map | 43 | 43 | [202, 30] | 1.000 | R≤S, document payload is zero cost, likely equality |
| ratio-2 | 13 | 13 | [78, 8] | 1.000 | [13, 13] |
| ratio-4 | 71 | 39 | [378, 64] | 1.821 | [71, 39] |
| ratio-8 | 523 | 139 | [2354, 512] | 3.763 | [523, 139] |
| ratio-16 | 4115 | 531 | [17122, 4096] | 7.750 | [4115, 531] |
| ratio-32 | 32803 | 2083 | [132802, 32768] | 15.748 | [32803, 2083] |
| ratio-64 | 262211 | 8259 | [1052546, 262144] | 31.749 | [262211, 8259] |
| 21-one-let | 197 | 133 | [882, 192] | 1.481 | [197, 133] |
| 22-inline-three | 132 | 132 | [881, 192] | 1.000 | [132, 132] |
