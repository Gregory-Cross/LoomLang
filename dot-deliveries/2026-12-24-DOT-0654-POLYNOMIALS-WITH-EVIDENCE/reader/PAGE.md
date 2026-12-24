# Check polynomial evidence, not a solver's opinion

Write the monic polynomial's integer coefficients from constant upwards (last 1); nonconstant required. A certificate may be
- “factors”: two monic positive-degree integer factors whose product is exactly the question; gives answer.0(⟨⟩), reducible;
- “Eisenstein”: p in {2,3,5,7}, shift s=0 or 1, every coefficient except the leading one of f(x+s) divisible by p, and constant not divisible by p²; gives answer.1(⟨⟩), irreducible;
- “mod”: one or two rows of small primes and all monic irreducible factors of f modulo each prime, repeated with multiplicity. Verify factor product and irreducibility of each factor (test all monic divisors through half degree); rule out every proper candidate factor degree 1..floor(n/2) across the rows. Gives answer.2(⟨⟩), irreducible.
Natural 0 means evidence not shown, never “the opposite.” An unfinished or grant-limited run is unknown too. The bounded finder searches only those primes/shifts, not all possible evidence. The proposed E4 program is a candidate effective checker, not an installed authority. Mathematical proof and program/implementation correspondence separately checked.

Reader exercise: f=x⁴−10x²+1. At p=2, f=(x+1)^4; at p=3, f=(x²+1)^2. Which proper-degree possibilities do these complete factor lists leave? For shift 0 constant 1; shift1 constant −8 and cubic coefficient4. Can the listed two modular rows or Eisenstein (either shift, any listed prime) prove irreducible? What should a checker report if these are the only certificates offered? Mathematical fact to use: f is irreducible over Q (it is the minimal polynomial of √2+√3); the two certificates need not establish every true statement.
