# Three separating programs (frozen before execution)
* wrongbase: replace branch oneBase literal 1 with literal 0; n=1, proof's base obligation says 1%2=1 but program returns 0. Price at that branch stays 1/0, so pricing alone cannot catch this.
* wrongstep: change subtraction's constant from 2 to 1; n=2, proof's preservation step needs (n−2)%2=n%2, but (2−1)%2≠2%2. It also breaks recurrence price/visit count by taking a different recursion path.
* wrongreturn: replace recursive else with local n (remove unreachable written sub/n2/two sites to preserve tree admission); n=2, answer is 2 rather than 0, branch no longer has a recursive consumption of R/P. The induction hypothesis is not applied; its semantic and price step fails.
The exact native witness runs use ample grant (10000,1000) to isolate the wrong program's result rather than a short grant.
