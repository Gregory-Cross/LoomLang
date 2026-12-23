# Predictions from SHEET.md alone
Clock: 2026-12-23T09:08:56Z. Frozen before EDITION.md, examples, evaluator documentation or any run.
programs.py at this moment: sha256 f118bb2abd25ab3a849c35b8f99970658f968df5ba88d2798d4b98e4c827660b
SHEET.md read: sha256 f8fb36077d2e5a0f0b5d2fe8b16de94b0982543a2cd154d28418d11c8841ea57

**P1** (a3a; let, call, add, sub), input 12: let x = 12+5 in g(x,12), g(a,b)=a-b. Result 5.
Entry 1/0; reads 12 and 5: 2/0; add(4 bits,3 bits; m=4,p=bits(18)=5) 4+3+5+20+10=42/5; two argument reads 2/0; call 1/0; two reads 2/0; sub(5,4; m=5,p=bits(22)=5) 5+4+5+20+12=46/3.
Total **96/8**. Selected g.s: debit 46/3, availability 0/0. W 95: work stop at g.s, deficit 1. C 7: construction stop at g.s, deficit 1.

**P2** (a3b; tuple, get, case, case_of, length), input 9: t=<9,3,9>; case_of option.1(t[1]) with branch y -> <length t, y>. Result <3,3>.
Entry 1/0; three reads 3/0; tuple (10+3+1)/4 = 14/4; reads 2/0; get 2+1 = 3/0; case (2+2)/2 = 4/2; read 1/0; length (1+2)/2 = 3/2; read 1/0; tuple (4+2+1)/3 = 7/3.
Total **39/11**. Selected d.r: debit 7/3, availability 0/0. W 38: work stop at d.r, deficit 1. C 10: construction stop at d.r, deficit 1.

**P3** (a3b; rules, tail recursion with accumulator), input option.1(option.1(option.0(<>))): f counts the option.1 layers. Result 2.
Entry 1/0; two reads 2/0; call 1/0; each round reads 3/0, add 24/(1 then 2) (m=1, p=bits(8)=4: 1+1+2+16+4), call 1/0; last read 1/0. Matching assumed free (the sheet does not say so outright).
Total 4+28+28+1 = **61/3**. Selected f.n0: debit 1/0, availability 0/0. W 60: work stop at f.n0, deficit 1. C 2: construction stop at the second add (f.n3 visit 2), deficit 1.

Guesses the sheet left me: "d.l" means definition name, dot, the let's own site name; "d.s.b0" the same for a case_of; a rule variable is written bare in the pattern; pool naturals of any size are JSON numbers; else may be a site for unlisted choices; what "declarations" does if unused (copied); how to run it and what is printed (the command comes from my assignment, not the sheet).
