# 0580 — Polynomials modulo a prime: why the factor degrees decide

**SEALED for the requested conditional theorem; author Lean proof, independent statement reader PASS.** The least finite-field theorem is proved in actual formal coefficient polynomials for **every prime p**, not just the four primes the checker accepts. Exact source's arbitrary-input answer.2 theorem has its finite-field bridge discharged. It excludes genuine rational reducibility **under the one explicitly named Gauss/smaller-monic-factor transfer premise from 0579**, as requested. It does not import/discharge that external rational premise in this card, and does not claim an unconditional rational theorem by attaching any meaning to an arbitrary predicate. Lean4.34 core, no sorry, 26 audited key declarations, standard axioms only. Eight fault counterexamples checked, including two repeated-position controls and the reader's stronger false-yes example. No native/reference evaluator run or installation/gate qualification.

## 1. Least theorem and why full uniqueness is not required

INFERENCE, now kernel-checked: PolyMath.factor_degrees_mod_prime in PureTheorem.lean. Let F be a monic polynomial over prime field F_p, and let actual supplied list A_1,...,A_r of monic irreducible factors multiply to F (formal coefficients, modulo p), where repeated copies are separate list positions. If G is any monic divisor of F, degree of G is the sum of degrees of some subset of these positions. Includes constant unit and all-factor cases. Source irreducible certificate factors have positive degree; our mathematical proof uses explicit irreducible definition (nonzero, nonunit).

Write F=GH with H monic, since F and G monic. If list empty, F=1, so deg G + deg H=0 and choose no positions. Otherwise A_1 divides GH. By Euclid's lemma it divides G or H. If G=A_1 G', cancel A_1 from both products to get A_2⋯A_r=G'H; recurse, then include position 1 in chosen sum. If H=A_1 H', cancel to get A_2⋯A_r=GH'; recurse and omit position 1. Every step consumes exactly one occurrence, even if two polynomials equal. Degree additivity and monic quotient/cancellation suffice. We do not factor G or use universal UFD uniqueness.

Kernel proof: SubsetDegrees.degree_of_divisor on a MonicDomain; actual canonical polynomial instance domain hp fully discharged in Concrete.lean. PureTheorem.factor_degrees_mod_prime has no unproved field or UFD premises: p prime, actual coefficient product, monicity, actual irreducibility and divisibility are mathematical hypotheses. Imports no Loom meaning/evaluator definitions (preserved 0573 mathematical coefficient modules themselves import only Init). Exact statement with Chosen sums and actual degQ in PureTheorem.lean.

## 2. Proving the field and Euclid's lemma

SOURCE: exact bound 0573 PolyMath.lean/PolyConverse.lean: low-first natural lists, formal coefficientwise congruence (not identities at finite field points), monic Horner remainder relation and zero remainder iff factor, high-coefficient monic cancellation. They work at positive modulus, no prime premise for division by a monic polynomial. Next new proofs are not assumed by that result.

PrimeInverse.lean: define Prime p by p>1 and every natural divisor of p equal to 1 or p. Integer Bezout follows by recursion on Euclidean algorithm a,b↦b%a,a. For nonzero residue a<p the positive gcd(a,p) divides p and a, so it must be 1. Reduce integer coefficient of a from Bezout modulo p, obtaining inverse u<p with au=1 modulo p. Multiplying putative zero residue product ab by u proves b=0, so two nonzero residues have nonzero product. This is actual prime premise, not axiom or lookup. Join.primeList_prime separately establishes each source-accepted 2,3,5,7 satisfies generic Prime definition.

Algebra.lean and Subtraction.lean: formal coefficient convolution commutative, associative, distributive, both-argument congruence, scalar laws and inverse/subtraction on residues. Leading coefficient of nonzero product equals product of two leading coefficients; higher coefficients vanish. Because p prime this leading product nonzero, degree additive. Multiplication by monic factor: leading residue 1 preserves degree even at composite p>1; monic cancellation uses 0573 high-coefficient injectivity, does not require primality.

Normalize.lean: choose canonical representative by reducing all coefficient residues and deleting only trailing high zeros, preserve every formal coefficient, prove normal congruence, equality iff congruence, idempotence, and nonempty canonical last coefficient nonzero. Canonical.lean packages actual finite canonical lists as subtype; operations normalize ordinary list coefficient operations. Degree is length−1 on nonzero normalized list. For every nonzero divisor, use inverse of leading residue to make monic. For positive degree apply bound 0573 Horner decomposition, absorb normalizing scalar into quotient, and remainder length/normalization proves strict degree decrease or remainder zero. Nonzero constant case divides with remainder zero by inverse. Concrete.lean discharges every Euclid structure operation law and division premise; monic domain fields also discharged. Independent author produced alternate direct-list Division.lean and irreducibility bridge IrredList.lean, both kernel-checked; supplemental, not needed for final canonical chain.

EuclidPrime.lean gives economical alternative to ordinary written Bezout for polynomials. By Euclidean recursion obtain d dividing a and b, with scaled common-divisor property: for any s,t, if t divides sa and sb, then t divides sd. If b=0 use d=a. In a=bq+r, common divisors of sa and sb divide sr by subtraction; recurse on b,r, whose degree decreases unless r=0. This proves property and ordinary divisibility of d into both arguments. Set a=p_irr (irreducible polynomial), b=x, suppose p_irr divides xy. Write p_irr=dq. Irreducibility implies d unit or q unit. If q unit, p_irr divides d and hence x. If d unit, from scaled property with s=y and t=p_irr, p_irr divides yd, hence y by multiplying by d inverse. Therefore irreducible divides product only by dividing one part. Concrete prime_divides_product instantiates this lemma for genuine finite coefficient-polynomials, using actual normalization, subtraction, multiplication and Euclidean division.

## 3. Source helper acceptance: arbitrary values, not assumed certificates

SOURCE: exact 0573 Generated.program, 53 checked body equations; bound 0573 source files and prior proof modules. New source-author/Acceptance.lean and RawAcceptance.lean, kernel PASS.

| Helper | Exact implications of returning accepted natural 1 |
|---|---|
| f_irred | actual natural modulus and canonical residue list length≥2, last coefficient1, every coefficient <p, no reduced monic divisor of positive degree≤half. Prime not assumed at this helper. |
| f_factorsok | exact linked list of supplied factor positions, each passes IrGuard with actual natural modulus. Empty list can pass even with malformed modulus. |
| f_rowok | exact row pair [allowed prime, factor list], nonempty factors, each IrGuard. For arbitrary raw f, actual f_res terminates and its result passes actual f_nlist_eq against exact factor-product residues. Typed f gives exact full residue coefficient list equality. Raw f_nlist_eq may ignore surplus fields; not shape validation. |
| f_rowsok | exact linked row list, every RawRowGood; typed source f gives every RowGood. |
| f_mod | actual f_len returns n<8, nonempty exact row list and RawRowGood, excludes every j≥1 with 2j≤n−1. Typed canonical f gives n=actual length/full RowGood. |

These acceptance implications for any Value supplied to each helper are not a complete recognizer or theorem of termination for every malformed direct helper call. For actual entry, arbitrary successful Runs returning answer.2 extract exact submitted canonical integer list, degree 1..6, nonempty actual row list, allowed prime, nonempty exact factors, IrGuard for each, exact product residue list equality, and positional exclusion. No typed valid input/adequate grant/no external interruption assumed.

INFERENCE proved: Concrete.monic_irred_of_noSmall translates IrGuard to actual irreducibility over F_p. If nonzero product had two nonunits, each factor has positive degree (nonzero degree-zero element inverse). Choose smaller factor, degree≤half. Normalize it to monic by multiplying inverse leading residue, absorb inverse scale in other factor, obtain reduced monic divisor of forbidden positive degree. Contradicts IrGuard. Nonconstant monic f itself nonzero and nonunit by additive degrees. No uniqueness/factorization completeness hidden in enumeration.

## 4. Transfer and final answer.2 theorem

SOURCE + INFERENCE kernel-checked: Acceptance.imod_monic preserves length and leading 1 of monic integer list under reduction; imod_mul actual coefficientwise compatibility with integer convolution; imod_factorProd and row_product_congruent connect exact accepted RowGood residue equality to product of listed modular factors. Join.rowDegree_proved completely discharges RowDivisorDegree: for actual monic integer polynomial and monic positive-degree integer factors g,h with exact as=mulP g h and any RowGood, allowDegree row.2 (g.length−1)=true. It uses concrete monic subset property, every factor place mapped separately to degree; bound 0573 allow_iff identifies exact positional sums with source f_subset semantics.

If integer polynomial has proper monic positive-degree factorization, smaller factor gives k≥1 with 2k≤deg F. Every accepted row then allows k, contrary to extracted f_mod exclusion.

**The one remaining named rational premise** (from 0579, not imported or claimed independently discharged in this card): for genuine rational-factor-existence predicate QReducible, monic integer polynomial of length≥2 satisfying QReducible has product as=mulP g h of two monic integer lists of length≥2 with 2(g.length−1)≤as.length−1 (Gauss and choose smaller factor).

Final theorem in Join.lean:
LoomE3.Poly12.answerTwo_sound (QReducible : List Int→Prop) (G : RationalTransfer QReducible), for arbitrary x σ k o, Runs program σ x k o and o.result=.returned (ans 2), implies ∃ as rs, x=.tuple [pl as,.case claim/3 tag2 (rl rs)] ∧ 2≤as.length ∧ as.getLastD 0=1 ∧ ¬QReducible as.

The as/rs are actual submitted encoding, not existentially substituted polynomial. RowDivisorDegree no longer premise. Abstract QReducible predicate meaningful for genuine rational factorization only when instantiated with exact rational-factor definition and corresponding transfer theorem. Choosing False gives vacuous schema, not rational irreducibility. RATIONAL INSTANTIATION NOT RUN in this card; one intentionally explicit external mathematical premise. Independent reader noted limitation, no other hollow premise. No result for answer.1 or failed/rejected certificates, no completeness claim.

## 5. Eight exact faults and independent hand check

Faults.lean kernel exit0, eight weakenings with exact counterexamples. Mathematical/statement and actual source-subset controls, not eight physical interpreter mutations.

1. Composite p=4 admits 2·2=0 for nonzero residues; 2 has no inverse.
2. Remove monicity: integer [1,2] drops from degree1 to constant modulo2.
3. Replace formal coefficient equality with point equality: X²+X vanishes at every element of F2 but not zero as formal polynomial.
4. Permit reducible alleged factor: [1,0,1] modulo2 is [1,1]² but one-place degree2 list excludes degree1; actual divisor exists.
5. F2 row [(X+1),(X+1),(X³+X+1)] allows degree2 using two written linear factors; dedup rejects it. Exact f_subset source-value 1 vs 0.
6. F3 row [(X−1),(X−1),(X³−X+1)] similarly needs two distinct places for degree2. Exact f_subset 1 vs 0.
7. Omit row-product equality: false row [X²+X+1] modulo2 excludes degree1 but is not product X²+1.
8. Change 2k≤n to strict <: n2 halves k1 missed, even when two linear factors allow it. Exact exclusion recursion false for that case.

Independent reader with no author proof first derived 22 small p2/p3 degree≤4 controls, before seeing frozen statement; all agreed, including repeated factors. See reader-standalone.md and frozen-review.md. Stronger ReaderControl.lean kernel-checked: integer (X²+X+1)²; modulo2 two copies of irreducible quadratic, modulo3 four copies X−1. Correct rows share degree2; collapsed duplicates falsely exclude k1 and k2. Actual f_allallow source value 1 vs 0, exact exclusion function false vs true. Counterexample concerns mutated degree bookkeeping after original row checks, not a claim exact checker accepts collapsed wrong product. Final statement reader PASS (final-review.md), not independent proof execution.

## 6. Reproduction and provenance

All 563 explicit public input records verified before use and at seal. Sources from exact staged public card base/cloud patch and earlier Dot manifests, no PC or unlisted source. Bound 0573 constructor program fragments rejoined and matched prior source; 29 exact same source bytes for compiled prior modules, 12 prior E3 core olean hashes and exact Meaning/Reading source+cache hashes matched. New modules kernel-checked using immutable prior caches; no full unrelated patch installation/build. PREVIOUS-CACHE.log, source-author/SOURCE-CACHE.tsv, algebra-author/CACHE-SOURCES.tsv.

Lean 4.34.0, core only, no Mathlib; one shared build lock, author processes 8 GiB virtual limit (-j1 -s65536, 150/180s timeout); algebra contributor 4 GiB, 120s, -j1 -s8192. No successful proof reached cap; peak RSS not measured. All final proof attempts exit0, earlier diagnostic failures retained not counted. Final AUDIT.log prints 26 key declarations with standard axioms only; no accepted sorryAx, no native_decide. Actual Lean proof on Linux by Dot, not native/evaluator or installation evidence. Exact commands in COMMANDS.md. No existing repository or external files edited.
