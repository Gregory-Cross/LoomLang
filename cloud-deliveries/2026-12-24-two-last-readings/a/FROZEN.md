# What a yes of programs 08 and 06 must mean

Frozen 2026-12-24T07:56:44Z, from `examples/08-prime-proof-tree` and `examples/06-check-a-double` (program, page) and `examples/run.py` alone. Seen before: the package's INSTALL.md and its list of files. Not seen: any Lean file, FROZEN.md or REPORT.md of the package.

## Program 08

A run: the definition `check` on one value, under a grant (W, C) of natural numbers, with observer ordinary or linked-exact.

1. **Sound.** For every value v, every grant, both observers, and both with and without a schedule for stopping: if the run ends in the result `prime.0(⟨⟩)`, then v is a pair ⟨n, claim.0(c)⟩ with n a natural number, and n is prime: n ≥ 2 and every divisor of n is 1 or n. No hypothesis on v (it may be ill-formed), none on the size of n, none on the grant.
2. **Exact.** Call a certificate c *good for n* by recursion on c:
   - c = pcert.0(⟨⟩) (exactly the empty tuple) and n = 2; or
   - c = pcert.1(⟨g, R⟩), n > 2, 1 < g < n, R a tuple with at least one row ⟨q, k, t, c'⟩ (length exactly 4), where the q rise strictly from above 1 and stay below n; 1 ≤ k ≤ n − 1, 1 ≤ t ≤ n − 1; q·t = n − 1; c' good for q; g^t mod n ≠ 1; and the product of the q^k is n − 1; and g^(n−1) mod n = 1.
   
   If c is good for n, a run with **enough** allowance ends in `prime.0(⟨⟩)`. "Enough" must be said: with too little it ends in a stop. So the backward half has the form "there is a bound B such that every grant with W, C ≥ B gives yes", or "some grant gives yes"; the first is stronger. The forward half needs no condition.
3. **Not in the statement, and to be said:** a no is not "n isn't prime"; every prime has a good certificate (Lucas' converse), so "n is prime iff some certificate is accepted under some grant" is a further theorem, provable, but only if proved.
4. The two other claims of `check` (composite, unknown) and `power_demo` are outside.

## Program 06

For every value v and grant: a result `truth.1(⟨⟩)` implies that v is a tuple whose places 0 and 1 are natural numbers n, q with n = 2q. The program never asks for the length of v: **a longer tuple ⟨n, q, …⟩ is accepted too**. So a statement that says "v is a pair" for every v is false, and one that begins with a pair is right but says less. A result `truth.0(⟨⟩)` on ⟨n, q⟩ implies n ≠ 2q. With enough allowance a pair of naturals always gives one of the two.

## Traps for the statement in Lean

- a "value" defined by a second evaluator, not by the run: then a yes speaks about the wrong thing until a bridge is proved in both directions;
- a value where no run returns one (vacuous yes), or none where a run returns (vacuous theorem);
- `choose`/`Exists` over fuel or allowance with no uniqueness;
- "prime" defined by the author in a way that isn't primality;
- the program in Lean not that of program.json.
