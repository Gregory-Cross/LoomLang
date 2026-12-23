# Frozen source expectations, before Lean candidate read

The a4-pair family is 0435 checker.py Program.primes/prime/factor, as selected by 0458 generate.py:23–28. Read 0435 checker.py lines 8–23,25–37,50–55,76–80 and 135–163. Scope: natural tuples with row triples (n,k,a), exact sufficient-funded return value, not a claim about malformed tuple handling or execution accounts.

- powmod(a,0,n)=1 (not 1 mod n); when e>0, z=powmod(a,e>>1,n), r=(z*z) mod n; return r for even e, (r*a) mod n otherwise. Source a4 divmod when n=0 gives (0,x), so source rem(x,0)=x, a real difference from Lean Nat.mod_zero if that also returns x (verify candidate). 
- gcd(x,0)=x; otherwise gcd(y,x mod y).
- prime_step(q,n,k,a) returns 1 iff q>1, k>0, n=k*q+1, n<q*q (strict), 1<a<n, powmod(a,n-1,n)=1, gcd(max(powmod(a,k,n)-1,0),n)=1. Nat subtraction truncates. Guards in order and short-circuited, but pure guarded value can use conjunction.
- prime_loop(rows,i,q,target) at end accepts iff q=target. Otherwise step-check the current row against prior q, advance i and set q to n only on acceptance. Source entry always starts at i=0,q=2, so no rows accepts exactly target 2.
- factor entry [N,p,q,rowsP,rowsQ] requires p*q=N and both prime loops (seed 2, target p and q); no distinctness or ordering constraint, no explicitly separate primality check. In particular (N,p,q)=(4,2,2), both rows empty, is accepted; target 1 with empty rows rejected.
- One valid row from 2: (3,1,2), target3. Invalid: (3,1,1) a too small; (5,2,2) n<q² fails; empty rows target3 fails; valid row target2 fails.
- Shape restrictions or price/refusal rules are separate from this natural complete-return denotation. Extra tuple fields may be ignored by selectors in source, whereas typed triples intentionally constrain malformed/extra shape. 
