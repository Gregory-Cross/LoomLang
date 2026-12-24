# The definitions, one by one

Read by hand in the Lean text; the examples are in `Shelf/Proved.lean` of patch 0004 and Lean checks them. Four planted false ones were refused (a price off by one, the period twice called right, a walk called impossible that exists, a right a0 called wrong).

| Definition | Says | True for | False for |
|---|---|---|---|
| `Walk G s t es` | es is a list of edges of G, each beginning where the last ended, from s to t; empty only from a point to itself | 1→2 by the one edge | 2→1; an edge that G hasn't got |
| `cost es` | the sum of the costs, repeats counted | 2 − 5 + 2 = −1 | 3 for the edge of cost 2 |
| least, in program 09 | no walk in the same graph from s to t, of any length, costs less | cost 2 with one edge | the dearer of two parallel edges |
| `Reach` | some walk | 1 to 2 | 2 to 1 |
| solution and least, in program 10 | written out in the theorem: x, y > 0, x·x = d·y·y + 1, x ≤ X and y ≤ Y for every solution with Y > 0 | (3,2) for d = 2 | (17,12) isn't least, (4,2) is no solution |
| `floorBound d a0` | a0² < d < (a0+1)² | 7, 2 | 7 with 1 or 3; 9 with any a0 |
| `checkedRows` | the rows are the first period, to its end and no further | the four rows of 7 | two exchanged, the period twice, the last row missing |
| `Runs P σ x k o` | some steps lead from the start to the end o; every program, input, schedule and allowance has exactly one o (`run_exactly_one`, in E3) | input-1 of the shelf | the same with one unit of work less |
| `Returns P x v p` | at every allowance that covers p the run returns v, pays p; at every other it is refused | input-1 at (3678,222), input-2 at (3015,181), Pell input-1 at (5445,433), input-2 at (5401,429) | another value; (3677,222) |
| `finiteAnswer`, `noPathAnswer`, `negativeAnswer` | some certificate of that kind, for just this graph and these points, is accepted at some price | the edge 1→2; no edge; a loop of −1 | with no edge only the second holds |

So none of the theorems is empty: each hypothesis is met by a run that Lean computes.
