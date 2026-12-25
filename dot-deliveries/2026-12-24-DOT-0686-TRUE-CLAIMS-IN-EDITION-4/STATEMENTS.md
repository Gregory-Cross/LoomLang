# Eight statements, E4 logical programs

The exact Lean statements are exposed together by Eight686.lean. Names are in namespace TrueClaims686. These descriptions give their specific mathematical quantifiers and do not extend them.

| Program | Yes is right | Every true claim has evidence |
|---|---|---|
| 08 prime | prime_sound_e4: every E4 returned yes under any genuine logical Runs gives an input question n c and PrimeNat n. | prime_true_e4: for every prime natural n, there are c and p with the E4 Good predicate and E4 Returns of yes at p. |
| 09 shortest walk (finite case) | walk_sound_e4: for a typed input q, a genuine E4 return of the lifted signed finite result a,b implies q.path is a walk from q.s to q.t of cost a−b and no walk between those endpoints costs less. | walk_true_e4: for a valid 1-based finite graph and valid endpoints, if some walk attains a global minimum integer cost d, there exists typed q with that graph and endpoints, S/T/P lengths n, certificate path length ≤n−1, and an E4 covering pair yielding the canonical signed finite result. |
| 10 Pell | pell_sound_e4: every E4 returned yes establishes the exact input shape, floor bound, checked rows, positive solution x,y and minimality in both coordinates among positive-y solutions. | pell_true_e4: every nonsquare natural d admits a floor bound, checked rows of length below 2d, proper solution x,y, and E4 Returns plus an actual Runs proof for the accepted witness. |
| 13 code distance | code_sound_e4: every E4 returned yes identifies the exact input n,G,d,w,l with rectangular binary G and Least n G d. | code_true_e4: for every rectangular binary generator G and a true Least n G d, there are binary coefficient and word rows c,w and pair p; the canonical lower674 table in first-row-fastest order with that witness gives E4 Returns of yes. |

The mathematical PrimeNat, Binary, Least, and walk/Pell predicates live in the shared E3 mathematics namespace but these statements' evaluation relation is the actual E4 one. Returns supplies answers at its exact covering allowance (and larger componentwise grants under its specified logical semantics), not a claim about every grant or every interrupted run.
