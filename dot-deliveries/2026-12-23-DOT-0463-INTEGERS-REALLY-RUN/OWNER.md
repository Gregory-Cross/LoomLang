1. SOURCE: the owner decided `divmod(n,0)=(0,n)` for naturals; signed division-by-zero remains undecided (card 0463 and peer page).
2. PROPOSED A: total signed divmod returns (P(0),n); signed remainder nonnegative applies only for d≠0.
3. Smallest negative separator: n=N(0)=-1, d=P(0)=0; A yields (0,-1), preserving n=q·d+r.
4. A program checking every returned remainder for nonnegativity fails on that start unless it first checks d≠0.
5. PROPOSED B: return a choice `Undefined(empty)` on zero divisor and `Defined((q,r))` otherwise.
6. At n=0,d=0 even `get(qr(n,d),0)` cannot extract a quotient without case analysis; B changes every call-site contract.
7. PROPOSED C: return (0,|n|) on zero divisor (the convenience of nonnegative remainder everywhere).
8. For n=-1,d=0, a reconstruction checker fails: 0·0+1=1≠-1; C sacrifices Euclidean reconstruction.
9. INFERENCE: no pair of integer q and nonnegative r can reconstruct negative n when d=0.
10. My lean: B for the mathematical library (explicit zero-domain branch), A only if the owner explicitly wants total reconstruction and conditional remainder positivity. C should be rejected; the executed experimental code uses A, not an adopted rule.
