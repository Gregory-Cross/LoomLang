# Control supplement (frozen before first panel run)
The unconditional frozen theorem is tested by negative submitted-input controls and actual AST mutations of the exact generated program. These are not evaluator or native C mutants.

Healthy expectations: answer.1 for [2,0,1] p2 s0; [3,2,1] p2 s1; [2,1] p2 s0. Refusal/non-yes for p4, s2, p² divides constant, nondivisible middle coefficient, malformed empty claim payload, trailing zero, nonmonic, and constant.

Eight distinct actual program mutations, each paired with the unchanged baseline on that input. Forecast: first seven mutants answer.1, eighth loses a genuine yes. Site replacement counts are asserted before the evaluator panel:
1. f_prime.s6 2→4, input [4,0,1] p4 s0.
2. f_eisen.s29 and s48 0→1 (two copies of the positive-shift comparison), input [2,0,1] p2 s2. It still shifts by exactly 1 for nonzero shift; this polynomial with s1 actually fails, so use [3,2,1] p2 s2 whose actual X+1 shift passes.
3. f_eisen.s89 0→1 (p² divisible constant branch), input [4,4,1] p2 s0; true reducible polynomial (X+2)^2.
4. f_eisenlower.s22 and s45 0→1 (nonzero remainder leaves), input [2,3,1] p2 s0; true reducible (X+1)(X+2).
5. f_claim.s59 natural0→literal answer.1 (short payload guard), input [2,0,1] with empty tag1 payload.
6. f_monic.s5 0→1 (invalid polynomial shape can pass), input [2,0,2,0] p2 s0.
7. f_monic.s43 1→2 (wrong leading coefficient test), input [2,4,2] p2 s0; true nonmonic rational reducible 2(X+1)^2.
8. f_eisenlower.s31 1→0 (wrong base acceptance), input [2,0,1] p2 s0. Predicted false rejection.

Two paper countercontrols of weakened accept definitions: removing p² condition permits (X+2)^2 with p2; removing monicity from the *accepted domain* permits 2(X+1)^2 (not merely deleting monicity from the theorem conclusion, which would weaken a true result). Also degree convention rejects trailing zero padding as a canonical representation, while actual rational-factor witnesses may use it. A direct f_eisenlower call with malformed head and empty tail can return1, which is not an ordinary program yes.
