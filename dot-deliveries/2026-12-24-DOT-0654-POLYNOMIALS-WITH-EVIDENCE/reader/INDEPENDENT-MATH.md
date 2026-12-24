# Independent mathematical forecast audit (0654)

Inputs read: frozen author TEST-FORECAST.json SHA-256 61f3ad4f8d9f06b46116735f220abfb93dca4782fada864eedc0a654f10a5065 and FREEZE.md SHA-256 08bc75eb7d8c96a69734394532a9f9ff15662ef67cd032613e58938ccf003dee (the frozen domain/output labels). No author observed outcomes, finder source, proof, runtime data or native results inspected. This is hand mathematics, not an independently executed checker. There are 40 entries: 30 known mathematical baseline outcomes (23 irreducible, 7 reducible), plus ten deliberately unsuitable mathematical certificates.

## 10 Eisenstein-positive forecasts

Use the ascending coefficient convention and the frozen shifts 0,1. For a monic integer polynomial, a prime dividing all nonleading coefficients but whose square does not divide the constant proves irreducibility over Q by Eisenstein. Integral translation preserves irreducibility.

| ID | Check |
|---|---|
| e01 | x²+2: p=2, constant 2 not divisible by 4. |
| e02 | x²−2: p=2, constant −2 not divisible by 4. |
| e03 | x³+2: same. |
| e04 | x⁴+2: same. |
| e05 | x⁵+2: same. |
| e06 | (x+1)²+(x+1)+1=x²+3x+3, p=3. |
| e07 | (x+1)⁴+1=x⁴+4x³+6x²+4x+2, p=2. |
| e08 | sum of powers (x+1)^i, i=0..4, equals x⁴+5x³+10x²+10x+5, p=5. |
| e09 | x²+5: p=5, constant 5 not divisible by 25. |
| e10 | x³−5: p=5, constant −5 not divisible by 25. |

All ten certificates satisfy the stated mathematical condition; expected answer.1 is consistent with the frozen label convention.

## 10 modular-positive forecasts

A monic integer factor of positive proper degree reduces to a monic factor of the same degree modulo every prime. Complete field factors (with multiplicity) constrain proper possible degrees, so an empty intersection up to floor(n/2) excludes any nontrivial rational factorization by Gauss. For each field factor below I checked its product and irreducibility. A degree2 or degree3 polynomial over a field is irreducible iff it has no root.

| ID | Check |
|---|---|
| m01 | p=2, f becomes x²+x+1; at x=0,1 values 1,1, no root. |
| m02 | p=3, x²+1 values 1,2,2 at 0,1,2. |
| m03 | p=3, x²+4 reduces to x²+1, same. |
| m04 | p=2, x²+x+3 reduces to x²+x+1, same. |
| m05 | p=2, x³+x+1 values 1,1 at 0,1. |
| m06 | p=2, x³+x²+1 values 1,1. |
| m07 | p=2, x⁴+x+1 values 1,1; only irreducible monic quadratic is q=x²+x+1, and division remainder is 1, using x³=1 and x⁴=x mod q. |
| m08 | p=2, x⁴+x³+1 values 1,1; remainder mod q is x, hence no quadratic factor. |
| m09 | p=2 product (x+1)(x³+x+1)=x⁴+x³+x²+1, which matches reduction of x⁴+3x³−7x²+1; cubic irreducible as above. Degrees {1,3}, truncated proper subset degrees {1}. p=3 product (x²+1)²=x⁴+2x²+1, exact reduction; each quadratic irreducible as above. Degree multiset {2,2}, possible proper degree {2}. Intersection empty. |
| m10 | p=2, x⁵+x²+1 has no linear root and remainder 1 mod q (x⁵=x² mod q); any reducible degree5 with no linear factor would have split 2+3 and thus an irreducible quadratic. |

All 10 complete modular factorizations match the stated reductions and exclude proper rational factor degrees; answer.2 consistent with the freeze.

## Seven direct factor forecasts

All factors below are monic, strictly positive degree, exact integer products, so answer.0(empty) (reducible) is correct under the frozen convention.

| ID | Product |
|---|---|
| f01 | (x−1)(x+1)=x²−1. |
| f02 | (x+1)²=x²+2x+1. |
| f03 | x(x²−1)=x³−x. |
| f04 | (x²+1)²=x⁴+2x²+1. |
| f05 | (x²−1)(x²−4)=x⁴−5x²+4. |
| f06 | (x−1)(x⁴+x²+1)=x⁵−x⁴+x³−x²+x−1. |
| f07 | (x+1)(x²+2x+1)=x³+3x²+3x+1. |

## Three known-irreducible unknown certificates; all-prime obstruction

General identity for distinct positive primes a,b:
F(x)=x⁴−2(a+b)x²+(a−b)², with root α=√a+√b.
Since α(√a−√b)=a−b, α≠0, we recover √a=(α+(a−b)/α)/2 and √b=(α−(a−b)/α)/2. The field Q(√a,√b) has degree 4: √b cannot equal r+s√a for rational r,s, since squaring gives 2rs√a=0, forcing r=0 or s=0; either b a rational square, or b/a a rational square, both impossible by prime valuations. Thus the minimal polynomial of α has degree4 and equals monic F. This establishes irreducibility over Q for all three (a,b)=(2,3),(2,5),(3,5).

For **every** prime p, including primes dividing either a,b, a−b or 2, all roots of the monic reduction F in an algebraic closure lie in F_{p²}. Indeed x²−a and x²−b split in the field of degree2 (any irreducible quadratic over F_p splits there, a statement also valid in characteristic2 with repetitions); the factor identity over that field gives F=∏(x−(±√a±√b)). Therefore every irreducible modular factor has degree1 or2, with repetitions counted even at ramified/bad primes. As their degrees sum to4, a proper subset of degree2 always exists: if there is a factor of degree2 select it, otherwise select any two of four linear factors. Consequently there is no all-primes modular-degree-intersection certificate eliminating degree2 for these quartics. This does not rule out other mathematical certificate methods.

| ID | Frozen field products and masks |
|---|---|
| u01 | (a,b)=(2,3), F=x⁴−10x²+1. p=2 (x+1)^4=x⁴+1; degree 2 possible. p=3 (x²+1)^2=x⁴+2x²+1; degree2 possible and quadratic irreducible. |
| u02 | (a,b)=(2,5), F=x⁴−14x²+9. p=2 (x+1)^4=x⁴+1. p=5 (x²+3)^2=x⁴+x²+4; original reduction same, roots of x²+3 would square to2, but squares mod5 are 0,1,4. Both degree2. |
| u03 | (a,b)=(3,5), F=x⁴−16x²+4. p=2 x⁴ (four repeated x factors). p=3 (x²+1)^2=x⁴+2x²+1, irreducible quadratic as above. Both degree2. |

Expected **natural 0** means this submitted certificate does not establish either intended classification; it is not answer.0(empty), not proof of reducibility, and not an unfunded run.

## Ten unsuitable-certificate controls

- w01: proposed p=4 composite, invalid as an Eisenstein prime.
- w02: 11 is actually prime, and x²+11 is genuinely Eisenstein at 11; frozen shelf supports only {2,3,5,7}, so this certificate is outside that finite method domain. It is not mathematically false Eisenstein.
- w03: f(x+2)=x²+4x+6 really is Eisenstein at 2, but shift 2 is outside supported shifts {0,1}. Same scope distinction.
- w04: x²+x+2, odd coefficient of x violates proposed p2.
- w05: x²+4, constant divisible by 4 for proposed p2.
- w06: proposed (x+1)^2=x²+2x+1, not x²+1.
- w07: proposed 1·(x²+1) equals original but one factor has degree0, not evidence of reducibility.
- w08: x²+1=(x+1)^2 modulo2, so presented sole factor is reducible.
- w09: (x+1)^2=x²+1 modulo2, not x²+x+1.
- w10: valid p3 repeated irreducible quadratic factors of u01, but degree2 survives as above.

All ten expected natural-0 labels match the frozen certificate-domain distinction.

## Census scope/count check (prior to any supplied aggregate)
Degree d has 11^d monic polynomials with d free coefficients in [-5,5]. Counts d=1..5: 11,121,1,331,14,641,161,051 => total 177,155. Proper-degree mask restricted to 1..floor(d/2) explains why all degree1 polynomials pass the modular degree argument without any positive proper degree. Aggregate values beyond domain size will be checked arithmetically only if supplied separately; I have not independently rerun this census.
 
Disposition: **PASS** all 30 mathematical forecast claims and 10 unsuitable certificate predictions as paper checks conditional on frozen labels/scope. No independent field-checker, author-model, evaluator, native, theorem or price run.

## Aggregate arithmetic audit (lead-supplied counts only; no raw census rows)
The lead separately provided the aggregate columns n,total,E0,E (including shift1), M1,M2 (including M1), both=E∩M2, neither:

| n | total | E0 | E | M1 | M2 | both | neither | independent E+M2−both |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 11 | 6 | 9 | 11 | 11 | 9 | 0 | 11 |
| 2 | 121 | 22 | 44 | 89 | 89 | 43 | 31 | 90 |
| 3 | 1331 | 86 | 211 | 948 | 948 | 179 | 351 | 980 |
| 4 | 14641 | 358 | 864 | 9244 | 10306 | 683 | 4154 | 10487 |
| 5 | 161051 | 1574 | 5056 | 94202 | 109818 | 3557 | 49734 | 111317 |
| Total | 177155 | 2046 | 6184 | 104494 | 121172 | 4471 | 54270 | 122885 |

Every per-degree neither value is exactly total−E−M2+both. Column sums agree with all reported totals, including union 122885, hence 54270 neither, and the lower/upper inclusion inequalities E0≤E, M1≤M2, both≤min(E,M2) hold per degree. The both count is not a distinct additional proof class in the union.

Independently for degree1, x+a with a in [-5,5], direct Eisenstein constants a∈{-5,−3,−2,2,3,5} give exactly 6. Shift1 adds a∈{-4,1,4} not in that initial set, giving E=9. Every monic linear is field-irreducible, with no proper factor degree available, so M1=M2=11 and both=9. This independently validates the entire small degree1 aggregate, not just arithmetic.

The aggregate 23937 distinct monic residues for the four primes follows because 11 consecutive integer coefficients cover each residue modulo p≤7, and every degree-d monic polynomial has d free coefficients. Sum of powers d=1..5:
p2:62; p3:363; p5:3905; p7:19607; total 23937. This checks the residue-census domain cardinality, not whether the reported field product tests actually executed or passed. I did not re-enumerate the larger degree2–5 census. Aggregate arithmetic PASS; mathematical classification counts are supplied by lead except for the independent degree1 calculation.
