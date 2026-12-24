# Page-only novice exercise reader (mathematics, not Lean)
Sources: PROVE-before.md SHA-256 382f4a7bc6dc33ab0dd94041be8a4f9c6f7ed709c972eb2f1dba29806127b88f; EXERCISE.md SHA-256 33665dce4e3db20ef707d88ce42c9ebe7c1aa03afe90cefa7c7a0ccb38292caa. No solution or author code read. The initial plain-text reading exposed all three collapsed hints at once, so I cannot honestly claim a blind before-hint trial. Instead I record staged paper attempts, with my own first input not suggested by the hints. No Lean run.

## Initial attempt (before deliberately working the hint sequence, hints already visible)
Input (14,9): subtract 9 from 14 -> (5,9); subtract 5 from 9 -> (5,4); subtract 4 from 5 -> (1,4); subtract 1 from 4 -> (1,3) -> (1,2) -> (1,1), return 1. I expect the answer because the numbers are coprime. At every nonterminal call both numbers are positive and one decreases; their sum should prove termination. I know the Euclidean invariant that subtracting the smaller preserves common divisors. I initially do not know how the proof in words establishes the actual evaluator run (the Page's square example uses an extra bridge theorem for Runs), or the numerical allowance.

Initial tool reading timestamp: 2026-12-24T18:19:37Z (UTC system clock reported by tool). This is a staged reasoning trial, not a timed human subject.
Initial attempt frozen: 2026-12-24T18:19:48Z

## Hint 1 deliberate step: trace and decrease
For its suggested input (15,6):
- (15,6), sum 21: a>b and b>0, subtract b.
- (9,6), sum 15: same branch.
- (3,6), sum 9: a<b and a>0, subtract a from b.
- (3,3), sum 6: first return line applies, return 3.

Every recursive step has strictly positive smaller operand, which is subtracted from the sum. Both arguments remain natural; a+b is a nonnegative integer and cannot decrease strictly forever. This answers termination independently of fuel, provided the mathematical steps are allowed to execute. A fuel stop may happen earlier.

Remaining task before Hint 2: show why the output divides both original numbers and why every original common divisor divides it, not just why the trace terminates.
Stage 1 frozen: 2026-12-24T18:20:00Z

## Hint 2 deliberate step: common divisors invariant
Write d|a to mean a=d times a natural. When a>b>0, if d|a and d|b then d|(a-b), and d|b still; conversely if d|(a-b) and d|b then d|((a-b)+b)=a. To justify the subtraction: for d>0, write a=dq,b=dr and infer q≥r; then a-b=d(q-r). For d=0, no d divides a positive operand, so the equivalence is immediate on a positive recursive input. Swapping a and b gives the other recursive branch. The set of all common divisors is exactly preserved; no candidate divisors are lost or manufactured.

Remaining task before Hint 3: explain the return cases including (0,0), then use an induction whose recursive parameter really decreases. The sum is better than a alone, because in (3,6)->(3,3) the first operand stays fixed. The amount of allowance still needs an event tariff, not just a greatest-divisor proof.
Stage 2 frozen: 2026-12-24T18:20:10Z

## Hint 3 deliberate step: complete proof in words
Claim for all natural a,b: the mathematical procedure terminates and returns a number g such that g divides both and each common divisor divides g. Strong induction on S=a+b, i.e. assume the claim at every smaller sum.

1. If a=b, return a. Certainly a divides a (including 0=0·1), and every common divisor divides a. In the special case a=b=0 all naturals divide 0, and no positive g satisfies the universal condition since g+1 does not divide a positive g. Thus this case really includes gcd(0,0)=0.
2. If a<b and a=0, return b. Every divisor of b also divides 0, so the common divisors of 0,b are precisely those of b; b itself is among them.
3. If a>b and b=0, return a by the symmetrical reasoning.
4. If 0<a<b, the next pair (a,b-a) has sum b<S. The induction hypothesis returns its greatest common divisor; Hint 2's equivalence says it is also a common divisor of a,b and every original common divisor divides it. So it is the required result.
5. If 0<b<a, the next pair (a-b,b) has sum a<S, and the symmetrical invariant and induction hypothesis give the required result.

Each nonterminal step consumes at least one unit of S, so the number of recursive edges is at most S and the number of invocations at most S+1 (including the terminal invocation). The bound applies also to S=0. The actual trace (15,6) has 3 recursive edges and 4 calls despite bound 22 calls. The illustrative input (1071,462) can be traced:
(1071,462) -> (609,462) -> (147,462) -> (147,315) -> (147,168) -> (147,21) -> (126,21) -> (105,21) -> (84,21) -> (63,21) -> (42,21) -> (21,21), result 21.
Every invoked branch and arithmetic operation is finite. If per-round costs are bounded in each axis for natural states with sum at most S, taking (S+1) times those per-round bounds, including recursive call or return administrative fees, and adding entry charges would give sufficient W and C. More directly, for any fixed input a,b the reference price is the sum over the concrete reached branch events. These arguments do not compute exact allowance: the exercise does not supply the resolved program or rules assigning W,C to each event, and changing guard order can preserve mathematical answers but change reached event/price sequence. Interruption, allowance refusal or unsupported physical execution is not evidence of a wrong GCD.

## Learning and limits
The first two hints teach the needed invariant and the well-founded measure well; hint 3 makes the proof structure explicit. I was not lost on elementary mathematics, including zero. The point that remained unclear for a novice reading the preceding page is how to produce an actual general Lean proof for this particular two-argument recursion. The square tutorial shows a one-variable successor induction and mentions strong recursion with accumulator, not precisely induction generalized over a pair (for example, a statement quantified over every pair of sum less than S). A useful fourth hint would ask the reader to state that induction hypothesis in words, then distinguish the source-level value equation, the mathematical termination proof, the existing value_of_run bridge and a separate sufficiency/price proof. Page-only this is a mathematics exercise, not enough material for exact numerical pricing or verified source/evaluator agreement.

No source or evaluator run: the above is a conditional elementary proof of the written algorithm, not a kernel proof of Runs, a native claim or an observed result. The reading began with the R0 learner pack; I have not inspected the later R1. If its zero-check ordering differs, the paper argument still works when its return branches cover the same zero cases, though trace event order and prices must be recalculated for the actual source.
Stage 3 frozen: 2026-12-24T18:20:47Z
