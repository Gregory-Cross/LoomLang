# Round 1, notation-sheet-only learner
Start from command clock: 2026-12-23T14:18:03Z
Program edits completed at about the end clock below.
Read only the task sheet and round-1 notation sheet; did not run a parser, a program, hidden cases or evaluator. All attempts are complete in the sense of having written a candidate, not validated.

1. SUM: walk by index; recursively add current item to suffix sum.
2. MAX: index walk with current best; larger chooses between current value and accumulator.
3. REVERSE: reverse linked chain by moving head to an accumulating chain.
4. SORT-CHECK: first check evidence length using saturated sub, then check adjacent values at increasing index and exact difference.
5. EUCLID: handle zero arguments, then subtract smaller from larger recursively.
6. SEARCH: distinguish tree forms by arity; short-circuit search of the right branch after left succeeds.
7. FACTORS: reject factors below two and multiply into accumulator recursively by repeated addition.
8. COUNT: count equality with helper and sum with suffix count.
9. DOT: walk along both equal-length tuples and recursively sum products, computed by repeated addition.
10. CHECK-SQUARE: lower and upper bound via multiply; attempt a let binder to share k+1.

Confusions/uncertainties: get guarantees none on wrong kind/out of range, but the sheet was not explicit whether valid access is the naked value or a wrapped some case. I assumed the naked value, justified by the stated zero construction charge. I took site trees to require unique occurrence references even across unchosen branches, and chose to duplicate small branch bodies accordingly. Not sure whether site definition order matters; children were written before their parent in final drafts. I used named call helpers as arithmetic operands because the stated prohibition targets direct or let-body-peeled choose and explicitly suggests calling a helper. The last task uses read result in the body of the let named result (not the site that defines the value). No feedback yet.
End from command clock: 2026-12-23T14:19:05Z
