# 13, plain binary code certificate only

PROPOSED: let (n) be the number of columns, (m) the number of supplied rows, (d) the claimed distance. Shape assumptions: the matrix is m by n binary, the submitted witness contains m binary selection bits and an n-bit word, the complete lower list has 2^m words of n bits. Claim mode is plain. No mathematical correctness of the alleged distance is assumed. All indexing is then within those lists along the ordinary plain path; the program may return no. Do not use this for another certificate mode or arbitrary values.

B=max(3,bits(n),bits(d),m+1), p=bits(4B+4), F=(m+1)(n+1)(2^m+1), K=1000F.
Candidate (W,C) = (K(5B+4p+3),K(B+1)).

SOURCE: e4/03-program-13.patch has the actual E4 Code.Program definitions, Code.Prices.newXorBits_compute, Code.Proved.sample_yes and sample_no, Code.Same.same_yes. The one changed definition is xor; the old equality helper costs 31/2 in its old xor wrapper, the new xor costs 23/1, excluding the caller. The source specifications prove answers, not the whole-program allowance formula.

INFERENCE / paper derivation only: the plain path uses ordinary natural comparisons, add, bit xor, inside get, length, reads/calls and fixed small case formation. Every index, counter, weight and doubling value has at most B bits (plain blocks doubles its stride from 1 to 2^m, so the final value needs m+1). With these width and inside-access premises every reached quote is bounded by (5B+4p+3,B+1) from the E4 table. This is a broad uniform envelope.

The following activation accounting uses all written sites as a conservative upper count (including structural sites that are actually free). Inline nonrecursive eq/le/lt at most seven sites, xor three. Matrix checks at most m rows and each row's vecScan at most n+1; zeroRows checks at most m rows with a weight at most n+1; wordProof checks two vectors plus a wordScan of n+1, each column parity at most m+1. Plain lower scans m doubling blocks, each pairLoop scans 1,2,...,2^(m-1) pairs, with one final guard per block, at most 2^m-1+m iterations. Each pair has a plainWord of at most n+1 positions. Therefore a count envelope is the sum below.

| group | upper direct/inline site accounting |
|---|---|
| entry/check incl fixed scalar calls | 1+290 |
| matrix | 18+20(m+1)+17m+26m(n+1) |
| zeroRows | 31(m+1)+17m(n+1) |
| witness | 39+34+26(m+n+2)+40(n+1)+38n(m+1) |
| final plain body and initial checks | 69+14(m+1)+26(n+1)+17(n+1) |
| lower pairing | 40(m+1)+30(2^m−1+m)+58(2^m−1)+42(2^m−1)(n+1) |

The arithmetic sum in the table is now kernel-proved ≤1000F by CodeCount691.envelope_le (even for an arbitrary natural q in place of 2^m); the first attempt failed on an arithmetic tactic treating a power opaquely, and the revised proof abstracts q. This is a deliberately generous proposal pending source-specific induction and activation accounting, not a kernel theorem of the graph; no verified guarantee is claimed. In particular the recursion guards, width and valid-access invariants need a checked join on actual evaluation. A graph-specific proof may exploit tighter branch bills. Source code was not changed. No new reference execution was needed. The two exact source sample Returns theorems are already present in the named patch.

For shelf inputs n=3,m=1,d=3 or 4: B=3,p=5,F=24,K=24000; candidate 912000/96000. Exact prior E4 paid 4067/250 and 2269/140, respectively, from the patch (not E3's 4115/256 and 2293/143). Candidate/paid ≈224.244/384 and 401.939/685.714. This is not a recommended efficient allowance; exact sample prices already suffice on those exact mathematical sample inputs. The reader independently reproduced candidate arithmetic p=5 and corrected the author's initial p=4 arithmetic slip before any run. Neither used a fresh evaluator run.
