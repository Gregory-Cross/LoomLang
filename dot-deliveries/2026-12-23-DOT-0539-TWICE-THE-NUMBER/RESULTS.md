# Exact numerical evidence

Verdict: universal +/− law OPEN; no counterexample in decided pairs; nearest no-sub variant has a counterexample at 191.

## Fixed-excess exhaustive theorem
Reader full E10/W24: 916,728 state visits, max memo 91,526, 1,901 targets including 1, 1,792 evens, zero failures (115.283334s under the 4GiB cap, no cap reached). See reader-full-E10.jsonl, reader.md and CROSSCHECK. Independent C++ searches D4/H21, D5/H25, D6/H29 complete, no failures and identical overlaps. The independently cross-checked 2E+4 width theorem is the reason this finite E10 test extends to **all sizes** in this excess class; not a universal statement for arbitrary D.

## The closest counterexample

EXACT for **addition only**, with unchanged result width price b(z):
C_+(191)=51, C_+(382)=59, but append-double price is b(382)=9, giving 60. Strict saving 1. Least positive n for this variant: ascending-chain branch-and-bound solved all n=1..382, every n<191 satisfies equality; first 191 strict. The positive-only canonical increasing order is sound because all useful operations forming an ancestor of target use strictly smaller positive integers (0+z duplicates and excluded), so sorting useful results by value preserves dependencies and cost; any value greater than target cannot be its ancestor. DFS explores every addition of earlier values >maximum and ≤target. Its only optimization prune is current cost plus lower bound from last necessary maximum doublings ≥ existing feasible binary or improved witness. Target t needs q=ceil(log2(t/m)) future maximum rises at current max m; kth-from-last must be ≥ceil(t/2^k); sum of their minimum costs cannot exceed actual suffix price (any extra rises only add cost). Thus no lower value omitted. Verify each emitted value is sum of previous values, total cost. Cross-check two endpoints with full-set search mode4 (does not assume increasing order), identical exact bounds. Logs offset-0.log/no-sub-crosscheck.log.

One optimum for 191 (ascending values after 1): 2,3,6,7,14,15,30,44,88,103,191.
One optimum for 382: 2,4,5,9,14,23,46,92,184,198,382.
These are constructed and checked by independent solver; different optimum in full-set solver at 191, same cost. Exact +/− prior 0531 C(191)=44, C(382)=53. Subtraction improves n by7 and double by6, precisely removing the positive-only defect drop. This directly refutes a blanket argument that width weights alone stop the ordinary counterexamples.

All nine addition-only offsets b(z)+K at K=0,1,2,4,8,16,32,64,128 completed 382 exact targets each. In each least strict counterexample n191. At that n, C_K(191)=51+11K and C_K(382)=59+11K. Appending costs 9+K, difference −(1+K). Same optimum witnesses (11 steps) and exact search for each K, not reliance on length theory. These variants combine no subtraction and the numerical offset; not an observation about the original +/− domain.

## Other close variants

Primary six variants all 1..200 exact; 100 doubling pairs each, none unequal on this prefix. Modes: −1/0/+1/+2 result width offset with subtraction; 3 larger operand width (max x,y bit-length); 4 original width result without subtraction. Independent Dijkstra enumeration (separate subset search) 19/19 for each mode n2..20, 114/114, every returned witness checked and primary mode0 overlaps prior exact. Additional selected values 191,382,743,1486,1479,2958 tested for modes −1,1,2,3, with capped cases reported in variant-targets.log. No other failure established. Sample n191,382:
| Weight (subtraction allowed) | C(191) | C(382) | price on double |
|---|---:|---:|---:|
| b−1 | 35 | 43 | 8 |
| b | 44 | 53 | 9 |
| b+1 | 53 | 63 | 10 |
| b+2 | 62 | 73 | 11 |
| b(max operand) | 37 | 45 | 8 |

For larger operand prices, competing derivations of same new z need distinct costs; exact solver keeps cheapest over all pairs. Lower bound per new maximum of width w at least w−1, correct even if it was formed by subtraction later (price=max operand width). All absent exact results UNKNOWN, not successes.

## How target search proves lower bounds

search.cpp explores finite available sets, tries every legal addition and nonnegative subtraction except repeats, and memoizes a failed set at greatest exhausted budget. Future achievable cost depends only on set. For any new result z final target, valid price lower bounds are exact width price for width-offset modes, b(z)−1 (at least1) for larger-operand mode. At current maximum m<t, q=ceil(log2(t/m)) growth steps needed; for each of last q of these, maximum ≥ceil(t/2^j). Every real chain incurs at least sum of lower prices of those last q (an overshoot only increases maximum; final t may additionally be charged); if m≥t but t missing, pay ≥lower price(t). Apply this to remaining budget and enumerate all candidate values with cheapest producing op. Iterative budget from lower bound through known binary upper, success after every lower failed budget; exact if complete. Cap interruption reports current lower and binary upper, does not assert failed budget. Signed integer overflow check caps instead of silently pruning. Positive costs ensure finite chain budget. Independent Dijkstra controls omit 0 only when useless; exact witness replay in verify_search.py. 

## Original-weight targeted outcomes and bounds

53 targeted attempts, 39 EXACT and 14 UNKNOWN under the frozen 5-second per-target cap. Two 20-second retries of next Thurber members improved exhausted lower budgets but remained unknown: C(2951)∈[94,122], C(5902)∈[106,135]. C(5895)∈[105,138], C(11790)∈[118,152]. First strict ordinary length example stays unknown: C(375494703)∈[444,652] (separately published path yields upper536), C(750989406)∈[474,682] (separately published path upper529). These are genuine information bounds, not decisions. Known exact 0531 pairs 191/382=44/53,743/1486=70/81,1479/2958=82/94 unchanged where rerun. The combined old table plus new exact results (VERIFY.log) totals 815 distinct exact targets and 416 decided positive doubling pairs, no unequal. These include overlapping prior 783 targets, not 815 new. Near power windows at 512,1024,2048,4096 and their doubles list exact costs/witnesses and remaining caps in targets.log. No claim that UNKNOWN rows satisfy law; no further large-n budget consumed for mere runtime.
