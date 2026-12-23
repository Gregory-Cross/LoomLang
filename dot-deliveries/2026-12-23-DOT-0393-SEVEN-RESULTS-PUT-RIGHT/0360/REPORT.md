# 0360 corrected edition (0393 author rework)

**PARTIAL — corrected text and program-retaining graph replay.**
All 287 old model cases agree exactly on value and metered W/C/E; all 34
new healthy model cases agree on the expected positive tag or nonpositive
result. No mathematical criterion changed. Old generator and exact peer
92-guard campaign not reproduced (source/helpers outside current bound set).
Native reference replay: 275 exact completions (242 old, 33 added), 1 stream cap (added control), 45 planned rows not logged because the 600s campaign cap was reached. No independent approval.

## Review answered (SOURCE / INFERENCE)

Read peer REVIEW before corrections.patch; no disagreement with the four
findings. All 52 0360-related input files verified against card intake full
commits/SHA-256/size, including 3 peer files and original output manifest.
The outer 0393 stage contains exact original graph PROGRAM.json, digest
09417dde5911e531cfbde847a21b23b384a7ae80a183b5ef9d40865ca63ff7be
(the document including pool and context; the report's older graph hash
names a different export). No new implementation edits. Main PAGE.md
now uses G rather than F; MATHEMATICS.md notes F alone mod 7 suffices.
The discriminant proof is valid because an irreducible reduction over
a finite field must be separable: if an odd p divides 183, discriminant
zero rules it out already; otherwise δ=±183 in F_p is nonzero and fixed,
contradicting the sign change under an odd four-cycle. p=2 factors.
Independent exact arithmetic (Bareiss determinant + existing checked
field arithmetic) confirms 33489 and F mod7 irreducibility, and that the
four supported prime/shift routes provide no Eisenstein for G.

The incomplete case Q=x⁴−x²+1 is irreducible over Q: by Gauss, a monic
factor would have integer coefficients, no linear root ±1, and any pair
of monic quadratics would have equal constant terms e=±1 and opposite
x coefficients ±a, so 2e−a²=−1, impossible (a²=3 or −1). For each p=2,3,5,7,
the computed two irreducible quadratic factors have subset degrees {0,2,4},
so intersecting these cannot exclude degree 2; neither shift 0 nor 1
passes Eisenstein with the supported primes. R1-MATH-CONTROLS.json
records exact factors. No promise that arbitrary irreducibles can be
certified; the absence of an admissible certificate proves no opposite
conclusion.

PRICE.md includes every supplied natural width, particularly prime and
shift, in B. Former B gave H=28, W bound 900 per event for F=x with p=2^999;
equal/different-width E3 comparison costs 1050 for width p=1000 and 2=2
(p-coordinate width 11: 1000+2+4+44=1050), so the old per-event argument
was false. New statement covers the omitted widths. The exponential
overall sufficient-grant bound remains conditional on helper invariants,
intentionally enormous, unusable as a practical grant estimate. Not a
fresh universal verification.

## Reworked model and guard coverage

Frozen q300 interpreter and panel runner, independent of original 0342
unbound generator, read only exact supplied graph and input banks; safe
AST literal subset reconstructs 34 additional inputs. Replayed 287/287
old cases and 34/34 new: 321/321 expected results (old W,C,E also all exact).
R1-MODEL-REPLAY.jsonl and R1-NATIVE-PLAN.sha256 retain all. Own derived
population 107 order case analyses with two literal-zero arms and one
potentially nonzero arm; force that arm (in model after subject
evaluation). Not the peer's 92 individual true-substitution sites, which
are not all given. 104 reached nonhealthy-arm mutation tests, 33 guards
killed by old bank, 47 by new; 27 new-only, union 60/107; 47 unwitnessed,
5 individual wall-time cap attempts. Classify old 33 witnesses: 26 nonpositive-to-positive and 7 positive-to-nonpositive. New 47: 37 nonpositive-to-positive, 5 positive-to-nonpositive, 5 distinct nonpositive outcomes. A positive from previously rejected evidence does not automatically mean the proposition is false; the three concrete counterexamples below do. Cap not a kill, unwitnessed not proved
redundant. The complete guard list, all witnesses and capped records
are in R1-GUARD-LIST.json and R1-ADDED-MUTATIONS.json.

Explicitly all three peer-identified dangerous losses have witnesses
in our defined mutation population: second factor constant (f_claim
s21 among witnesses) yields answer.0 from original zero; unreduced
mod coefficient (f_resvalid s18) yields answer.2 from zero; padded
modular factor (f_irred s39) yields answer.2 from zero. Each is a model
false acceptance, not proof a real OCaml/native mutant has executed.
Original peer confirmed changed graph native cases, attributed as history.
No claim of equivalence of this model's mutation operator and peer's.

Original 12 positive + 225 wrong + 50 supplemental wrong cases are
exact model replay, not previously-known accepted implementation. Exact
old frontier and actual reader script runs not rerun (NOT RUN).
Old panel figures, native output limits and historical independent
reader remain below and in REPORT-R0.md, not new evidence.

## Reference executable replay on Linux by Dot (new)

321 healthy model-agreement starts sealed before the run. Native here is
the regular OCaml reference executable (not a newly compiled Loom target),
with all 19 verified source locks and binary hash in replay-tools/
NATIVE-BINDINGS.json. Per-child cap 1GiB/128MiB/4.8s, shared lock per child,
overall frozen campaign 600s; campaign exit124. At completion, recorded
276 rows (242 old exact, 33 added exact, 1 added stream capture cap).
All 275 completed rows agree exactly on result and W,C,E. The 34 added
native inputs were all attempted. The single F-mod7 control
one-prime-multi hit 134217728-byte cap (SIGXFSZ, exit -25; incomplete,
no accepted result). Its model succeeded; peer's independent earlier
actual result is historical. Main corrected G input two-prime-genuine
returns answer.2, W54074 C4657 E11716, exit0 empty stderr, 53403123
stdout bytes, exact with model and peer. Native 45 other old plan keys
are unlogged (listed in R1-NATIVE-SUMMARY.json, first might have been
in-flight at campaign timeout); treat as NOT RUN for this rework,
not assumed to pass. No truncated JSONL summary line. Did not extend
time, retry cap, run changed native programs or claim actual old frontier
replay. Original 241 historical native exact completions are separate,
not added to these counts.

Peer three-file postimages independently applied on fresh prior-text
copies, byte-identical to delivered PAGE, MATHEMATICS and PRICE. Small
initial inspection then frozen capped rerun exit0; R1-PATCH-CHECK-1GiB.json.
Current exact hashes are bound in folder output manifest. Prior drafts
and original manifest remain separately and cannot be mistaken for
updated hash claims.

## Earlier 0360 historical evidence (not new runs)
# Verdict: PARTIAL — all requested twelve and 225 original wrong cases completed natively; supported method/large frontier limits remain
SOURCE: Coordinator staged 164 public inputs at exact full commits and manifest leaf identities; all SHA-256 and byte counts independently rechecked (INPUT-BINDINGS, INPUT-CHECK). No other source read. Native runs on Linux by Dot with regular evaluator built by coordinator at pinned 3208040f034c5e68302cc7f29de4a9c4fd25dd5a, SHA c2712bb7b6997cb68345c4a4b0e1208b360543e348b70e640f46e50d9c57ffad. Not accepted/installed execution. Serial shared lock, per-child 1GiB/5s, first file cap8MB then separately frozen 64MiB exact replay; no third cap; independent reader used its predeclared 128MiB/1GiB/5s.

## Certificate mathematics and scope
PROPOSED checked positive answers: exact nonconstant monic integer factors (answer.0), Eisenstein with prime2/3/5/7 on F or checked shift F(x+1) (answer.1), modular degree exclusion with full checked finite-field factors from the same prime set (answer.2). Only monic nonconstant integer F, conclusion over Q via Gauss, not R/C; modular target degree≤6. Membership in the finite list is a genuine prime check with tiny mathematical proof, not an arbitrary-prime test. Every modular factor checked by exhaustively enumerating monic potential divisors ≤half degree and exact Horner remainder; full product reduced to exact input polynomial before degree subset intersection. No search oracle trusted. Refusal and resource stop are not proofs of opposite claim. Completeness is false in general even for irreducible F; this is an educational checker.

Proofs in MATHEMATICS (one-page argument) and PROOF-CHECKER (resolved graph obligations). Φ8=x⁴+1 modulo2 repeated, odd p all roots in F_(p²) because p²≡1 mod8, so no irreducible mod prime. Degree2 remains allowed under every unshifted prime, so even degree-intersection method cannot certify it. Shift x+1 gives Eisenstein2. Historical panel F=1+5x²+3x³+x⁴: mod2 degrees1,3 and mod3 degrees2,2, exact products verified, no common small degree. The same F is irreducible modulo 7, so the two primes suffice but are NOT necessary. Corrected main example G=1−7x²+3x³+x⁴ has the same products modulo 2 and 3; square discriminant 33489=183² proves no odd prime reduction can be irreducible. See MATHEMATICS.md and new R1-MATH-CONTROLS.json.

## Exact checker and panel
SOURCE: graph.py constructs actual E3 PROGRAM.json using bound 0342 exact arithmetic helper source. All positive tags observed in actual outputs. Original model 237/237 predicted conclusions (12 positive, 225 wrong in 9 classes); separate arithmetic oracle mathcheck independently computes integer products, Eisenstein test, finite-field monic division and degree sets. Fifty additional known-reducible targets x²−a², a=1..25, false Eisenstein and false irreducibility mod2; all 50 refused by arithmetic and exact model (integer factors recorded). These are 275 wrong-certificate cases total, not all actual initially. Input shapes and canonical leading term validated. Wrong classes include product mismatch, constant factor, nonmonic input, composite prime, nondivisibility, constant square divisor, reducible reduced factor, wrong product, common degree. Explicitly proved integer factors x−a, x+a for extra wrong claims. No arbitrary polynomial solver.

SOURCE first native21: 10 exact completions, 11 at 8MB output cap SIGXFSZ (do not count as passes). Separately frozen 64MiB pass of those same 11: all11 complete exact charged W,C,E and result. Hence all12 positive and all9 wrong representative actual exact, no original cap erased. 54 further native wrong sample and all 162 remaining original wrong cases completed exact. Final 225/225 original wrong actual, plus four known-factorable supplemental wrong cases actual =229 complete wrong runs. All 12 positive actual complete. Of 275 total model wrong cases, 46 extra known-factorable cases remain model-only, IDs listed. No unrun original wrong ID, no repeated cap or timeout; initial 11 caps retained separately. TABLE gives twelve costs from model, exact completed native status by pass. The panel includes two actual factorizations, three cyclotomic examples Φ3/Φ4/Φ6 by reduction, Φ5, Φ8 shifted and Φ9 shifted, and the combined degree proof. Twelve cases chosen by rules; no claim of novelty.

## Price proof and large family
PRICE.md proves conservative degree-and-digits bound on well-shaped certificates, explicitly includes number of modular rows and supplied degree because unconstrained irrelevant long cert cannot have work bounded by F alone. Fixed factor family F=x(x+2^(b−1)) has exact model width frontier b416392 W9,999,986 C833,319 E1335, next W10,000,010: 10M W only in this family. Model monotonicity by stable branch and width tariff argument; native huge-bit frontier NOT RUN. Not an absolute largest polynomial over all strategies or physical throughput. Twelve native runs use exact prices; output-record cap distinct from W and C.

## Independent reader
SOURCE: Independent root hand review froze x²+2, x²−1 false hypotheses, Φ8 all-prime failure and shifted Eisenstein proof before checker, then verified multi-prime example by field arithmetic. Eight actual cases on exact graph SHA99f9890942425901e81aef35d1e163bf693e452d920ee857102585347f3634af: 8/8 expected tags/refusal, exit0 empty stderr, paid W,C exact (reader log). Includes false unreduced Φ8 mod3, x²−1 false Eisenstein and mod3, positive factor, positive shifted Φ8, mod2 irreducible quadratic, combined two-prime example. Preserve reader cases, frozen hand proof, exact starts and log; maximum actual output 53,630,354 bytes. This is private independent hand/actual case evidence, not outside/human or whole checker review. PAGE is 38 lines aimed at first-year algebra.

NOT RUN: arbitrary-prime/degree modular algorithm, nonmonic inputs as admissible polynomials, general irreducibility/factor search, large-bit native frontier, accepted/installed reference or external human evaluation. Every incomplete native run or unattempted ID is reported separately.
