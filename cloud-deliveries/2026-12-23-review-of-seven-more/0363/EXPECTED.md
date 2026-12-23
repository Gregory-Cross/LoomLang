# 0363 · Expected answers, written before opening checker, proofs or check scripts
Time: 2026-12-23T10:44:25Z. Read so far: BRIEF, EDITION.md, PAGE.md, REPORT.md. (REPORT.md was read whole, not only its headline: its own summary of the proofs is therefore known.) Not opened: checker.py, PROOFS.md, EXTENSION-PROOF.md, PRICE-PROOF.md, fixtures, model, JSON programs.

## What must be true
For C = span of the m generator rows in F2^n, d(C) = least weight of a nonzero word (undefined for C={0}).
- code.0 (plain) and code.2 (strong): d(C)=d exactly, 1<=d<=n. code.1: C has a nonzero word of weight <d, so d(C)<d; it says nothing on d(C) itself. code.3: C={0}. code.4: d(C)=d after parity extension.
- No tag asserts the dimension k. "[n,k,d]" may be claimed only from code.* plus an outside rank.
- Plain needs: table = all 2^m combinations (not a subset), every nonzero entry weight >=d, witness in C, nonzero, weight =d.
- Strong needs: every generator row in ker H (else H speaks of another code), ALL subsets of size <=t with pairwise distinct syndromes, so every nonzero word has weight >=2t+1; divisibility by q of all words (q=2: all rows even; q=4: rows weight 0 mod 4 AND pairwise even overlap). Then d >= least multiple of q that is >=2t+1. "2t+q" is that number only when q | 2t: q=1 any t; q=2 any t; q=4 only EVEN t. For t odd, q=4: 2t+4 = 2 mod 4, the right bound is 2t+2. An unguarded odd t with q=4 is my first attack (extended Hamming8 as t=1,q=4 claiming 6; t=1 gives >=3, then 4; claim 6 false).
- Extension: rows g_i|parity(g_i); d(ext)=d_e even gives d(C)>=d_e-1. If d_e were odd-allowed the statement would be about another code. A witness of weight d_e-1 or d_e in C makes it exact; for an even C, d=d_e. The program must bind extended rows to the original rows one by one, incl. count.

## Cases I expect to be missed
k=0/m=0, n=0, all rows zero (must not get code.0 with d=0), d=0, d>n, t larger than n (subsets enumerated up to t>n: vacuous?), t=0 (bound 1), zero columns, repeated columns (H columns), repeated rows, k=n, r=0 rows in H, zero word as witness, entries 2 / tuples / cases for bits, natural in place of tuple (length gives none; compare on none gives none: is none read as true anywhere?), H row lengths differing from n, extra trailing fields, d non-natural, q other than 1/2/4, order list with a repeated or missing subset, sorted permutation with repeated index.

## Price
Plain about 2^m*(n+m) times a constant; strong about S*(r+t) + m*r*n. The E3 price of get grows with bits(i), so a log factor. Bound must be explicit, not only O(.). Hamming7 plain 35044/2163 to be reproduced exactly.

## RETURN if
a false code.0/.1/.2/.3/.4 is found; or an unreachable honest class is claimed as complete; or a printed price/bound is wrong on a run. NITS: gaps in tests only, overstated wording, stop instead of refusal on wrong kinds.
