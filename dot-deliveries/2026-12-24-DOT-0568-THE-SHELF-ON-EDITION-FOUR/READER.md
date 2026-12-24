# 0568 independent program-only reading of 08

SOURCE q0568/delivery/programs/08.json SHA256 4760eeae32bdf8e59c22644d47141e776d5c75d8763ebe94604bcbae48b45287. Inspected only this JSON, no author comments, visitor page, results/test data or implementation source; used a local pretty-printer for AST expressions (not evaluation). Independent description frozen before visitor page comparison.

## What the program checks

Entry is check(input), a proposed claim verifier for a supplied natural-number primality or compositeness certificate. It does not search for a factor or discover a primality proof. Expected input is a two-field tuple [n, claim]. It tests tuple length exactly 2 and compares n to natural zero (kind-sensitive natural operations). The claim choice has count3:
- claim.0(certificate): call prime(n,certificate); if truth true, return literal prime.0(empty); if false, return truth.0(empty).
- claim.1(payload): require n>1, payload tuple length2, both fields a,b natural >1 and <n, multiply a*b and test equality to n. Then return composite.0(empty); failed checks give false.
- claim.2(payload): require empty tuple payload; return unknown.0(empty). No primality/compositeness judgment, n=0/1 not ruled out by this branch.
Wrong shape/kind may make an analysis return bare option.none rather than truth false; do not claim uniformly malformed→false. Work/construction/other limits can prevent an answer. A positive returned prime/composite claim is distinct from truth.1 of internal checker. Positive answers are conditional on obtaining exact program semantics.

## Recursive primality certificate

prime(n,c) requires n>1, then analyzes c against pcert count2.
- pcert.0(payload): n must equal 2 and payload must be empty tuple. This is recursion base.
- pcert.1(payload): n>2 and payload exactly [g,fs]. Requires natural g>1 and g<n. fs must be tuple (length used as loop len); set lim=n−1. Invoke rows(n,lim,g,fs,0,1,1,len), then if it returns true require pow(g,lim,n)=1. If all pass returns internal truth true.

rows iterates every factor row of fs in written order. Each row must be exactly four fields [q,k,r,cq]. q,k,r natural; q>prev starting prev=1, q<n, 0<k≤lim, 0<r≤lim; q*r=lim. Recursively verify prime(q,cq). Require pow(g,r,n) !=1. Compute acc' = prod(lim,acc,q,k), a bounded repeated product: acc*q^k, returning0 if any multiplication exceeds lim; require acc'>0, then proceed with i+1, prev=q and acc'. After last row require acc=lim. Hence on successful typed evaluation rows give strictly increasing distinct prime factors q of n−1 with exponents k, full factorization product ∏q^k=n−1, and per-row supplied r=(n−1)/q checked exactly (not trusted). Empty fs cannot pass n>2 because acc starts1 and lim>1. Recursive n decreases because q<n.

pow delegates powbin(g,e,n,1), repeated modular multiplication via mmul(a,b,n)=get(divmod(a*b,n),1), i.e. remainder for n>0. For e=0 returns accumulator, e=1 returns acc*g mod n; for e>1 halves e by shr1, squares g, and if low bit and1 nonzero multiplies acc*g mod n. Duplicated less-than-one branch inside positive-exponent comparison is unreachable on naturals; not a separate semantic shortcut. All certificate calls n>2, accumulator1 valid mod n. The separately defined power_demo reads three tuple positions and calls pow, but entry is check; no independent admission/domain check at demo, no claim pow covers n0/1 or malformed values. The program uses arithmetic helpers and natural operations, not an external primality oracle.

## Conditional mathematical argument (not a checked proof)

This is a full-factorization Lucas-style certificate for primality. Induct on n, base n=2. For n>2 recursively accepted q<n are prime, checked multiplicities cover n−1, g^(n−1)≡1 mod n implies g is a unit; its multiplicative order m divides n−1. If m proper divisor, choose a prime q dividing (n−1)/m; then m divides (n−1)/q, so g^((n−1)/q)≡1 mod n, contradiction. Therefore order n−1. The units modulo n have at most n−1 classes and contain n−1 distinct powers, so every nonzero residue is a unit, which forces n prime. This relies on exact arithmetic/recursive checks and elementary group/order arguments, not evidence of kernel formalization or proof of source correspondence. Composite certificate direct a*b=n with nontrivial factors is sufficient. Unknown or failed certificate not evidence against claim.

Small paper controls: n=2 with pcert.0(empty) qualifies; n=3 with g2, row [2,1,1,pcert.0(empty)] gives 2^1 mod3=2≠1 and 2^2≡1. n=5 with g2, [2,2,2,base] has product4, 2^2 mod5=4≠1, 2^4=1. Corrupt r or exponent k must fail even if g powers alone pass. n=5 with g4 and [2,2,2,base] fails g^2≡1 though g^4≡1; shows per-factor check not redundant. n=9 with factors3,3 composite claim valid; n=9 witness could not certify prime by full order8 because units count6. No actual evaluator runs.

The entry checks not all values certify and not every failed condition maps to a named public refusal; lack of result due budget/transport is distinct. No completeness proof, performance/price claim or other program review.
