# Parity, a small program and exact quote recurrence
SOURCE: E3 branch analysis and self tail call are structural and priced as specified in EDITION.md 33, 47, 73, 77; compare and subtract have exact table prices.
Program on natural n:
    parity(n) = case compare(n,1) of order { 0 => 0; 1 => 1; else => parity(sub(n,2)) }
It uses one unary definition, two numbered branches, one tail-recursive else. Every recursion decreases n by exactly 2.
INFERENCE: value returned is the remainder n modulo 2. For n=0 or 1 the branch returns n.
For n≥2 the recursion goes to n−2, whose remainder equals n's. Induction on n gives the result.
Define b(x)=binary length, b(0)=1, p(a,b)=b(2(a+b+2)), m=max(a,b).
Qcmp(x,y)=(a+b+3+4p+1+[2m if a=b],2), where a=b(x), b=b(y).
Qsub(x,y)=(a+b+a+4p+2(m+1), b(max(x−y,0))).
These are pairs (work, logical construction), not CPU time or physical memory.
T(n)=(2,0)+Qcmp(n,1); two reads and compare.
R(n)=(2,0)+Qsub(n,2)+(1,0); two reads, subtraction, ordinary call.
Body P(0)=T(0)+(1,0); P(1)=T(1)+(1,0), one literal after selecting branch.
P(n+2)=T(n+2)+R(n+2)+P(n).
Full F(n)=(1,0)+P(n), paying entry exactly once.
For 0 and 1 the full pair is (28,2); for 2 it is (84,5).
When an exact reference run pays the quote sequence, its result and price follow by induction.
If one unit is removed from either positive component of F, a first unpaid event occurs and cuts.
This last argument assumes the E3 allowance and publication contract; it does not identify an exact physical stop record.
The formal Lean statements in STATEMENTS.md use the peer model Computes, Price and Runs and quantify over all natural inputs.
The correct theorem supplies a Price witness and a sufficient-grant implication; existence of each run relies on the peer run_exactly_one theorem, not on the implication alone.
One-short statements require both components positive, then show model End.isCut, not necessarily a particular axis.
What is checked: all 206 exact-grant native cases, 206 work-short and 206 construction-short cases matched the frozen paid-site/debit sequences and outcomes; three wrong programs exposed the expected errors.
NOT RUN: the full Lean theorem kernel check. The pinned Lean 4.34 startup failed thread creation under the 1GiB limit; 4.19 compiled only unchanged prerequisites through Run and then exhausted memory. No cap increase; no peer text change.
Even arithmetic-only fallback proof drafts failed kernel elaboration at the same cap; their statements are not proved by Lean in this packet.
The peer model is a draft (README.md): no full events/record correspondence, call-argument provenance, activation numbering, transport/storage faults or descriptor binding theorem.
The native evaluator has the older name convention; comparisons here use paid event sites/debits and public values, never names.
What must be believed for a universal semantic theorem: exact correspondence of program representation to the native edition, peer proof rules and price/allowance semantics, and a completed kernel check under the proper toolchain.
Do not infer compiled or installed acceptance from finite tests or a desk proof.
