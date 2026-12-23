# Separate reader342 hand check (author-side independent desk evidence)
SOURCE: reader342 had no part in checker/model writing. Reader independently counts roots by algebra, then compares DATA and proof. Returned three exact counts and one wrong-count attempt:
- Repeated root (x−1)^2 on (0,1]: only 1, included at right endpoint, distinct count 1.
- Negative leading coefficient 1−x² on the whole line: roots ±1, count 2.
- Cubic x³−x=x(x−1)(x+1) on (−1,1]: roots 0,1 included, −1 excluded, count 2.
- Incorrect claim of two roots for (x−1)^2 on (0,1]: unchanged valid polynomial identities, but incorrect final equality, therefore refuses. 
All four predictions match bound DATA labels. Reader confirms proof's right-limit convention. No evaluator execution or source mutation by reader. Worker actual repeat-count1 does show the corresponding refusal separately; cubic actual NOT RUN. This is not an external accepted review.

Reader's exact chain check: repeat-primitive V(0+)=1→V(1+)=0. Wrong repeat-count1 claims 2 and fails only final equality. Negative-primitive chain (1−x²,−2x,−1), identities valid, signs −+− at −∞ and −−− at +∞, V2→0. Cubic-primitive chain (x³−x,3x²−1,x,1), right limits at −1 and 1 yield ++−+ to ++++, V2→0. Exact DATA expectations 1,2,2,null respectively.
