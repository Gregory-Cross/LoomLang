Page/algorithm statement frozen before kernel runs: PrimeNat is the exact
same predicate as three-proofs-read clean/04-prime.patch (prime means at
least 2, every natural divisor is 1 or itself).  For p>=2, Alive N p k
iff 2<=k<N and no proper divisor d in [2,p) divides k.  Initial low N
ones minus positions 0,1 gives Alive N 2.  A strike sets to zero exactly
multiples of p strictly above p, so advances the invariant.  At p^2>=N,
every nonprime k<N with k>=2 has a proper divisor d>=2 with d^2<=k and
therefore d<p.  Hence count of surviving bits equals prime count below N.
Use the exact bitwise AND/XOR form (finite complement against low N ones).
First theorem explicitly assumes the mask representation correctness on
k<N; optionally discharge it for the actual frozen mask formula.  Count
by summing bit indicators; SWAR equivalence a separate premise until
proved.  No Loom execution theorem, no source-to-value theorem is implied.
Lean core only.  One bounded kernel invocation per shared lock.
