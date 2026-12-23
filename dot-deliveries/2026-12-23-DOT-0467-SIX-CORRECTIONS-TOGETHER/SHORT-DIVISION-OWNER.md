1. Divide 5 by 9: canonical bits of 5 are 101 (a=3); 9 is 1001 (b=4); a<b proves dividend<divisor from headers alone.
2. Quotient is 0, remainder 5; a canonical quotient has one zero bit, remainder has 3 digits.
3. The actual mathematical shortRun in DivCounted.lean:280–282 calls load a x and adds literal 4; load_len proves exactly a counted copy visits.
4. Write/copy the three remainder digits in least-significant-first order 1,0,1: 3 actions.
5. Emit the one zero quotient digit: 1 action; one tuple header plus two outgoing slots: 3 actions, on the stated grouped allocation convention.
6. Total grouped construction visits 3+1+3=7=a+4, not 14. The individual +4 actions are an interpretation of the literal, not independently instrumented theorem steps.
7. The old quoted gamma is 2(a+4)=14; it safely covers these 7. A second whole sweep would cost another 7, but the widths are already known and the Lean shortRun has only one copy.
8. With p=bits(18)=5, alpha=7, R=7, T=40, the old proposed W=68 and C=7; reduced proposed W=61 and C=7. Alpha/T are transcribed, not proved actual reads/workspace.
9. SOURCE 0420 Prices.lean gives both rows; the review reports current evaluator uses old 14. That exact evaluator source and the full original normative price page are not independently bound here, so their literal implementation-step sequence is NOT RUN.
10. My lean is keep old quote as a safe allowance until owner chooses a revised row: it is right as an upper bound on this grouped route, not its exact modeled action count. Use reduced a+4 only after policy/refusal/receipt review; do not silently change evaluator or tariff.
