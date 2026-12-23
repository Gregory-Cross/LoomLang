# Signed integers, draft E4 shelf (PROPOSED)
1. Integer is the two-case declared choice `"Integer":2`, with natural payload.
2. P(a) denotes a; N(a) denotes -a-1; tags 0 and 1 respectively.
3. Construct P and N by nodes ["case","Integer",0,argsite] and ["case","Integer",1,argsite].
4. Catalogue examples: {"z":0,"one":1,"zero":["case","Integer",2,0,"z"],"minus2":["case","Integer",2,1,"one"]}.
5. Distinct catalogue labels must denote distinct values; reuse labels for equal payloads.
6. A definition d parameter x has local node ["local","d.x"].
7. Analyse a signed value with ["case_of",subject,"Integer",[[0,bodyP],[1,bodyN]],null].
8. If analysis site is s, bodies access payloads by ["local","d.s.b0"] or ["local","d.s.b1"].
9. Natural ops ["prim",op,[left,right]], e.g. add, sub (truncated), compare, mul, divmod.
10. compare produces order case tags 0 less, 1 equal, 2 greater; analyse it as above.
11. Calls ["call",definition,[argument sites]]; each definition uses distinct site names.
12. A structural let ["let",initializer,body] binds a local named d.<letsite> in body.
13. Tuple ["tuple",[field sites]]; get ["get",tuple site,index site].
14. abs(P(a))=a; abs(N(a))=a+1.
15. K(0)=P(0); K(m>0)=N(m-1), guarding the zero case.
16. neg(P(a))=K(a); neg(N(a))=P(a+1).
17. frompair(a,b)=P(a-b) if a>=b, otherwise N(b-a-1).
18. add(P(a),P(b))=P(a+b); add(P(a),N(b))=frompair(a,b+1).
19. add(N(a),P(b))=frompair(b,a+1); add(N(a),N(b))=N(a+b+1).
20. sub(x,y)=add(x,neg(y)); abs(sub(x,y)) is absolute difference.
21. Nonzero division uses natural divmod on magnitudes, correct negative numerator remainder into [0,|d|).
22. Signed zero-division policy is UNDECIDED; experimental qr returns (P(0),n) only as proposal.
23. Start uses profile a4-pair, context descriptor K0/H0, builtin_pool [], offered one unary entry; use ample W/C.
24. Run the staged patched evaluator with <batch>/<start> ordinary program-stdin <byte count> and exact compact JSON bytes on stdin.
25. Inspect final public-projection for result, not stdout exit code alone; build/run by Dot on Linux is not installed or accepted evidence.
