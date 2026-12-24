# 0548 independent hand reader (pre-search)

Read the new card and its price definition only: start {0,1}; each fresh nonnegative sum/truncated subtraction costs its binary width, zero width1; retain and reuse earlier values, C minimum. No 0539 author outputs/results/other prior table inspected. Card reports earlier E≤10 theorem and addition-only failure at 191; the following is my own paper attempt, not independent confirmation of those previous numeric claims.

Let F(L)=2+...+L=L(L+1)/2−1. By width growth at most one per new maximum, C(n)≥F(bits n). A chain cost F(L)+e is only an upper bound on C(n), not its exact excess unless separately proved minimal.

## Ten- to fourteen-digit hand cases

First try the 191 detour scaled up: 1→2→3→6→12→24→48→96→192→191 (last 192−1). Cost 2+2+3+4+5+6+7+8+8=45=F(8)+10. Doubling j times gives n=191·2^j at width L=8+j, cost F(L)+10; another double gives 2n at F(L+1)+10. The binary chain of 192 uses extra 3 (width2), and a one-unit subtraction at width8 repairs 191 instead of accumulating its run of ones. Without subtraction this chain cannot be used; it illustrates why reporting only an addition-only detour cannot settle the actual law. No hand lower bound proving cost45 minimal for 191 is supplied here.

| L | n | 2n | constructed cost n | constructed cost 2n |
|---:|---:|---:|---:|---:|
|10|764|1528|64|75|
|11|1528|3056|75|87|
|12|3056|6112|87|100|
|13|6112|12224|100|114|
|14|12224|24448|114|129|

These are genuine straight-chain witnesses, not optimal values by hand. The card's previously reported E≤10 result would preclude a failure throughout this particular scaled family; the witnesses alone only give upper bounds.

Next aim outside that cap with n=2^(L−1)+1, L=10..14 (n=513,1025,2049,4097,8193). Doubling successively to M=2^(L−1) and adding 1 yields n at F(L)+L; ordinary doubling produces 2n at F(L+1)+L. A different even-target chain omits n: after powers up to M, form M+2 using existing 2, then add M+(M+2)=2n. Same construction F(L+1)+L, so no strict advantage over the exhibited witness for n. The odd-odd detour 2n=(M+3)+(M−1) uses extra 3 cost2, M+3 width L and M−1 width L−1, target width L+1; cost F(L+1)+2L+1, worse. This is a real attempt to exploit even versus odd last operands, not a demonstration of optimality.

|L|n|candidate C(n) upper|2n|candidate C(2n) upper (both same-cost methods)|
|---:|---:|---:|---:|---:|
|10|513|64|1026|75|
|11|1025|76|2050|88|
|12|2049|89|4098|102|
|13|4097|103|8194|117|
|14|8193|118|16386|133|

Another high-ones control n=1023 (L10): powers to 1024 then −1 costs F(11)+10=75, hence even target2046 costs ≤86 by doubling. Alternative factorization n=31·33: powers to32 then −1=31 costs25, then 62,124,248,496,992,1023 from 992+31 costs 6+7+8+9+10+10=50 more, same75. A target witness beating 86 would not prove failure without rigorous lower bound for C(1023); thus neither is a counterexample. No hand attempt here delivers a strict separating lower and upper bound.

## A sufficient halving lemma and why it runs out

Map every natural to h(z)=floor(z/2). For each chain step z≥2, if transformed operands yield h(z) by one admitted operation, append it unless already held; if h(z) already held, skip regardless of operation. If this works for all steps (or an alternate single admitted operation on available transformed values yields h(z)), the resulting chain reaches n from any chain reaching 2n. A formed z≥2 has b(h(z))=b(z)−1. Every actual formation saves at least one unit under halving; the first fresh integer must be 2, its halved value1 is initial, so saves two instead of one. A chain reaching width W must have at least W−1 formations. Savings ≥(W−1)+1=W, exactly the reverse law. This is a valid sufficient lemma, not a general rounding existence proof.

Failure cases of naive operand-by-operand halving:
- sum with both odd: h(x+y)=h(x)+h(y)+1. First 1+1=2 harmless because mapped result1 already held. Smallest distinct problematic unheld case 1,2,3,4 with 4=3+1, mapped operands1+0 produce1 although desired2 not held. Can locally replace by 1+1; general odd pair needs a neighboring value already available or a different operation.
- nontruncated even−odd: h(x−y)=h(x)−h(y)−1 for x even,y odd and x≥y. Example 6−1=5 after 1,2,3,6, mapped operands3−0=3 not desired2 (unheld); use existing 1: 3−1=2. For larger y the neighboring rounded operand may not exist. If mathematical difference negative, truncation gives zero and transformed truncation also zero; no new result.
- mixed parity sums and all other positive subtraction parity patterns preserve floor expression. Zero/duplicates can be skipped.
- Ceiling/signed rounding alternative: assign each odd value independently floor or ceil. A sum of two odd values demands opposite rounding signs for even output; subtraction of two odd values demands same signs. A doubled odd x+x would demand opposite signs for same node, impossible without splitting or alternate expression. Even±odd imposes equality/negation constraints along odd edges. In addition ceil of maximal odd 2^k−1 has width k, so even a consistent assignment may fail to save the required one bit/formation. Consequently a mere parity graph coloring does not prove the law, and absence of such a coloring is not a counterexample because entirely different half chain may exist.

Verdict: no hand counterexample and no general proof. Exact cost witnesses and sufficient criterion identify why a detour may *look* cheaper without establishing a strict half lower bound. Independent bounded computational test to follow under recorded cap; not yet run.
