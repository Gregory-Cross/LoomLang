# 0576 independently frozen Pell statement and hand controls

SOURCE card + bound E3 program.json SHA9b9779c56f89f0f79fdb631a16e7d11fcf33f7a5feeee366b2b06c36399cd963, E3 shelf READMEmd SHAac2a09de3d1bcc3eabe79a1ac73c523616b9896419c9cef2b0f4f07e191d3580, staged E4 shelf programs/10.json SHA da406d607507a13d4b9e64f1aa8c6893639bc994e7dbc2513553a175229b6565. E3 Pell.lean SHA6d36f074a3961969eacfff2b596baa07b0a42bb20dd912de6c338ca0606e6713 read State/floorBound/hit definitions and theorem headers (loopInvariant, solutionIndex, firstHit_minimal, hitOfSolution); command to delimit headers incidentally printed beginning of proof line, not used; no author new proof or output read, no kernel/evaluator run. Independently pretty-printed actual E4 AST, compared JSON structures only. E4 changes shared definitions only mul; removes ladder; ordered def keys reduce 9→8, all other def objects and pool/declarations equal. E3 multiplication computes by ladder, E4 mul is primitive mul(a,b). Thus mathematical result specification for natural inputs should be preserved, but arbitrary content-input result relation still needs proof (including wrong-kind multiplication and entry flow); costs not the same.

## Proposed exact arbitrary-Value theorem

For all finite Value input v, schedule σ, grant k, outcome o, if Runs of exact E4 program main on σ,v,k,o and o.result is returned pell.0(empty tuple) (choice pell/count3, ordinal0), then there exist naturals d,X,Y,a0 and exact submitted period list L of triples (m_i,z_i,a_i) such that:

- v is precisely tuple [nat d,nat X,nat Y,nat 0,nat a0, encode period L]. Not existential substitution of different claimed numbers or certificate. a0>0, a0²<d<(a0+1)² (strict), L nonempty, all rows exact triples of naturals.
- L is the first full period of continued fraction of sqrt(d), as established by recurrence from (m0,z0,a_prev)=(0,1,a0): each row m_i=a_prev*z_prev−m_prev (exact nonnegative), z_i positive with d=m_i²+z_prev*z_i, a_i positive satisfying a_i*z_i≤a0+m_i<(a_i+1)*z_i and m_i≤a0. All rows except last have z_i>1; final row m=a0,z=1,a=2a0. Exact previous values and no earlier close must be extracted from successful loop. Strict sqrt bound proves nonsquare and d≥2.
- X>0, Y>0, X²=dY²+1. For every natural X',Y' with Y'>0 and X'²=dY'²+1, X≤X' and Y≤Y'. Equivalently least positive solution (least Y or X; positivity makes both equivalent). No arbitrary termination/fuel premise stronger than actual returned yes. Equality uses natural addition/multiplication, not truncated subtraction test. Mode field exact0, not unconstrained.

The E3 shelf prose reports plus least positive, nonsquare; its mathematical Pell.lean theorem firstHit_minimal has floor bound, first positive-hit state, Y'>0 and X'^2=dY'^2+1, proves state.q≤Y' and state.p≤X'. New statement should derive these hypotheses from program, not require them as hidden input restrictions. The code also contains two other tags **distinct from plus yes**, described below. If final card's theorem claims all three, preserve separate branch consequences, not combine all pell tags into “least + solution”.

## Hand extraction from main/loop/finish

main exact tuple len6; extracts d,x,y,mode,a0,per. Tests natural first five and mode≤2, a0>0, both strict square inequalities, period length natural positive. Starts loop with i0, prev m0,z1,a=a0, convergent seeds p2=0,p1=1,q2=1,q1=0, odd0. Row checks as above; computes next convergent from previous coefficient a_prev (not just row's a_i), p=a_prev*p1+p2, q=a_prev*q1+q2; flips parity 1−odd. Continues only with row z_i>1 while i+1≠n; final row exact closing triple. Thus after n rows p/q is convergent at index n−1 including a0 first. For n even, plus solution p/q. For n odd, −1 at p/q, plus solution by squaring p+q√d: (2p²+1,2pq). Mathematical continued-fraction period and fundamental-solution theorem necessary to infer minimality, not proved just by this syntactic unfolding. Need show certificate row sequence exactly standard CF floor recurrence including a0+m bound vs actual sqrt(d)+m (integer q, fractional part <1 makes same quotient floor); first period closure criterion q=1 at terminal valid under recurrence/no earlier q1. Need prove first hit corresponds to even period or doubled odd period to use E3 firstHit_minimal, not assume a nonminimal fundamental result.

finish branches:
- mode0 returns pell.0 only if submitted x,y equal the parity-adjusted plus pair.
- mode1 accepts pell.1 only for odd period, exact submitted x,y equal base p/q; mathematically least positive solution to X²+1=dY², not plus solution.
- mode2 accepts pell.2 only for even period **and x=y=0**. This represents absence of negative Pell solution, not a zero positive solution. A full theorem on pell.2 requires nonexistence of positive negative-Pell solution, via even-period theorem. Can prove absence of any nonnegative solution too since d≥2, x=0 would imply d*y²=1 impossible, y=0 impossible. The previous E3 README only describes mode0 plus branch; it is narrower than actual AST. If the new card aims only pell.0, non-plus tags out of scope, not “wrong” results. All three share strict nonsquare verification. 
- pair and finish deliberately compare both supplied x and y with expected naturals. Returned truth.false or bare none, unmatched failure, cut or incomplete run give no Pell theorem. No general claim for arbitrary malformed input or preservation of exact record bytes after changing mul.

## Frozen hand controls and counterexamples to weakened statements

|Input shape/address|Expected normal semantic outcome assuming adequate grant/no schedule|Reason|
|---|---|---|
|[d=2,X=3,Y=2,mode0,a0=1,[[1,1,2]]]|pell.0|One odd period, p/q=1/1 gives (3,2).|
|[2,17,12,0,1,[[1,1,2]]]|not pell.0|Another real solution 289−288=1, not minimal. Exact pair guard fails.|
|[13,649,180,0,3,[[3,4,1],[1,3,1],[2,3,1],[1,4,1],[3,1,6]]]|pell.0|Odd period5, base p/q=18/5, 2*324+1=649,2*18*5=180. Checks both.|
|[3,2,1,0,1,[[1,2,1],[1,1,2]]]|pell.0|Even period2, base p/q=2/1.|
|[2,1,1,1,1,[[1,1,2]]]|pell.1 not pell.0|Negative equation 1²−2*1²=−1.|
|[3,0,0,2,1,[[1,2,1],[1,1,2]]]|pell.2 not pell.0|Even period, explicit zero sentinels.|
|[2,0,0,2,1,[[1,1,2]]]|not pell.2|Odd period, negative solution exists.|
|[3,2,1,1,1,[[1,2,1],[1,1,2]]]|not pell.1|Even period, no negative solution.|
|d0 with X1,Y1 or X1,Y0, any a0/per|not positive tag|Strict a0>0 and sqrt bound impossible. Without d>0, algebraic equation X²=1 holds for arbitrary Y; different mathematical domain.|
|d1 or4 (square), a0=floor sqrt or one less|not positive tag|One strict square inequality fails, no valid certified period. Square d≥1 has plus only trivial Y0, so no both-positive solution.|
|d2 X1,Y0 mode0 correct certificate|not pell.0|Trivial solution valid equation but not in positive-Y minimization domain; pair mismatch. If theorem omits Y'>0, this trivial alternative contradicts claimed minimum.|
|d2 X0,Y0 mode0 or X0,Y1|not pell.0|No proper plus solution; exact pair. Negative zero-X solution possible only d=1,Y1, excluded square.|
|d2 duplicate period [[1,1,2],[1,1,2]]|not any positive tag|Earlier q1 forbidden; no multiple-period replacement.|
|d13 first row only or corrupt any row q=0|not any positive tag|Final close/positive denominator failure.|
|wrong length, wrong kind of d/x/y/mode/a0 or row field, mode3|not positive tag|Shape/natural/guard absent; actual result may false or none, not necessarily malformed pre-entry.|
|correct certificate, insufficient k or scheduled stop before result|no actual yes promised|Soundness implication conditional on actual returned positive Value; exact acceptance threshold separate theorem.|

No proof or exact price claim. Need actual semantic witness of a correct certificate to rule out vacuity in final Lean theorem, not just mathematical solutions. An exact pair threshold refers to componentwise W,C under no interruption. No implication all finite grants or all schedules return answer. Later compare frozen author statement, not proof.
