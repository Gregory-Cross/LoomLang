# 0488 independent GCD certificate reader

Sources inspected: only delivery/gcd/program.json and bound inputs/reference/ocaml/PROGRAM-INPUT.md. No author explanations, input instances, predictions or actual results were read. This is a deduction from the written graph, not a run.

## Decoded check

Pool p0=7, p1..p7=0..6, p8=empty tuple. Let the offered seven slots in order be (a,b,d,u,v,w,z). The entry does the following:
- s0--s4 require length=7 (length of wrong kind yields none, not order.1 under natural comparison).
- s5,9,13,17,21,25,29 bind the seven fields in order.
- s33,37,41,45,49,53,57 each compare the corresponding field to itself and require order.1. Bound PROGRAM-INPUT.md gives order.1 exactly for equal naturals and none for wrong kinds. Thus all fields are natural, not signed integers, tuples or cases.
- s61 requires d>0 (comparison to p1=0, order.2).
- s65 and s69 obtain divmod(a,d), divmod(b,d); s73 and s79 require each remainder (slot 1) to equal zero.
- s85 tests equality of s87 and s94: a*u + b*w = d + a*v + b*z.
- Equal selects s103, which constructs truth.1(empty tuple); every written contrary branch constructs truth.0(empty tuple).

Thus the signed integer coefficients represented by natural differences are A=u-v and B=w-z. No truncated subtraction is used to represent their signs; the checked nonnegative equality is exactly a*A+b*B=d over the integers.

## What truth.1 proves

Assume the exact declared numerical meanings of add, compare, mul, positive-divisor divmod, tuple access, and analysis selection, plus admitted input, complete successful evaluation, and correct binding of this program and offered tuple. Then d is a positive common divisor (both remainders zero). Any positive common divisor e of a,b divides every integer linear combination a*A+b*B, hence e divides d. Since d>0, e<=d. Therefore d=gcd(a,b), for any natural a,b not both zero. This proof needs no primality, no bound on coefficient signs, and no search over divisors. It also covers one operand zero with the other positive.

A small separating check: (a,b,d)=(2,4,1) has d positive and both remainders zero, yet no integer combination of 2 and 4 equals 1: s85 is essential. An affirmative example is (6,4,2,1,0,0,1), since 6+0=2+0+4, with both remainders zero. This is hand reasoning, not a result capture.

## Limits and missing premises

- No mathematical false-positive counterexample exists under those arithmetic and binding assumptions. The bound reader text establishes natural comparison order and wrong-kind handling, length/index semantics, and a divmod syntax, but I found no a4-pair clause or full multiplication/division contract there. Therefore the extension's arithmetic meanings and admissibility are an explicit premise, not something re-established by this reader.
- A true result for the tuple supplied is not a certificate for a different externally named pair. For example the affirmative tuple (1,1,1,1,0,0,0) proves gcd(1,1)=1; reporting it as proof of gcd(2,2)=1 would be false. A caller must bind the two requested numbers and d to the respective admitted fields and verify the actual completed result belongs to this program and start.
- If gcd(0,0)=0 is the convention, the program intentionally cannot certify it: (0,0,0,0,0,0,0) fails s61. This is a coverage exclusion, not an affirmative unsoundness. For positive gcd, Bézout supplies integer coefficients; each can be split into its positive and negative parts, so some certificate exists in mathematical arithmetic. A particular truth.0 does not prove d is not the gcd: it may instead be a bad supplied certificate, e.g. (6,4,2,0,0,0,0) fails the equality. Exhaustion, refusal, malformed input or incomplete execution likewise proves no negative mathematical fact.
- The result is an accepted witness check, not an algorithm that computes gcd from a pair or invents coefficients. No claim about price, host support, wire bytes, native compilation, or actual successful run follows from the graph alone.

Disposition: the affirmative mathematical implication is sound under the stated premises; no independent execution evidence.
