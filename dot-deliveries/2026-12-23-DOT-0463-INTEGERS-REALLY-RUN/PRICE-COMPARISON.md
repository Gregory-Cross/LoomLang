# True named choice versus sign-and-size (run on Linux by Dot)
SOURCE: PRICES.jsonl has all 96 actual single-operation starts (six fixed pairs, eight tasks, two representations), every math and event-tariff check passed. Pairs match prior 0461's six controls (0,0),(-1,1),(-17,6),(17,-6),(-18,-6),(2^64,-(2^63+1)). Price includes entry/payload accesses/all formation/calls, not just inner numeric operations. Lines include public projection. This is one concrete implementation of each encoding, not optimized lower bounds.
| Task | P/N W | P/N C | P/N records | Sign-size W | Sign-size C | Sign-size records |
|---|---:|---:|---:|---:|---:|---:|
| abs |169|11|66|258|12|108|
| neg |825|102|110|593|40|154|
| compare |150|4|106|558|28|202|
| add |1461|179|156|1410|127|246|
| sub |1602|206|228|1685|166|366|
| mul |11376|415|303|11056|245|481|
| qr |3742|276|464|4082|253|663|
| gcd |11254|691|658|11138|596|828|

INFERENCE: True P/N uses fewer lines on all eight tasks, and less W on abs, compare, subtract, quotient/remainder; sign-size less W on negate, add, multiply, gcd. P/N construction cheaper on abs/compare, equal across no other tested totals; sign-size cheaper on six tasks. Real P/N library has 401 resolved written sites over 12 definitions (including three helpers); sign-size 555. The direct case-select avoids repeated tuple field reading and numeric sign comparisons; offset corrections can cost more construction or arithmetic. A single 64-bit pair dominates multiply and gcd construction. This changes the proxy-level intuition: the prior equal-shape tuple proxy priced P/N abs at 578 versus sign-size 72, compare 596 vs596, and sub 2605 vs2141. Different exact implementation, no measured physical speedup implied. 
PROPOSED: retain the owner's two-row preference for readability/canonicality, with actual task data rather than claim uniformly cheaper. Sign-size can express negative zero and arbitrary tags; real choice has precisely two alternatives and distinguishes −1 (N(0)) from 0 (P(0)). But real case payload kind is not a static signed-natural guarantee in this trial: an arbitrary formed case may hold a tuple. An input validator must check payload domain; library experiments generated valid inputs, did not prove every possible admitted value is meaningful.
Across the 48 per-arm starts: W 30,579 versus 30,780 (P/N 201 fewer, about 0.65%); C 1,884 versus 1,467 (P/N 417 more, about 28.4%); canonical record lines 2,091 versus 3,048 (957 fewer, about 31.4%). This aggregate mixes tasks and magnitudes and is descriptive, not a weighting of future workloads.
Small separating executed cases: abs(P(0)) versus abs((0,0)): both return 0, real choice [9,0] in 10 lines, sign-size [43,2] in 18. Compare N(0) against P(1): both return less/tag0, real choice [15,0] in 16 lines, sign-size [83,4] in 32. These are direct consequences of using the tag-selected branch without constructing an intermediate numeric sign comparison; they are not tariff changes. Neg(N(0)) versus neg((1,1)) both returns +1, [37,3]/13 lines vs [49,5]/20 lines. Aggregate negate still favors sign-size on this broader six-pair set.
