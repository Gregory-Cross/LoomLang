# Degree/width price theorem and measurements (INFERENCE; logical E3 W,C only)

Fixed family, s variables (2 or 4), core numerator degree d, boundary factor Z of degree z, fixed polynomials A,B,δ,D. q for normalized RHS claim's falling factorial degree (absent otherwise). Let t=binom(d+s,s) numerator slots (all monomials of total degree≤d), h=number of nonzero monomials of D (known fixed polynomial); l=3+2h+2t+2(q+1) if normalized, else l=3+2h+2t. Input is l natural lanes. Let T=max(d+z+max(deg A,deg B),deg B+deg δ). Number H of residual coefficient rows ≤ binom(T+s,s), because the shifted k polynomial does not raise total degree. Number E of signed-weight equalities is h+H+(q+1 if normalized). Let S be sum of absolute integer matrix coefficients across all equalities, including each unit for denominator, claim constant and j for each ΔQ coefficient j. The generator uses one read per repeated scalar unit; not multiplication.

If ||·||₁ denotes sum of absolute polynomial coefficients, shifting k to k+1 inflates a polynomial of degree a by at most 2^a (binomial expansion, triangle inequality). Each matrix column A·(Z monomial)(k+1)−B·(Z monomial)(k) therefore has coefficient ℓ₁ norm at most ||Z||₁(||A||₁ 2^(d+z)+||B||₁). Summing t columns proves
S ≤ t ||Z||₁(||A||₁ 2^(d+z)+||B||₁) + h + (1+q(q+1)/2 if normalized).
This bound applies to integer exponents and coefficients for these fixed denominator families. RHS constants not part of S because each is a single literal (their width enters b below). It is intentionally loose, not an asymptotic claim of optimality; binary doubling instead of repeated adds is a possible future improvement.

Exact site count M=22+9l+5E+4S. Proof from checker.py generator: outer shape length/EQ uses 6 sites, final yes1 site, each lane binding get(local p,literal i) plus let uses4, natural-kind compare each lane to itself plus literal no, case analysis uses5, three id/base equalities use5 each; one coefficient equation with total scalar multiplicity s_i=Σ|weight| generates 2 side trees of s_i reads + 1 constant each, with s_i additions per side; then compare, case, no literal, i.e. 4s_i+5. Sum yields formula. Every written site reachable through syntax, no recursive definitions, calls, or shared child sites, no site executes twice; one entry event plus at most M priced sites. Stops or failing branches shorten prefix; no false branch omitted from syntax bound. Verified exact M against all 12 generated graphs in PRICE-CHECK.log.

Take b=max(1, binary widths of natural input lanes and all literals, including positional indices/input length); B*=b+ceil(log2 M). Every sum of ≤M natural-lane/literal leaves has value ≤ M(2^b−1), so width ≤ B*. This also bounds length/index numerals; comparisons produce order case with construction2; none is non-natural with h=1. E3-b:
- entry/local/literal: W1 C0; get common W≤2B*+1, C0; length tuple W≤1+B*, C≤B*; wrong kinds within same conservative limits.
- add naturals quote W=a+b+3(m+1)+4p, p=bits(2(a+b+2)), so W≤5B*+3+4 bits(4B*+4), C≤B*.
- compare naturals bound W≤4B*+4+4 bits(4B*+4), C2, ≤ add W ceiling for B*≥1. Comparison on wrong kind W≤2B*+1,C0.
- let and analysis structural. Inputs/pool data not charged as constructed value in this run.
Hence **W≤(M+1)[5B*+3+4bits(4B*+4)], C≤(M+1)max(B*,2)** for any admitted same-shape natural certificate in this fixed family (even wrong ones and truncated paid prefixes). With valid shape, ample grants at these bounds and no external interruption, engine can finish under semantic rules, not a machine-time/storage guarantee. Malformed documents, physically incomplete runs and output transfer not priced by this bound. Width cannot be eliminated from a degree-only bound because caller can represent same signed coefficient using arbitrarily large canceling naturals.

## Comparison to actual runs on Linux by Dot (row family, q=0)

P added same nonnegative padding to positive/negative numerator slots (0,15,4095), preserving the integer but changing widths. b=max including literals; q=0 isolates numerator-degree price. Bound computed before each run by run.py; all actual 296 paid totals are within bound and all reached-event counts ≤M+1. No actual cap hit.

| core d | padding | b | M | paid W,C | bound W,C |
|---:|---:|---:|---:|---:|---:|
|0|0|4|165|999,64|14442,1992|
|0|15|5|165|1331,110|15272,2158|
|0|4095|13|165|2011,206|22576,3486|
|1|0|4|285|2051,115|26312,3718|
|1|15|5|285|3134,288|27742,4004|
|1|4095|13|285|5446,640|40326,6292|
|2|0|5|500|4105,209|48597,7014|
|2|15|5|500|6856,685|48597,7014|
|2|4095|13|500|12476,1581|70641,11022|
|3|0|5|874|7941,373|92750,13125|
|3|15|5|874|14113,1500|92750,13125|
|3|4095|13|874|26125,3484|127750,20125|

Larger degree increases basis count, matrix expansion and generated syntax; wider canceling lanes increases arithmetic charges even for same certificate. No degree-only W guarantee independent of representation. Largest output3,092,439 bytes for d3,padding4095; no extrapolation to physical storage. The simple bound is about 5–15× larger than measured W among these examples, useful conservative sizing but not optimal. Main q10 rows measured separately in RUNS.jsonl.
