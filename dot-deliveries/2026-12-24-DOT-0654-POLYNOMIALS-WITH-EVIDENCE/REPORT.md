# 0654 · Polynomials with evidence

**PARTIAL (complete bounded author experiment) — 177,155 monic-polynomial census, two certificate families plus explicit factorization, exact candidate E4 checker, and bounded rival. All 40 mathematical certificate offers agree with forecast, all 8 complete degree-2/3 rival runs agree, both independent reader examples agree; kernel arithmetic facts checked. Full source-graph/semantic soundness proof and a complete degree-4/5 rival written in Loom remain open.** This is not a new irreducibility criterion, installed authority or claim that every irreducible polynomial has one of these certificates.

## Exact input and scope

SOURCE: base 9100b7f13a1c826e3015a754669834c2f6ff6947. Every staged card-listed or prior-manifest-bound byte SHA and length verified twice: 698/698, input manifest seven shards. Exact input bytes staged by coordinator from named public commits. No other repository source used. The final last-lines-four series 1-evaluator.patch's reference/ocaml hunks applied to fresh scratch from bound base. Source-locked Linux quickstart verified raw/staged regular sources before building OCaml 4.14.1 reference executable; BUILD-BINDINGS.json records identities. Full series/installed compiler/Windows not run. Reviewed older shelf 12 program and README, not a guessed reimplementation of its mathematics. Freeze.md and forecasts fixed before respective tests. Primary mathematical sources and access date are in PROOF.md.

## 1. Which evidence reaches how far?

SOURCE: examples/12-irreducible-polynomial/README.md specifies primes 2,3,5,7, shifts 0,1, and a modular degree limit of six. Actual program's f_claim includes proof of reducibility by product (claim 0), Eisenstein (claim 1), modular products and degree exclusion (claim 2). The README emphasizes the two irreducibility families, not the already implemented factorization branch.

PROPOSED census: all monic integer polynomials of each nonconstant degree n=1..5, 11 choices for each lower coefficient −5..5. Exclude constant 1 (unit, not an irreducibility question). Use the same prime/shift set. E0 is direct Eisenstein; E includes shift1; M1 one-prime field reduction; M2 one or two distinct primes. Neither is complement of E∪M2, not a reducibility verdict. For n=1 proper-degree set empty (all linear monics irreducible); modular exclusion counts them trivially. No search for further primes/shift classes, general Galois tests, other irreducibility criteria or universal completeness claimed.

| Degree | Total | E0 | E incl shift | M1 | M2 incl one | E∩M2 | Neither |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 11 | 6 | 9 | 11 | 11 | 9 | 0 |
| 2 | 121 | 22 | 44 | 89 | 89 | 43 | 31 |
| 3 | 1,331 | 86 | 211 | 948 | 948 | 179 | 351 |
| 4 | 14,641 | 358 | 864 | 9,244 | 10,306 | 683 | 4,154 |
| 5 | 161,051 | 1,574 | 5,056 | 94,202 | 109,818 | 3,557 | 49,734 |
| **Total** | **177,155** | **2,046** | **6,184** | **104,494** | **121,172** | **4,471** | **54,270** |

SOURCE executed: shift1 adds 4,138 over direct Eisenstein; second prime adds 16,678 over one prime. Disjoint classes: E-only 1,713, M-only 116,701, both 4,471, neither 54,270. Union 122,885 (about 69.4% of the domain) established irreducible by these methods, not the fraction irreducible among all possible integer polynomials. Neither 30.6% contains reducible and potentially irreducible examples. We did not determine complete rational reducibility census.

SOURCE: POLY.py and census.py enumerate residues exactly in each F_p. One algorithm trial-divides by every monic candidate divisor through half degree, recursively obtains complete irreducible factors and sums degrees including repetitions. Independent product-mask construction enumerates all pairs of monic polynomials of complementary degrees and marks the resulting monic product's proper degrees directly. This latter algorithm does not use factorization or division. Exact agreement on every 23,937 monic field polynomial at primes 2,3,5,7 and degrees1..5; census then uses product-degree masks to classify every integer polynomial. Cached only exact residue objects. Degree 1 trivial; degree 2/3 no two-prime improvement since only candidate degree 1. Runtime 10.225s including independent field mask cross-check, 4GiB limit/180s cap, completed. Independent math reader checked domain, degree row and column arithmetic and 23,937 finite residue count; no independent whole census rerun claimed.

## 2. The choice and actual program

PROPOSED: choose only shifted Eisenstein and modular-degree exclusion, exactly as prior shelf, and accept explicit factorization proof for reducible. No adoption of further criteria. Program CHECKER.json is E4 candidate. The 53 existing definitions retained, 50 identical. Only nmul now calls E4 natural mul, q_rem gets remainder from E4 divmod, f_mmul calls direct natural mul then q_rem. The replaced routines stand on natural operands and positive modulus in the supported certificate route; no claim of equality for arbitrary raw graph calls (especially zero divisor/incorrect kinds). Signed operations, linked-list polynomial traversal, shape/monicity, f_claim, finite-field candidate divisor enumeration, product verification and degree exclusion all unchanged. The old shelf's zrow.1(k) represents −k−1, not −k. Supplied typed certificate adapter installs unique pool values by exact content and maps mathematical signed integers into this convention. The public result constructors already distinguish natural 0 (not shown) from answer.0(empty) (verified factorization), answer.1 and answer.2 (irreducibility).

SOURCE: mathematical finder POLY.py builds shifted Eisenstein or complete modular rows by exact monic trial division; optional rational-factor search enumerates possible monic proper factors up to half degree with elementary root/coefficient bound. It stops on 100,000 trials and returns None if it offers no proof. An independent Python checker does not call the finder for judgment: shifted coefficient Horner expansion versus finder binomial shift, finite-field irreducibility via direct product masks versus finder division, and exact integer convolution to check factor product. Finite supported modular degree ≤6; for the card census only ≤5. Bounded one/two-row adapter user domain, not arbitrary raw program graph claim. Thirty mathematical examples yielded 27 correctly verified finder certificates and three unknown irreducibles; this does not prove finder completeness beyond those samples.

## 3. Tests, including true statements with no evidence

SOURCE: frozen TEST-FORECAST.json records 30 distinct polynomials with mathematical justifications: 10 Eisenstein, 10 modular (one uses two rows), 7 exact factors, 3 biquadratic irreducibles (x⁴−10x²+1, x⁴−14x²+9, x⁴−16x²+4). Last three factor modulo every prime; their possible degree2 cannot be excluded by any number of modular rows. In all cases the offered valid complete field rows fail to prove, and the supported Eisenstein choices also fail. Independent page reader and separate math checker agreed, with exact elementary proof in PROOF.md. These polynomials are deliberately not treated as negatives. No need to trust a software algebra solver.

SOURCE: ten wrong/unsuitable mathematical certificates: composite prime; valid prime outside supported set; valid but unsupported shift; a lower coefficient not divisible; constant divisible by p²; incorrect integer product; unit in factorization; field factor reducible; wrong field product; incomplete degree exclusion despite complete field factorization. All are ordinary typed mathematical certificates, not malformed parser probes. Wrong or unsupported evidence means 0, not truth of opposite claim. Python checker 40/40 matches (MATH-TESTS.json). The two independently proposed reader examples accepted separately by actual E4.

SOURCE: candidate native Linux E4 on exact frozen starts, ordinary observer only. All **40/40** completed offers match (20 positive irreducibility, 7 factorization, 3 rightful unknowns, 10 unshown unsuitable proofs). Both reader examples also match. Eight rival runs all complete with correct 0/1 classifications. NATIVE-PLAN.json and READER-PLAN.json bind full encoded starts; generation reproducible from delivered program/adapter and frozen inputs, files not duplicated here. No full wire projection or native operational mutation qualification.

Measured records are hashed in-stream, not stored; every run released shared lock afterward. 48 panel runs streamed 611,924,505 bytes total; largest 58,852,811 bytes. 35s per offer wall cap, 1GiB evaluator address ceiling, 256MB stream safety limit, lock acquisition 180s, native quickstart 1GiB/64MB staging and 180s wrapper. No run cap reached. Public aggregate result/paid/length/digest only in logs/NATIVE-PANEL.jsonl and READER-NATIVE.jsonl, raw records not delivered. No other observer, compiled/native backend equivalence, arbitrary malformed input or installed Windows run claimed.

## 4. Price against complete bounded rival

SOURCE: RIVAL.json reuses same signed integer operations and E4 natural operations, computes |coeff| maximum (including leading 1), adds 1, and scans every integer root from −R to R by Horner evaluation until found. Input degree must be 2 or 3; other degree returns unsupported. This is complete in that domain (PROOF.md), not a complete degree4/5 factor search. The finder has a mathematically bounded proper-factor enumeration beyond that, but those general factors were not benchmarked in Loom. Ratios in table are native reference payments, both logical axes; not finder work, physical performance or full factor enumeration benchmark.

| Polynomial | Checked evidence W,C | Exact root-search W,C | Evidence/rival W,C |
|---|---:|---:|---:|
| x²+2 | 2501,203 | 7328,628 | 0.341,0.323 |
| x²−2 | 2631,213 | 7577,649 | 0.347,0.328 |
| x³+2 | 3036,248 | 9728,836 | 0.312,0.297 |
| x²+x+1 (shifted E) | 7963,733 | 5652,478 | 1.409,1.533 |
| x²+1 (mod3) | 15171,1294 | 5698,480 | 2.663,2.696 |
| x³+x+1 (mod2) | 16441,1428 | 7581,645 | 2.169,2.214 |
| x²−1 (factor) | 6897,589 | 3711,309 | 1.859,1.906 |
| x³−x (factor) | 6920,591 | 5032,427 | 1.375,1.384 |

SOURCE: for historical shelf E3 example x²+2, previous 2897/234 vs candidate E4 2501/203; two-row quartic previous 54074/4657 vs candidate 50108/4321. These historical comparisons are not a controlled same-build before/after pair. User's objective is evidence, not guaranteed speed. INFERENCE: three direct simple Eisenstein cases beat exhaustive root search ~3x on both axes, shifted and modular examples can cost more on small n, factor product likewise can cost more than one easy root. There is no universal price advantage; reuse proof/certificate and scope is more valuable than a claim of uniformly faster arithmetic. Need same-language complete polynomial-division rival degree4/5 for larger claims.

## 5. Mathematical proof and independent review

SOURCE: one-page mathematical proof PROOF.md; primary authors/lecture notes linked and access dates. Kernel Certificate654.lean with Lean4.34.0 core only proves all subset degree lists and bitmask membership exact, common exclusion conditional on classical factor-degree premise, worked pair separations, first nonzero convolution coefficient, minimal-degree monomial factor constants assuming field nonzero residue product, and integer constant product p² contradiction. Declared classical Gauss, field UFD and translation, full residue lifting/factorization correspondence are paper citations/reasoning, not Lean Q[x] formalization. All final audits allowed axioms only, no sorry; intermediate R0/R2 failures superseded and bound as development evidence, not proof. No whole universal source-to-graph or evaluator theorem asserted.

SOURCE: independent reader/READER.md read only first one-screen page, predicted modular example x²+x+2 mod3 and factorization x²+3x+2; actual 15522/1326 and 6655/578 exact results correct. Reader also identified exact {2} degree intersection in exercise and noted precise encoding/primes needed; final PAGE.md adds representation, modular set and standing limits without changing mathematical claim. Separate independent math-checker reader/INDEPENDENT-MATH.md checked all 30+10 forecasts without author outputs, explicit Q irreducibility and all-prime obstruction, and aggregate totals. No independent native run/full proof-source review.

NOT RUN: full rational irreducibility census, further prime/shift search, native exhaustive degree4/5 rival, all observer/wire/native compiler and full language proofs, installed/Windows build, independently qualified source. All cited results typed mathematical evidence only.
