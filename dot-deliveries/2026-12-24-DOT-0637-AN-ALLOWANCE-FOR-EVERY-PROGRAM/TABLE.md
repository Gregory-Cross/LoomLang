# Size-only allowance table (candidate, not command's accepted PROVED map)

bits(0)=1. Four useful formulas completed by hand source induction and bounded measurements, generic kernel arithmetic lemmas. Other four not delivered as promises.

| Program | visible sizes | candidate / status | measured ratio W,C |
|---|---|---|---|
|08 prime proof tree|root n, certificate nodes, factor rows, sum of exponents, max operand width|NOT FINISHED. A coarse speculative event envelope proportional to (nodes+rows+sum k+1)(bits(n)+1)^3 with row work proportional to bits(n)+log bits(n) is a proof direction only, not a verified formula; requires separate n/q and accumulator invariants for each ladder.|NOT RUN|
|09 shortest walk|vertices n, edges m, path entries p, max absolute input component M|finite certificate closed eight-column dot product in formulas.py, PROOFS.md; nonfinite modes not exposed.|2.20–2.52 W, 2.02–2.40 C|
|10 Pell least solution|period length, row widths, d,a0 and claimed x,y widths|NOT FINISHED. Proposed size direction: convergent width bounded by sum of bits(a_i+1) plus fixed initial width; nested old multiplication ladder work scales quadratically in operand width. Need per-round tight arithmetic invariant and exact branch counts; a loose (period+1)(max width over all intermediates)^2 envelope without constants is not a usable proof.|NOT RUN|
|11 planar triangle|n,m,faces h, total rotation/face positions R,F, root count z, max natural M|planar certificate dot product in formulas.py; other obstruction modes not exposed.|2.69–2.98 W, 2.28–2.50 C|
|12 irreducible polynomial|degree, coefficient widths, prime, shift, number/degree of factors and rows|NOT FINISHED. Kind1 shifted coefficient bound can start from degree+max coefficient width+bits(degree+1); kind2 bounded prime and degree, count finite polynomial trials by p^k, but whole old list/field recurrence and exact price envelope not proved. These are dimensions/prospective terms, not an allowance.|NOT RUN|
|13 binary code distance|rows m, length n, claimed d width and visible lower-list length2^m|plain certificate closed formula in binary-helper/bound.py and candidate_entries.py; other mode not exposed.|1.72–1.95 W, 1.54–1.91 C|
|15|unavailable exact numbered source|NOT RUN; no formula or sizes guessed from numbering.|NOT RUN|
|20 colouring|n,k; bounded packed row width, bounded fields|unchanged bound 0631 nKGrant, still hand source-specific premise join.|1.38–1.48 W, 1.08–1.43 C|

Existing PROVED map unchanged. Command may show no proved number and a draft hand bound after optional extension patch; do not auto-write a draft candidate as a proved grant. Once independently qualified, a page could say: 09 “count vertices, edges and supplied path length; use the finite-distance candidate formula”; 11 “count faces/rotation positions and root rows from the supplied planar certificate”; 13 “use number of generator rows and word length for ordinary binary plain evidence”; 20 “use vertices and claimed colour count for bounded packed fields”. Each is a proposal only.

## Five measured valid sizes, fresh Linux ordinary reference
|program|size|exact W,C|candidate W,C|ratio W,C|
|---|---:|---:|---:|---:|
|09|2|3645,215|9168,514|2.515,2.391|
|09|3|5627,338|12396,692|2.203,2.047|
|09|4|7717,465|17241,996|2.234,2.142|
|09|6|12092,753|26662,1582|2.205,2.101|
|09|10|21178,1377|48417,2784|2.286,2.022|
|11|3|11240,697|31476,1722|2.800,2.471|
|11|4|14899,936|44383,2340|2.979,2.500|
|11|5|18814,1168|52848,2775|2.809,2.376|
|11|6|22792,1402|61313,3210|2.690,2.290|
|11|8|30641,1903|84162,4468|2.747,2.348|
|13|(1,3)|4115,256|7247,413|1.761,1.613|
|13|(2,3)|6646,413|11424,636|1.719,1.540|
|13|(3,3)|10784,668|19872,1158|1.843,1.734|
|13|(4,4)|22312,1397|42226,2513|1.893,1.799|
|13|(5,5)|46846,2908|91558,5556|1.954,1.911|
|20|0|900,68|1272,74|1.413,1.088|
|20|3|6499,418|8982,494|1.382,1.182|
|20|5|11807,772|16375,958|1.387,1.241|
|20|8|25008,1698|36900,2325|1.476,1.369|
|20|12|52605,3898|76096,5547|1.447,1.423|
