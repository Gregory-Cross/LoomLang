# 0580 independent mathematical reader before author's statement/proof

Read card and exact bound examples/12-irreducible-polynomial/README.md (SHA256 ec8058558ab8a47d4fa5ccd445d2bc2ca173b3336c41ce8c3dbd440daf40f929). No author source or proof. The following derives the scope and hand checks from the page; no evaluation or Lean run.

## Minimal divisor-degree lemma

Let p be prime, K=F_p, and a₁,...,a_r a finite **list of places** (not a set of coefficient identities), each monic irreducible with positive degree. Let f=∏ a_i, empty product 1. For every monic g dividing f, deg(g)=∑_{i∈S}deg(a_i) for some subset S⊆{1,...,r}; g=1 and g=f permit empty/all subsets. Stronger: g=∏_{i∈S}a_i exactly, not just equal degree. Need not prove uniqueness of factorization, nor existence for arbitrary f. It suffices that irreducible a divides gh ⇒ a divides g or h. For f=gh with g monic and f monic, h is automatically monic and nonzero from leading-coefficient multiplication. Peel a₁. If a₁|g write g=a₁g', cancel a₁ to obtain ∏tail=g'h; apply induction to g', then include place1. If a₁|h peel it from h, cancel and apply induction to g. At empty list both factors monic and degree0 by degree additivity, thus both 1. Distinct list positions may have identical values; induction consumes each at most once, and cancellation removes exactly one occurrence. This argument avoids full UFD machinery.

Euclid's lemma: if irreducible a does not divide g, polynomial gcd(a,g) must be unit (nonzero monic gcd dividing a has deg0 or associates to a). Polynomial Euclidean division gives Bézout A*a+B*g=1; multiply by h, and a|gh then a|h. Instead of global gcd infrastructure, choose nonzero minimum-degree polynomial in ideal {A*a+B*g}, normalize leading coefficient by inverse, divide a and g by it, and use minimality to force both remainders zero. This constructs Bézout directly. Prime is used in inverses of nonzero residues 1,...,p−1 and no zero divisors (integer Bézout gcd(p,x)=1 gives inverse mod p). Degree adds under products and cancellation in K[X] uses that leading nonzero residues cannot multiply to zero. Composite modulus destroys these: over Z/4, (2X)^2=0, 2 has no inverse. Merely checking p>1 is insufficient.

Application: monic integer polynomial F and hypothetical monic integer factors G,H of positive degree. Reduce modulo each listed prime; G,H retain degree since leading 1 stays nonzero. Let k=min(degG,degH) ∈ [1, floor(deg F/2)], independent of p. The lemma puts k in each row's subset sums, impossible if for every such k at least one row excludes it. Repeated rows/primes harmless. To pass to Q use monic Gauss transfer premise: a positive-degree rational factorization of monic integer F yields positive-degree monic integer factors. No irreducibility converse follows: row evidence can be insufficient or unavailable; program restricts primes and degree, and logical grant vs host records/caps differ. The arbitrary-value forward theorem must extract exact submitted canonical monic F, degree 1..6, nonempty rows of allowed primes, irreducible monic nonconstant factors with natural residue coeffs<p, exact products F mod p, and degree exclusion. Only assumed rational-to-integer transfer may remain explicitly conditional; malformed values must not yield answer.2.

## Hand panel p=2 and p=3, degrees ≤4

For p2 choose L=X+1, Q=X²+X+1, C=X³+X+1, U=X⁴+X+1. Q has no roots 0/1; C no roots, so cubic irreducible. U no roots and the only monic irreducible quadratic Q (X²+1 has root1, X²+X root0, X² root0); X³=1 and X⁴=X modQ, so U remainder 1. Hence U irreducible.

For p3 use L=X+1, Q=X²+1, C=X³+2X+1, U=X⁴+X+2. Q has residues 1,2,2 on 0,1,2; C has all 1; U gives 2,1,2. The monic irreducible quadratics over F3 are X²+1, X²+X+2, X²+2X+2 (from a,b∈{0,1,2}, b≠0 and no root). U has residues X, X+1, X+1, respectively, by replacing X² by −aX−b. Thus U irreducible.

Each of the following 11 rows gives two hand controls (one per p using the respective L,Q,C,U), all degree partitions up to4. Products themselves encode the listed factor places; monic divisor representatives given by the products of these places, and their degree sets computed by adding one place at a time. These are 22 finite specific cases checked algebraically, not exhaustive across all coefficient choices or ordered lists.

| n | row places | monic divisor candidates | degree set |
|---|---|---|---|
|1|L|1,L|0,1|
|2|L,L|1,L,L²|0,1,2|
|2|Q|1,Q|0,2|
|3|L,L,L|1,L,L²,L³|0,1,2,3|
|3|L,Q|1,L,Q,LQ|0,1,2,3|
|3|C|1,C|0,3|
|4|L,L,L,L|1,L,L²,L³,L⁴|0,1,2,3,4|
|4|L,L,Q|1,L,L²,Q,LQ,L²Q|0,1,2,3,4|
|4|Q,Q|1,Q,Q²|0,2,4|
|4|L,C|1,L,C,LC|0,1,3,4|
|4|U|1,U|0,4|

Representative repeat checks with exact expansions: p2 L²=X²+1 (divisor degree1), L⁴=X⁴+1 (degree2 divisor L² needs TWO equal places), Q²=X⁴+X²+1 (degree2 and4). p3 L²=X²+2X+1, L⁴=X⁴+X³+X+1, Q²=X⁴+2X²+1. In p3 Q², degree2 present and degree1 absent; irreducible Q and exact repeated factorization. The table includes products of identical factors, but the same degree sets apply to equal degrees from distinct factors: e.g., p3 X(X+1) has degrees 0,1,2 and two distinct monic divisors degree1.

Bound example f=1−7X²+3X³+X⁴: mod2 LC=X⁴+X³+X²+1, mod3 Q²=X⁴+2X²+1. Degree sets intersect only 0,4; k=1 excluded mod3, k=2 excluded mod2. Exact product and irreducibility of factors checked above. This establishes mathematical certificate validity. Not an independent actual run.

## Separating faults

1. Dedup repeated factor list by value: p2 f=L⁴, need degree2 via L²; dedup by identity leaves only 0,1, causing false exclusion of degree2. If degree1 already allowed, use p2 f=Q²: dedup discards degree4 but whether decision changes depends on k bound. More direct changed decision: f=L⁴ and another row with degree2 but not1 (requires compatible F reduces accordingly, see example below). Core lemma already false for repeated places at k≤half in L⁴ (2).
2. Repeated degrees used unlimited times rather than positions: row [L,C] allows actual 0,1,3,4 but unlimited L wrongly adds2; this rejects the page's valid certificate. Distinguish false negative from false positive.
3. Counting a row [Q,Q] as one Q changes exact product to degree2 and can hide invalid product when original f degree4; exact row product must precede degree test.
4. Removing irreducibility check: list [f] for reducible f=(X+1)^2, p2, produces degrees0,2 falsely excludes1; claimed irreducibility of f over Q invalid.
5. Removing exact product: f=(X+1)^2, certificate row [X²+X+1] p2 is unrelated irreducible quadratic, gives false yes.
6. Removing nonempty row requirement: degree1 no k to exclude, so still mathematically irreducible; but source certificate domain wrong. For degree≥2 ∀k∃row excludes is not vacuous even if rows empty.
7. Wrong quantifiers/all rows exclude each k: rejects bound example, which needs different rows for k1 and k2. We need ∀k∃row, not ∃row∀k nor ∀row∀k. A single k missing from some row is insufficient: for genuine f=(X+1)^2(X²+1) degree4, any k1 or2 exclusion does not alone suffice; more simply f=(X²+1)^2 over Q, p3 row [Q,Q] excludes1 but permits2, so false yes if only one missing k.
8. Dropping monic G preservation: a rational factor g scaled by p can reduce to zero; extracting monic integer factors is essential for degrees. Nonmonic F may lose degree; over Z/3, F=3X²+X+1 reduces to linear, invalidates inference even if modular certificate correct.

Additional actual separating repeat fault across compatible rows: F=(X²+X+1)^2 over Z. Mod2 Q², degrees0,2,4. Mod3 X²+X+1=(X−1)^2, so row [X−1 repeated4] degree set0,1,2,3,4. Correct intersection allows degree2, rejects answer.2 (F reducible). If deduplicate places in mod3, degree set becomes0,1 and wrongly excludes2, while mod2 excludes1. This is a concrete false yes under the dedup subset-sum fault while retaining correct product from original row. A second repeat fault on the same F: mistakenly reject two identical Q entries before multiplying, loss of legal repeated factor certificates; yet the bound example's repeated Q row has a legitimate positive result. These are mathematical controls; no source implementation assumed.

Await exact author's statement, no proof read.
