# Independent page-only reader: polynomial certificates

Read only PAGE.md. No author proof, implementation, corpus, or execution consulted. Predictions are conditional on the page's domain, a well-shaped encoded certificate and ordinary completion.

## My own polynomial

Take f(x)=x²+x+2, constant-first coefficients [2,1,1]. A single modular row at p=3 consists of f itself, [2,1,1]. Its product is f modulo 3. The monic linear divisor test is complete: at x=0,1,2 its residues are 2,1,2 respectively, so no root and no monic degree-one divisor. Thus the factor is irreducible of degree two over F₃. The sole proper candidate degree 1 cannot be formed from the complete degree list [2]. The stated modular certificate should yield answer.2(⟨⟩), certifying irreducibility over Q. It does not claim a finder will discover this row within a resource grant.

For contrast, [2,3,1] gives x²+3x+2=(x+1)(x+2). The factor certificate has lists [1,1] and [2,1], monic and both positive degree. Multiplication coefficient-by-coefficient gives [2,3,1], so expected answer.0(⟨⟩), reducible. The result constructor is not the natural zero used for unshown evidence.

## Page exercise

For x⁴−10x²+1, modulo 2 the four factors x+1 give degree multiset [1,1,1,1], admitting both proper candidate degrees 1 and 2. Modulo 3 the two factors x²+1 give [2,2]: no root in F₃, so both are irreducible; degree 2 remains possible, degree 1 does not. Their intersection is {2}. Thus these two rows do not disprove EVERY proper factor degree. The modular route fails to establish irreducibility.

For shift 0 the constant is 1, divisible by none of the listed primes. For shift 1 the polynomial is x⁴+4x³−4x²−16x−8. Only prime 2 among the allowed set can divide constant −8; its square 4 also divides −8, violating the required condition. Neither shift can supply the listed Eisenstein certificate. If the listed unsuccessful certificates are all that is offered, the checker must yield natural 0 (evidence not shown) on ordinary completion, or unknown on resource refusal. Given the page's stated mathematical fact, this example is irreducible even though these evidence forms do not establish it.

## Limits

The page clearly distinguishes reducible evidence, two kinds of irreducibility evidence, and absence of established evidence. Its stated domain is nonconstant monic integer polynomials, Eisenstein primes {2,3,5,7} and shifts 0 or 1, and one/two small-prime modular rows with complete multiplicity lists. It does not specify the exact allowed modular-prime set or bound, certificate wire types/encoding, or tariff numbers. The reader's p=3 example is conditional on that example's very natural prime being permitted (the exercise explicitly uses 3). No result implies completeness of the bounded finder, a converse to any sufficient irreducibility test, source-to-implementation correctness, installed authority or performance. A rejected certificate is not a reducibility or irreducibility verdict; an unfinished run is similarly unknown. One small concrete input-format example and explicit modular prime range would aid independent use.
