# EXPECTED, reader 6, result 0339

Written 2026-12-23T08:25:35Z.
Read before this: the task, the program graph PROGRAM-E3.json (printed), the list of file names, and the earlier review of 0319 (which contains a proof and results, so I'm not blind to them). Not opened: REPORT, FIRST-PRIME, GROWTH, READER, FREEZE, RUN, MATH-MODELS, TESTS, all scripts and logs of 0339.

## Statement
Input (n, claim). `check` answers prime.0, composite.0, unknown.0, or something else ("no": truth.0 or option.0).

**Sound.** (n, claim.0(c)) -> prime.0 implies n prime; (n, claim.1(d,e)) -> composite.0 implies n composite.
**Complete.** Every prime has a c that gives prime.0; every composite has (d,e). (With enough grant. A cut run says nothing.)

Acceptance A(n,c): c = leaf with empty payload and n = 2; or c = node(g, rows), n > 2, 1 < g < n, rows nonempty (q,e,t,c'), q strictly rising, e >= 1, q t = n-1, A(q,c'), g^t != 1 mod n, product of q^e = n-1, g^(n-1) = 1 mod n.

Proof idea of soundness, induction on c. The q are primes by induction and their powers multiply to n-1, so they are ALL primes dividing n-1. The order of g divides n-1 but no (n-1)/q, so it is n-1. So n-1 different units exist among 1..n-1; each of these is a unit; n is prime.
Completeness: the unit group of a prime is cyclic; induction on q | n-1 (q < n).

## Special cases
- n = 0, 1: no, also with leaf. n = 2: only leaf; node refused. n = 3: g = 2, row (2,1,1,leaf).
- n = 4: leaf refused; (2,[(3,1,1,c3)]): 2^1 != 1, 2^3 = 0 mod 4, so only the last power refuses it. g = 5 refused by g < n. 5^1 is returned unreduced by pow (exponent-one shortcut), so 5 != 1 passes the row though 5 = 1 mod 4. Then in edition 3 addmod subtracts n only once: mmul(5,5,4) stays >= 4, so the last power refuses in edition 3 even without the guard. With a true mod operation (edition 4) 5^3 = 1 and 4 is accepted. So: g < n is necessary in edition 4, redundant for soundness in edition 3.
- prime powers p^k, k >= 2, odd: unit group cyclic of order p^(k-1)(p-1) < n-1. Refused. 2^k likewise.
- Repeated factor: refused by the strict order of q. If the order were dropped, still sound (only a certificate form changes).
- Factor equal n: q t = n-1 excludes it; q < n redundant.
- g = 0: g^(n-1) = 0. g = 1: fails row 1. g >= n: bound.
- Exponent-one shortcut: harmless exactly because 1 < g < n.

## Damaged programs I expect
Unsound when removed: leaf n = 2; q t = n-1; child prime; power != 1; whole product; last power; both calls (rows, prime); d e = n (then a prime is called composite).
Redundant (equivalent): second tests of kind (compare with zero gives none for a wrong kind, and a following compare refuses too), n > 1, n > 2 at the node, g > 1, q < n, t >= 1, t <= lim, e <= lim, length(rows) > 0, the test after prod, g < n (edition 3).
Only the form: row length 4, payload length 2, leaf payload empty, strict order.
Systematic faults on the real graph: every site replaced by each constant literal; every case: each arm forced, each pair of arms swapped, each arm replaced; every compare: thresholds moved by one at either operand; exchange of prim operators; operands swapped; each local read replaced by each other binder in scope; each literal by each other literal; each call replaced by one of its operands; let-skips. Expect some thousand damaged programs; most noticed; the unnoticed are mostly redundant guards and prices. I expect some unnoticed and unsound faults in the arithmetic helpers (doubling chains with special operand patterns) and in guards of composite claims, because a set made for eight models needs luck to see them.

## Controls
1. My walker of the graph against the reference evaluator, answer, W, C, events; plant: wrong price or damaged program must differ.
2. The mathematical definition written by me against the walker on all tests; plant: drop one condition.
3. Attack: exhaustive box; plant: drop a guard and see a composite accepted.
4. New tests must see the damaged programs they are for, and the reference evaluator must give their expected answers.
