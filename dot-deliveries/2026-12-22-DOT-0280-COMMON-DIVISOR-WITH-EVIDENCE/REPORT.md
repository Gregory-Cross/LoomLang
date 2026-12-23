# 0280 · Greatest common divisor with evidence

**PARTIAL — exact mathematical certificate proof, complete proposed E3 subtraction producer and checker, and separately proposed future Divmod/Mul producer.** All 3,721 ordered small pairs in 0–60, 50 future-form pairs with operand widths up to 200 bits, and 148 false-certificate controls pass their respective independent mathematical checks. The first frozen prediction that both producers return identical coefficients was false on 1,770 pairs: both certificates remain valid. The actual E3 descriptor, installed reader/admission, evaluator, native execution, private mandatory records/wire, and any installed future extension are NOT RUN. This is conditional author evidence, not deployment or compiler qualification.

## 1. Standing and input binding

SOURCE: the 21 public files in INPUT_BINDINGS.json were individually obtained as Git blobs at the full base 7bae139e15a710fc57c1136afbb8a795c8b267cc and the two earlier named delivery commits. Every byte string was SHA-256 checked before use and rechecked. No unlisted source files. The E3 edition's closed forms, prices and ordered calls come from EDITION.md E3-a–c; the proposed input shape, binder and pool rules from PROGRAM-INPUT.md. ADD, SUB, COMPARE, TUPLE, GET, LENGTH, CASE, ANALYSIS, MATCH, UNMATCHED, CALL, LET, RESULT, OUTCOME and OBSERVATION supply the corresponding reference semantics and scope. MUL and DIVMOD are separately proposed B-1 rows, not in E3. The signed-number carrier follows the supplied 0260 REPORT; the named proof rules and assumptions are from 0265 REPORT (R0–R15, A1–A6). The earlier proof rule's private-stage wording is corrected from ADD and SUB: private stage under full hold before joint Commit. No private stage is itself a public effect.

PROPOSED: domain is an admitted tuple of naturals a,b and, for checker, a certificate of exactly the admitted shape. A canonical signed value is zsign.0(m) for +m, including zero, or zsign.1(m) for −m, with m>0. The certificate carrier is (d,q_a,q_b,x,y), its first three fields natural and its last two canonical signed naturals. A written AST is not evidence of installed admission; the program is for this mathematical carrier, not a general arbitrary-input decoder.

## 2. Certificate theorem and proof

INFERENCE: For nonnegative a,b, a certificate asserts
    a=d q_a, b=d q_b, ax+by=d.
If d>0 then d divides both a and b. Every common divisor divides ax+by=d, so d is the greatest nonnegative common divisor. Conversely if d=gcd(a,b), the two quotients exist, and elementary Euclid supplies the coefficients below. For d=0 impose q_a=q_b=0 and the equations imply a=b=0; gcd(0,0)=0 by convention. Identity alone is insufficient: with a=b=2, x=y=1 gives 4, not a common divisor. The producer returns one canonical zero certificate for (0,0), but nonzero inputs can have many valid coefficient records. Unique representation of each signed integer is not uniqueness of the witness.

For positive a,b put
    u=aP−bQ, v=bS−aR, PS−QR=1.
All six variables u,v,P,Q,R,S are natural, initially (a,b,1,0,0,1). Replace u≥v>0 by u−v, P+R, Q+S; replace v>u>0 by v−u, R+P, S+Q. The displayed identities survive substitution; the determinant survives adding a row multiple, and gcd(u,v) is unchanged. The sum u+v strictly decreases. In the future division form the respective update multiplies the added row by q=floor(larger/smaller)>0 and uses the remainder; the same proof and decreasing measure apply. If u=0<v=d, inversion of the determinant-one system gives a=dQ and b=dP, while d=bS−aR. Therefore return (d,Q,P,−R,S). If v=0<u=d, invert to obtain a=dS,b=dR and d=aP−bQ: return (d,S,R,P,−Q). Initial zeros use the same formulas; both zero is explicit.

For positive a,b and positive u,v, inverse equations a=S u+Q v and b=R u+P v show S,Q≤a/d and R,P≤b/d. The returned nonzero remainder's coefficient row is unchanged on the terminal subtraction or division; hence |x|≤b/d and |y|≤a/d in the positive-input case. The zero-input boundary has its separate explicit coefficient (0,1) or (1,0). Factors q_a,q_b are then exact. These inequalities are bounds on the produced witnesses, not arbitrary alternative Bézout coefficients.

## 3. Complete source and proof from its text

PROPOSED: program.py defines the written expression trees (all helper bodies included); PRODUCE.json, CHECK.json, PRODUCEFUTURE.json and CHECKFUTURE.json are the complete resolved definition trees for the named entry. 13 candidate full JSON documents supply six E3 subtraction and six E3 checker starts plus one clearly marked future form. There are no built-in signed arithmetic operations. The program uses natural inputs and six natural accumulators as above.

Readable definition map:
- `produce(a,b)` calls subloop(a,b,1,0,0,1); subloop tests u=0 then v=0, else u<v vs u≥v. The two recursions update the respective row exactly as section 2. finishu/finishv return factors/coefficient tags exactly as shown; negative(m) uses positive zero rather than negative zero.
- `produceFuture` replaces subloop by divisionloop, with quotient and remainder destructured by indexed Get and a proposed Mul for the row updates. The loop terminates by the same sum measure. This requires the proposed Mul and Divmod functionality, not E3.
- `times(a,b)` chooses larger operand as the repeated addend; timesloop(a,b,acc) returns acc if b=0, otherwise tail-calls with b−1,acc+a. Induction on b proves acc+ab. The checker validates canonical signs, zero case, factors and identity. `identity` uses the sign tags: (++): axmag+bymag=d; (+−): axmag=d+bymag; (−+): bymag=d+axmag; (−−): 0=axmag+bymag+d. Each is exactly the integer identity expressed with naturals. Each rejection is within the typed domain and never produces a positive validity claim. The multiplication-free E3 checker is complete; checkFuture replaces times by proposed Mul only.

INFERENCE using 0265 rules: R0–R6 compose paid literals, locals, calls and ordered constructors, R7–R10 authorize the arithmetic, Compare and exact Get under their source preconditions; R13 accounts for terminal observations; R14 proves termination by each strictly decreasing measure; R15 applies to tail calls in the whole-result positions. The exact rule premises A1–A6 are not independently established for an installed evaluator: admitted resolved start, correct reference arithmetic and selection, composition, distinct actual producer witnesses, healthy capacity and delivery, and elementary natural induction. The source proof plus funding lemma is conditional; actual record identity, native and installed admission are separate checks.

## 4. Exact logical price recurrence

SOURCE: E3-b and ADD/SUB/COMPARE/TUPLE/GET/CASE/CALL, with Mul/Divmod proposed in their named pages. For width β(x)=max(1,bit_length(x)), a=β(x), b=β(y), m=max(a,b), p=β(2(a+b+2)):
- reads/call/entry r=(1,0) per reached event;
- Add=(a+b+3(m+1)+4p,β(x+y)); Sub=(a+b+a+4p+2(m+1),β(max(x−y,0)));
- Compare=(a+b+4+4p+[a=b]2m,2); Get at index i=(2+β(i),0);
- tuple inputs v_i, h(n)=β(n), h(tuple or case)=1: (sum h(v_i)+j+1,j+1); case payload v: (h(v)+2,2).
- proposed Mul=(a+b+(a+b)+8p+2(ab+a+b),β(xy)).
- proposed Divmod for positive divisor: R=3+max(1,a−b+1)+min(a,b); T=8p if a<b else b+1+8p; γ=2R if a<b else 8a(b+1)+2R; (a+b+R+T+γ,3+β(q)+β(rem)).

Define the exact compositional evaluator cost on the complete program trees: local/literal r; ordered argument costs plus call r plus body; let initializer and body; analysis subject and reached arm; tuple sum children plus its exact invoice; case payload plus invoice; Get children then its row; primitive children then its row; top root r. All model rows use precisely this recurrence. Paid event count is identical recurrence with each priced event 1 and all structural operations 0. It gives exact pair and steps for every healthy finite call tree, including each specific input. Neither logical construction nor logical work is wall-clock cost.

As a check on the recurrence let J(x,y)=2r+Compare(x,y). A positive subloop step adds J(u,0)+J(v,0)+J(u,v)+10r+Sub(selected larger,smaller)+Add(two updated row coordinates)+next loop; positive divisionloop has the same three J, plus 16r, one Divmod, Get0,Get1, two Mul, two Add, next loop. Terminals with u=0 count J(u,0)+6r+finishu; with v=0 count J(u,0)+J(v,0)+6r+finishv. The definition tree is the authoritative exact recurrence, including terminal zero tag/tuple constructions. times=J(a,b)+4r+timesloop(max,min,0); timesloop adds J(b,0)+r when b=0, otherwise J(b,0)+6r+Sub(b,1)+Add(acc,a)+next. The checker sums the exact helper costs per the same recurrence.

INFERENCE: for positive inputs L=max input width, M=max input number, each repeated-subtraction step strictly decreases the maximum except an equality step which terminates; at most M subtractions. The ordinary mathematical family (M,1) attains M; no large instance was executed. For adjacent positive Fibonacci F_k,F_(k−1), k≥3, repeated subtraction uses k−1 updates and division k−2 (ending with exact division); consecutive remainders in reverse grow at least as fast as Fibonacci over the positive division recurrence. At most O(L) positive division steps since max halves over two successive nonterminal divisions. With coefficient bounds the subtraction form costs O((T+1)L) work and construction for T updates; future division O(L³) work and O(L²) construction as conservative logical ceilings. There is no finite largest price independent of operand widths. The checker on a produced valid certificate makes exactly min(d,q_a)+min(d,q_b)+min(a,|x|)+min(b,|y|) repeat-add loop updates (zero goes through the explicit zero path), with branch-dependent fixed overhead and actual widths; the proposed Mul checker gives O(L²) logical work for produced witnesses. Arbitrary larger valid coefficients require their own widths. These are symbolic mathematical comparisons, not measured large workloads.

## 5. Frozen checks and prices

Frozen rule: all 61² = 3721 ordered pairs up to 60; 50 fixed-seed modest natural pairs up to 200 bits using only the proposed future form; 148 ordinary false-certificate controls; 15,000,000 paid-event cap and 1 GiB virtual-memory cap, serial execution. The complete corrected run paid 3,293,110 events; cap was not reached. FIRST.log preserves the failed prediction's error with the private cloud path replaced by a relative delivery path; the exact separator (1,2) is known: subtraction yields (1,1,2,−1,1), division yields (1,1,2,1,0). Both valid. Equality orientation differs when a future quotient update zeroes one remainder. No algorithm or panel tuned; only comparison of certificates was changed to two independent equations, plus the recorded count of differences.

| Panel | Producer W | Checker W | Producer C | Checker C | Checker W lower |
|---|---:|---:|---:|---:|---:|
| E3 small |9,032,027|11,951,740|718,528|1,105,020|1,075/3,721|
| Proposed future small |6,298,048|2,642,392|328,758|159,977|3,597/3,721|
| Proposed future 50 pairs |81,689,381|2,596,056|825,541|43,735|50/50|

For small E3 cases 2,646 cost more W, 1,022 lower on both axes; future small 124 dearer and 3,512 cheaper on both axes. There were 1,951 identical and 1,770 unequal valid producer certificates. Compare the checker only when evidence is already provided: obtaining evidence is not free. The E3 checker performs repeated addition for divisibility and combination; eliminating producer work does not guarantee savings. In the ordinary (48,18) example, certificate (6,8,3,−1,3), the E3 producer W1147 C81, checker W1969 C150, future producer W1793 C79 and proposed future checker W703 C43. In (60,1), sub W12559 C1037 vs check W790 C46. At (0,0), producer W98 C14, E3 checker W543 C33. Full CSV and JSONL rows, exact pair/paid counts and source definitions supply replay evidence. No actual large subtraction or large E3 checker execution.

Independent check: the private Max worker read the final output and checked all 21 source hashes, 3721 unique ordered pairs, both residual equations and coefficient bounds, all 50 future rows and 148 independently invalid controls, price aggregates, and all 13 authored JSON documents (3717 sites,338 call sites,1117 distinct written argument positions, scope and pool validity and sample grants). The root repeated mathematical residuals and aggregate counts and source SHA-256 checks; ROOT-AUDIT.log records this. The static document audit is not actual E3 admission.

## 6. Reproduce and limits

The scripts are entirely author-issued Python standard-library models; Python 3.12.16, Git 2.56.1. Use a fresh scratch copy, one check at a time with `ulimit -v 1048576; python -B model.py`. The first frozen assertion about identical coefficients failed before a panel result; corrected run preserves panel, producers and both independent residual checks. FIRST.log retains the failure; RUN.log and RESULTS.json contain final totals. Actual installed E3 descriptor/reader/native/wire NOT RUN. No general solver, optimization service, cryptographic application, or host performance claim.
