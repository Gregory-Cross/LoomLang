# Forty runs of two Loom programs in two evaluators

Program 9 is `09-shortest-walk`, program 10 is `10-pell-least-solution`. The expected results were computed in Python from the graph (reachability and Bellman-Ford) or the equation (chakravala, compared with trying every y where y is below 200000) and written to `inputs.json` before the first run. "Rejected" means a result that is none of `shortest.0`, `no-path.0`, `unbounded.0` and `pell.0`; the column Result shows what came out. The three inputs marked "recorded" had no expected result.

Each input ran with an allowance of 10,000,000 work and 10,000,000 construction (`MAX_GRANT` of `examples/run.py`) in both evaluators. Both read documents of at most 8,000,000 bytes. "Same" means the same end, result and price in the Rust and the OCaml evaluator, in all runs of that input. "Edge" means: with exactly the price, and with a little more (one work and seven construction, Rust only), the same result at the same price; with one work less a stop that names work; with one construction less a stop that names construction.

| Input | What it is | True | Expected | Result | Work | Construction | Same | Edge | Check |
|---|---|---|---|---|---|---|---|---|---|
| 9-01 | negative edge costs | distance -1 | `shortest.0(⟨0,1⟩)` | `shortest.0(⟨0,1⟩)` | 10326 | 628 | yes | yes | ok |
| 9-02 | zero-cost cycle on the way | distance 6 | `shortest.0(⟨6,0⟩)` | `shortest.0(⟨6,0⟩)` | 9088 | 559 | yes | yes | ok |
| 9-03 | s = t, empty walk, a positive cycle at s | distance 0 | `shortest.0(⟨0,0⟩)` | `shortest.0(⟨0,0⟩)` | 4583 | 272 | yes | yes | ok |
| 9-04 | s = t, the walk given is a cycle of cost 0 | distance 0 | `shortest.0(⟨0,0⟩)` | `shortest.0(⟨0,0⟩)` | 6552 | 396 | yes | yes | ok |
| 9-05 | two negative cycles, neither on a way from s to t | distance 5 | `shortest.0(⟨5,0⟩)` | `shortest.0(⟨5,0⟩)` | 10021 | 624 | yes | yes | ok |
| 9-06 | three parallel edges, cheapest one used | distance 2 | `shortest.0(⟨2,0⟩)` | `shortest.0(⟨2,0⟩)` | 6167 | 363 | yes | yes | ok |
| 9-07 | three parallel edges, a dearer one used with its own cost as potential | distance 2 | rejected | `truth.0(⟨⟩)` | 4697 | 283 | yes | yes | ok |
| 9-08 | right distance, but the walk goes round the zero cycle: 5 edges, limit 3 | distance 6 | rejected | `option.0(⟨⟩)` | 7995 | 494 | yes | yes | ok |
| 9-09 | a walk that is not cheapest, potential raised to match it | distance -1 | rejected | `truth.0(⟨⟩)` | 6525 | 409 | yes | yes | ok |
| 9-10 | cheapest walk, one inner potential too high | distance -1 | rejected | `truth.0(⟨⟩)` | 5619 | 359 | yes | yes | ok |
| 9-11 | mask S not closed: point 2 left out, dearer walk claimed | distance -1 | rejected | `truth.0(⟨⟩)` | 5017 | 327 | yes | yes | ok |
| 9-12 | edge number 0 in the walk | distance 2 | rejected | `option.0(⟨⟩)` | 5746 | 334 | yes | yes | ok |
| 9-13 | edge number m+1 in the walk | distance 2 | rejected | `option.0(⟨⟩)` | 5777 | 336 | yes | yes | ok |
| 9-14 | selector 1: no walk from s to t | no walk | `no-path.0(⟨⟩)` | `no-path.0(⟨⟩)` | 2811 | 177 | yes | yes | ok |
| 9-15 | selector 1: there is a walk; mask leaves out t | distance -1 | rejected | `truth.0(⟨⟩)` | 3939 | 250 | yes | yes | ok |
| 9-16 | selector 2: negative cycle between s and t | no lower limit | `unbounded.0(⟨⟩)` | `unbounded.0(⟨⟩)` | 4280 | 277 | yes | yes | ok |
| 9-17 | selector 2: the cycle costs 0 | distance 6 | rejected | `truth.0(⟨⟩)` | 3467 | 228 | yes | yes | ok |
| 9-18 | selector 2: negative cycle reached from s, but no way on to t | distance 5 | rejected | `truth.0(⟨⟩)` | 4305 | 285 | yes | yes | ok |
| 9-19 | n = 1, no edges | distance 0 | `shortest.0(⟨0,0⟩)` | `shortest.0(⟨0,0⟩)` | 1727 | 110 | yes | yes | ok |
| 9-20 | n = 1, one edge from 1 to 1 with cost -1, selector 2 | no lower limit | `unbounded.0(⟨⟩)` | `unbounded.0(⟨⟩)` | 1782 | 124 | yes | yes | ok |
| 10-01 | d=2, period of length 1 (odd), x=3 y=2 | least solution | `pell.0(⟨⟩)` | `pell.0(⟨⟩)` | 5445 | 433 | yes | yes | ok |
| 10-02 | d=3, period of length 2 (even), x=2 y=1 | least solution | `pell.0(⟨⟩)` | `pell.0(⟨⟩)` | 7200 | 575 | yes | yes | ok |
| 10-03 | d=7, period of length 4 (even), x=8 y=3 | least solution | `pell.0(⟨⟩)` | `pell.0(⟨⟩)` | 14389 | 1170 | yes | yes | ok |
| 10-04 | d=13, period of length 5 (odd), x=649 y=180 | least solution | `pell.0(⟨⟩)` | `pell.0(⟨⟩)` | 23237 | 1968 | yes | yes | ok |
| 10-05 | d=14, period of length 4 (even), x=15 y=4 | least solution | `pell.0(⟨⟩)` | `pell.0(⟨⟩)` | 15929 | 1315 | yes | yes | ok |
| 10-06 | d=29, period of length 5 (odd), x=9801 y=1820 | least solution | `pell.0(⟨⟩)` | `pell.0(⟨⟩)` | 29462 | 2571 | yes | yes | ok |
| 10-07 | d=46, period of length 12 (even), x=24335 y=3588 | least solution | `pell.0(⟨⟩)` | `pell.0(⟨⟩)` | 56352 | 4918 | yes | yes | ok |
| 10-08 | d=61, period of length 11 (odd), x=1766319049 y=226153980 | least solution | `pell.0(⟨⟩)` | `pell.0(⟨⟩)` | 82897 | 8081 | yes | yes | ok |
| 10-09 | d=109, period of length 15 (odd), x=158070671986249 y=15140424455100 | least solution | `pell.0(⟨⟩)` | `pell.0(⟨⟩)` | 145305 | 15316 | yes | yes | ok |
| 10-10 | d=2, the second solution (17,12) | not the least solution | rejected | `truth.0(⟨⟩)` | 5401 | 429 | yes | yes | ok |
| 10-11 | d=4, a square; a0=2, row [2,1,4], x=3 y=1 | not the least solution | rejected | `truth.0(⟨⟩)` | 925 | 73 | yes | yes | ok |
| 10-12 | d=9, a square; a0=2, row [2,5,1],[3,1,6], x=1 y=1 | not the least solution | rejected | `truth.0(⟨⟩)` | 1547 | 125 | yes | yes | ok |
| 10-13 | d=7, a0=1 in place of 2, the rest right | least solution | rejected | `truth.0(⟨⟩)` | 1295 | 103 | yes | yes | ok |
| 10-14 | d=13, second row has a larger by one | least solution | rejected | `truth.0(⟨⟩)` | 7141 | 588 | yes | yes | ok |
| 10-15 | d=2, period given twice, x and y right | least solution | rejected | `truth.0(⟨⟩)` | 3917 | 312 | yes | yes | ok |
| 10-16 | d=7, last row cut off, x and y right | least solution | rejected | `truth.0(⟨⟩)` | 10926 | 886 | yes | yes | ok |
| 10-17 | d=7, x=1 y=0 (solves the equation, but y is 0) | not the least solution | rejected | `truth.0(⟨⟩)` | 14318 | 1166 | yes | yes | ok |
| 10-18 | mode 1, d=13, x=18 y=5 | x²-dy² = -1 | recorded | `pell.1(⟨⟩)` | 18716 | 1552 | yes | yes | ok |
| 10-19 | mode 1, d=7 (even period), x=8 y=3 | x²-dy² = 1 | recorded | `truth.0(⟨⟩)` | 14259 | 1162 | yes | yes | ok |
| 10-20 | mode 2, d=7, x=0 y=0 | x²-dy² = 0 | recorded | `pell.2(⟨⟩)` | 14294 | 1164 | yes | yes | ok |

Inputs 9-08, 9-12, 9-13 are rejected with `option.0(⟨⟩)`, not with `truth.0(⟨⟩)`. In a first round of these runs a rejection was expected to be exactly `truth.0(⟨⟩)`, and the check complained about these inputs. The expectation was then widened to "none of the four positive results". In both evaluators the end, result and price were the same in the two rounds.

## Exactly one kind of certificate for each graph

For each different question of program 9 above, one certificate of each kind was built and run in both evaluators. For the true kind it is built from the solution of the graph; for the other two it is one attempt each. So a rejection here shows that this attempt fails, not that every certificate of that kind does.

| Question of input | True kind | distance | no walk | no lower limit |
|---|---|---|---|---|
| 9-01 | distance | accepted | rejected | rejected |
| 9-02 | distance | accepted | rejected | rejected |
| 9-03 | distance | accepted | rejected | rejected |
| 9-04 | distance | accepted | rejected | rejected |
| 9-05 | distance | accepted | rejected | rejected |
| 9-06 | distance | accepted | rejected | rejected |
| 9-14 | no walk | rejected | accepted | rejected |
| 9-16 | no lower limit | rejected | rejected | accepted |
| 9-19 | distance | accepted | rejected | rejected |
| 9-20 | no lower limit | rejected | rejected | accepted |

## Faults put in on purpose

Each fault was put into a copy of a real record that had passed, and judged by the same function. For the fourth one the runs around the price were repeated in both evaluators.

| Input | Fault | Caught | First complaint |
|---|---|---|---|
| 9-01 | expected distance raised from -1 to 0 | yes | rust: expected shortest.0(⟨0,0⟩), got shortest.0(⟨0,1⟩) |
| 9-02 | work price in the Rust output raised by one | yes | large: the evaluators differ: {'end': {'result': 'shortest.0(⟨6,0⟩)'}, 'paid': [9089, 559]} / {'end': {'result': 'shortest.0(⟨6,0⟩)'}, 'paid': [9088, 559]} |
| 9-16 | result of both evaluators swapped with that of input 9-14 | yes | rust: expected unbounded.0(⟨⟩), got no-path.0(⟨⟩) |
| 9-03 | true price taken as one work and one construction higher, edge runs repeated | yes | work-1, rust: expected a stop for work, got {'result': 'shortest.0(⟨0,0⟩)'} |
| 10-10 | rejected Pell input 10-10 reported as accepted by both evaluators | yes | rust: expected a rejection, got pell.0(⟨⟩) |
| 10-05 | expected rejection of an accepted input | yes | rust: expected a rejection, got pell.0(⟨⟩) |

Total running time 60 seconds. These are single runs, not a proof: they show the statements for these inputs only.
