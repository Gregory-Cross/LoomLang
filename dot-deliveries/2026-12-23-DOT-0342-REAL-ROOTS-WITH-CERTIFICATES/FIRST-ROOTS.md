# Count roots without rounding
PROPOSED educational example, exact arithmetic only in the checker.
A real root is a real x where a polynomial equals zero. Repeated roots count once here.
For P=x²−1 there are two real roots, −1 and 1.
Instead of trusting a numerical plot, supply a chain of signed integer polynomials.

## The certificate
Start with P0=P and P1=P', its derivative.
For x²−1 these are x²−1 and 2x.
The next polynomial is 1 because
2(x²−1) = x(2x) − 2(1).
The last division says 2x = (2x)·1 − 1·0.
Each row supplies A,B,Q,R with A,B positive integers, R of smaller degree,
and proves A P_i = Q P_(i+1) − B R exactly by multiplying coefficients.
The checker includes P,P' and the nonzero remainders in sign order.
It requires the final division has zero remainder and no later row.

At −∞ the signs of x²−1,2x,1 are +,−,+: two variations.
At +∞ the signs are +,+,+: zero variations.
The difference is 2−0=2. This is the number of distinct real roots.
Multiplying a chain member by a positive constant may change the arithmetic price,
but not its signs. A negative multiplier would not be safe.

## Why it works
INFERENCE. The identities preserve a common divisor; the final polynomial is gcd(P,P')
up to a nonzero constant. Divide all members by it for the proof, not the computation.
Now the first member has simple roots and adjacent members share no root.
At a zero of an interior member its neighbors have opposite signs, so the number
of variations on the two neighboring pairs does not change when passing it.
At a zero of the first member H0, H1 has the sign of H0' (with positive multiplicity).
The first pair changes from opposite signs to equal signs, losing one variation.
Therefore the variation decreases by one exactly at each distinct root.
The common divisor multiplies all signs together on either side, so it cannot change
the count of adjacent differences. Repeated roots need no factor search.

## Ends of intervals
We count (a,b], excluding a and including b, and use signs just to the right of both.
A zero at the endpoint is resolved by the first nonzero successive derivative,
whose sign is the sign just to the right. Fractions use a positive denominator.
For (0,1] the polynomial (x−1)² has one distinct root.
A nonzero constant has zero roots. The zero polynomial has infinitely many roots,
so its finite claim is refused. A negative leading coefficient is handled as written.

## Why exact arithmetic?
Let b=2^53 and P=(x−b)²−1.
It has two distinct roots b−1,b+1, and discriminant 4.
In binary64 the expanded constant b²−1 rounds to b².
The rounded discriminant is 0, suggesting only one double root.
Our exact integer chain still proves two. Not a claim about every numerical solver.

## Try it
SOURCE: Linux E3 reference, unchanged semantic code, workshop 0302.
Use the complete start-constant-primitive.json in this packet to see a simple zero count.
Set E3 to your matching reference evaluator in the packet directory.
```sh
E3=/absolute/path/to/build/evaluator
ulimit -v 1048576
"$E3" DOT0342/constant-primitive ordinary program-stdin "$(wc -c < start-constant-primitive.json)" < start-constant-primitive.json > record.jsonl
```
The final line contains sturm.0(0), an accepted zero count.
sturm.1(⟨⟩) is a refused claim, not an accepted count.
Work measures paid reference operations; construction counts formed logical cells.
Running out of either allowance or a host cap establishes no count.
Use RUN.md to replay the other exact starts. The certificate is supplied, not found by Loom.
