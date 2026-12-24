# Independent hand reader · 0650 shortest walk

Read only the frozen formula and reader page, not source, author proofs, author new measurements or results. No program executed. Checked both page SHA-256:
- FORMULA09-FREEZE.md a6f33d46d2172c0f10becbb68b4cddd1e1dc8e225a3ede3aeac1282f302e0e85
- READER-PAGE09.md c8748508f4e87df7b34a7274fb33118e8b2f258e69bd51db52e57afba5253469

## Hand calculation

For the supplied finite claim n=2, m=1, p=1, M=2. Max(6,2,1,1,2,6,4)=6, whose binary width D=3. bits(4D+4)=bits(16)=5.

All pairs ordered (work, construction). Substitution:

| Tariff | Pair |
|---|---:|
| U | (1,0) |
| Q | (36,2) |
| A | (38,3) |
| S | (37,3) |
| J | (8,0) |
| L | (4,3) |
| T | (13,4) |
| F | (5,2) |

Derive the basic charges:
- scalar = 5U+Q = (41,2).
- vertex = 9U+2scalar = (91,4).
- natok = 3U+scalar = (44,2).
- signed = (21+16+4,3)+3(41,2)+2(44,2) = (252,13).
- arrEnd = 3U+Q = (39,2).

Arrays:
- mask step = (14+36+38+8,5)+scalar = (137,7).
- maskScan(2) = 2(137,7)+(39,2) = (313,16).
- mask(2) = (8,0)+(4,3)+(41,2)+(313,16) = (366,21). Two arrays: (732,42).
- pot step = (13+36+38+8,5)+signed = (347,18).
- potScan(2) = 2(347,18)+(39,2) = (733,38).
- pot(2) = (8,0)+(4,3)+(41,2)+(733,38) = (786,43).

Edge validity and finite scan:
- edgeValid = (19+24+4,3)+(41,2)+2(91,4)+(252,13) = (522,26).
- edgesValid(1) = (15+36+38+8,5)+(522,26)+(39,2) = (658,33).
- forward = backward = (11+2*37+2*8,6)+2(41,2) = (183,10).
- ineq = (13+4*38+6*8,12)+(41,2) = (254,14).
- finiteEdge = (42+6*37+9*8,18)+2(183,10)+4(41,2)+(254,14) = (1120,60).
- edgesFinite(1) = (16+36+38+8,5)+(1120,60)+(39,2) = (1257,67).

Bounded path:
- walk step = (37+36+3*38+37+7*8,2+3*3+3)+(91,4)+(41,2) = (412,20).
- walk end = (5+36+13,2+4) = (54,6).
- walk(1) = (466,26).
- bounded(1) = (14,0)+(4,3)+(41,2)+(466,26) = (525,31).

Finite claim:
- finite overhead bill = (101+2*38+8*37+18*8+2*4+5,2*3+8*3+2*3+2) = (630,38).
- finite = (630,38)+10(41,2)+(732,42)+(786,43)+(1257,67)+(525,31) = (4340,241).
- dispatch = (33,0)+(8,0)+3(41,2)+(4340,241) = (4504,247).
- check overhead bill = (43+5*8+2*4,2*3) = (91,6).
- check = (91,6)+2(41,2)+2(91,4)+(44,2)+(658,33)+(4504,247) = (5561,300).
- entry grant = (1,0)+(5561,300) = **(5562,300)**.

Historical exact paid pair given on reader page: (3678,222). Therefore the candidate has work ratio 5562/3678 = 927/613 ≈ 1.512235, and construction ratio 300/222 = 50/37 ≈ 1.351351, with slack W=1884, C=78 on this particular stated historical case. Correct result as specified: shortest.0((2,0)); no new execution or independently verified spend is claimed.

## Scope and guards

The finite-mode formula counts question/shape scalar, vertex and natural guards, all edge validity checks (including endpoints, signed components), both masks and potential arrays and their scan ends, forward and backward reachability and inequality charges for each finite edge, one bounded path and its final tuple, dispatch, and entry. It does not add noPath or negative branch subformulas: this is the finite branch alone. The formulas deliberately combine upper counts for mutually exclusive local guards/routes rather than selecting measured path-specific invoices. For instance the finite edge bill reserves both direction checks, inequality and full overhead, and signed validation reserves all comparisons/checks; the global width D conservatively charges simple/small operands at the enclosing width. The reader page gives no source control trace, so I cannot establish which individual branch in a particular execution did not run or what each exact overcount contributed. The arithmetic does not prove the branch bound on all legitimate starts or arbitrary malformed data. It is a logical work/construction pair, not a host-time, memory or physical storage bound. The tentative negative formula is explicitly not a promise.

**PASS for the paper arithmetic and comprehensibility of the grant candidate, conditional on source proof.** Exact source/graph theorem, full domain bounds and new evaluation not read or run; no adoption or proof closure inferred.
