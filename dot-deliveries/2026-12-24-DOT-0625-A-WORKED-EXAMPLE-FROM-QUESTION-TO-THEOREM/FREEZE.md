# Frozen expected statement
For every Value x, every actual E4 Runs of the generated unary graph, and any schedule/grant, if it returns v then:
- x exactly tuple [nat n,nat a,nat b]: v=orderOf (a*a) (n+b*b).
- Otherwise v=none.
Every ordinary unmarked run with a covering grant returns the specified answer and pays the exact compositional price formula (entry, length and comparison; malformed extra/short tuple pays the else read, absent/non-tuple stops structurally at none; length 3 evaluates five gets, two muls, one add and compare in specified order). Insufficient grant is not a no. The mathematical tag .1 iff witness equation holds, .0/.2 iff inequality. Additional pure arithmetic consequence: any such witness prohibits n≡2 mod4; known elementary mathematics, not new math.

Cases to try: [45,7,2] yes; [45,6,2] less/no; [45,8,2] greater/no; [0,0,0] yes; [45,7] malformed; [45,7,2,0] malformed; [45,[],2] malformed; natural x wrong shape. A small grant cut at 0 is a separate nonanswer. All test data generated from examples, no general search.
