# Candidate E4 checking programs — mathematical readable form
All tuples/rows have stated fixed natural member types (input admitted under this representation, not a general JSON admission proof). The checker returns natural 1 only when every listed condition is true; otherwise natural 0 (a wrong-kind structural none never accepts). "check" tests the exact user-bound statement, not a statement substituted by a prover. "and" in a condition means sequential conditional, stopping at first false. mul, divmod, and (arithmetic bitwise), shl, shr refer to E4 proposed rows. rem(x,n)=get(divmod(x,n),1).
 
Prime chain: rows (n,k,a) from smallest to largest, starting q=2.

    powmod(a,e,n):
      if e=0 return 1
      z=powmod(a,shr(e,1),n)
      z2=rem(mul(z,z),n)
      if and(e,1)=0 return z2 else return rem(mul(z2,a),n)
    gcd(x,y): if y=0 return x else return gcd(y,rem(x,y))
    prime_step(q,n,k,a):
      q>1 and n=1+mul(k,q) and k>0 and n<mul(q,q)
      and 1<a<n and powmod(a,n-1,n)=1
      and gcd(powmod(a,k,n)-1,n)=1
    check_prime(rows,target):
      begin q=2; each row must pass prime_step; q := n; finally q=target.

A negative natural subtraction is truncating; the Fermat equality ensures a unit modulo n, so the k-th powered residue can't be zero, and the gcd test is legitimate; even otherwise gcd(0,n)>1. Proof: for any prime divisor p|n, multiplicative order of a mod p divides n−1 but not k, hence q divides the order and p−1. Thus p≥q+1>sqrt(n); no proper prime divisor exists. Base 2 proved by no integer divisor between 1 and 2. Rejection does not prove composite.

Matrix product: n×n A,B,C; all A,B entries <256 and C entries <2^22. Packed rows Bp supplied but each must equal pack(B[k]). Base 2^22 is > n*255² (n≤32), so no carry.

    pack(row): fold row from last to first: z=0; z=shl(z,22)+row[i].
    for k: check length and bounds of row B[k]; check Bp[k]=pack(B[k]).
    for i: check length and bounds of A[i] and C[i].
           check pack(C[i]) = SUM_k mul(A[i,k], Bp[k])

All n coefficients of every row thereby equal exact AB. No probability, no unchecked certificate hint. A wrong certificate says nothing about other matrices.

Polynomial: supplied coefficient vectors U,V of length32 each under256; W of length63 under2^22. 

    check pack(W)=mul(pack(U),pack(V)).

Same no-carry proof, as convolution contains ≤32 products. General signed polynomials not covered. 
Factorization: verify exact product and both prime certificates; no claim to have factored arbitrary input. 
Graph coloring: graph supplied as n adjacency natural masks and k=3 masks for colors. Check each mask < 2^n, pairwise intersection zero, disjoint union exactly 2^n−1 (using OR). For v=0..n−1, identify exactly one color by bit test; check and(adj[v], color)=0. Bound adjacency masks; graph assumed undirected simple and given by trusted input, but the edge proof works even directed. Acceptance certifies a proper 3-coloring, not chromatic number 3 or optimum. No probabilistic result.
