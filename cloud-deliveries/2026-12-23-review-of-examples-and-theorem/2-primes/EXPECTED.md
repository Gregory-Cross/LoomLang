# EXPECTED, reader 2, result 0319

Written 2026-12-23T07:04:19Z. Read before this: REPORT.md, RUN.md, both PROGRAM files (through my own printer pp.py), the rules for the operations (PROGRAM-INPUT.md, WRONG-KIND-B8.md). REPORT.md contains result tables, so I knew the claimed prices of its frontier. Not opened: PROOF.md, FIRST-PRIME.md, checker.py, panel.py, replay.py, FREEZE.md, PREDICTIONS.json, logs, result files.
Seen early by accident of a listing: the first lines of CERTIFICATES-01.jsonl (input data).

## My statement and proof, from the program graphs

Kinds. A wrong operand kind gives `none` (option.0). An analysis of a value of another choice gives `none`. So a condition selects its branch 1 only if a real comparison or a real definition gave truth.1. `none` can pass no guard, and it is never the constant prime, composite, or unknown.

**S (sound).** If a run of `check` returns prime.0 on input (n, claim.0(c)), then n is a prime natural. If it returns composite.0, n is composite. No other statement about n follows from any other result.

Lemma M (arithmetic of E3). For 1 <= p <= y, mulstep(x,y,p) = (y mod p, floor(y/p)*x). Induction on y-p: if 2p > y the quotient is 1. Else the call at 2p gives r = y mod 2p and floor(y/2p)*2x; if r >= p subtract p and add x. So mul(a,b)=ab, with the cases 0 and 1 apart; the smaller factor is y >= 2 and p starts at 1. For 0 <= u,v < n, addmod(u,v,n) = (u+v) mod n, since u+v < 2n. So mmstep is the same lemma mod n if x < n, and for a,b < n, n >= 2, mmul(a,b,n) = ab mod n. Then powstep(g,e,p,n) = (e mod p, g^floor(e/p) mod n) for 1 <= p <= e, and pow(g,e,n) = g^e mod n for 0 <= g < n, n >= 2, all e >= 0 (e=0 gives 1). In E4 mul and the second field of divmod(.,n) with n >= 2 give this at once. p doubles, so each recursion ends.

Lemma P. prod(lim,acc,q,k) = acc*q^k if all partial products are <= lim, else 0 (for acc >= 1, q >= 1).

Proof of S. Structural induction on c. prime(n,c) true needs n natural, n >= 2. Leaf: n=2, prime. Node (g, fs): n > 2, 1 < g < n, fs a nonempty tuple. rows ends with true only at i = len(fs) with acc = n-1. Each step i has passed: q_i > q_(i-1) (start 1), q_i < n, e_i >= 1, q_i*t_i = n-1, prime(q_i, child_i) true, pow(g,t_i,n) != 1. acc = product of q_i^e_i. By induction each q_i is prime, so the q_i are ALL primes dividing n-1. g^(n-1) = 1 mod n, so g is a unit; its order divides n-1 and does not divide (n-1)/q for any prime q | n-1; so it is n-1. The unit group has at most n-1 elements, with equality only if every 1..n-1 is a unit, i.e. n prime. Composite: 1 < d,e < n and de = n.

**C (complete).** Every prime has an accepted certificate (cyclic unit group, induction on q | n-1, q < n). Every composite n has an accepted claim.1. "Every" means with enough grant; a cut run gives no result.

## Cases named in the task, expected
n=0,1: false (or none for kinds). n=2: only the leaf. Even n > 2, prime powers, Carmichael numbers, squares: never prime. Repeated factor: refused by strict order. Exponent 0: refused. Child for another number: refused, since child is checked for q itself. g = 0, 1, >= n: refused. g = n-1: accepted only for n = 3 (order 2).
A composite with the answer prime: expected NONE.

## Guards I expect to be needed, and redundant ones
Needed for soundness: child prime; t*q = n-1; complete product; power != 1; Fermat power; order of the constructors. Expected redundant for soundness (canonical form, or cost, or cleanness): q strictly rising; q < n; e >= 1; e <= lim; t >= 1; t <= lim; g > 1 (g=0,1 fail the powers); the cut in prod; row length 4; g < n is needed for my lemma in E3 (addmod subtracts n once only), so its removal may or may not give a hole.

## Risks
Prose that says "refused" for what is the value false or none; the word "checked" for the author's own model; claims about price; "each prime" without the grant; largest number reached.

## Checks and pass criteria
1. own interpreter of the graphs (interp.py), with 3 results: agrees with a direct mathematical definition of acceptance (spec.py) and with both real evaluators on a common sample. PASS: no difference.
2. Exhaustive search, bounds stated in the result file: all g, fs with rows from a box, children from a pool that has right and wrong certificates, for all small n; oracle = trial division. PASS: no composite gets prime; no prime gets composite; every prime has an accepted one.
3. Mutations of right certificates; author's 241 wrong ones judged by my own spec.
4. Guard removal, one by one, in a copy of each program. Report: composites accepted, or acceptance changed, or no change.
5. arithmetic helpers exhaustive for n <= about 60 against Python integers.
6. Real evaluators: build E3 reference, run author starts and compare answer, W, C, count of paid events, also the rows marked NOT RUN with more room.
7. PROOF.md step by step; FIRST-PRIME.md as a newcomer.
