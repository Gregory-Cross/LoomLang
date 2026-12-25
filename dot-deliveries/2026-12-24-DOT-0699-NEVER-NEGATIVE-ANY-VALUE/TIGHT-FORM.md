# Smaller allowance from actual exponent indices and phase widths

Use the 0695 mathematical definitions of m,V,k,N,A,G_i,w_i,S,K,
h,t,sigma (m counts P and all square polynomial terms; V counts
all exponent-list positions). Replace I=t^N−1 by

    J = max(0, max over all offered terms e of Σ_i e_i*t^i);
    E1 = sigma*J;
    L = bits(max(4,2h,sigma,J,E1,m,k,N,V,K));
    M = L+E1; X = L+2E1.

The place source visits are linear in exponent-list lengths, and
all intermediate Horner-place values (including its multiplication
before the addition) are at most J. All ordinary P and Q
polynomial evaluations start with zero signed accumulators;
their width bound is M, while the enclosing sums after squaring
need X. All counters, length fields, weights, coefficient mass,
shift indices, and main's own operands have widths at most L.

Use the original 0695 functions F0(B), F1(B,b0,E), F2(B), F3(B)
and their paired construction components, with new phase parameters:

    Wtight = (V+m)*F0(L)
           + (m+k+1)*F1(M,L,E1)
           + (k+1)*F2(X)
           + F3(L)
    Ctight = (V+m)*(3L+4)
           + (m+k+1)*(10M+8)
           + (k+1)*(16X+6) + 5L+4

This is the base tightening. It does not rely on a correct claimed
identity or nonnegative weights. A negative weight's early answer
and a zero weight's evaluated temporaries are covered. Original
formula is recovered as a (generally loose) upper bound because
J≤t^N−1, E1≤E, L≤b0, M≤B and X≤B, and all old tariff
expressions are monotone in their arguments. This is a theorem
of ordinary E4 logical charges, not physical price or arbitrary
raw-value processing. The exact current proof standing and any
optional finer square bound are in REPORT.md.
