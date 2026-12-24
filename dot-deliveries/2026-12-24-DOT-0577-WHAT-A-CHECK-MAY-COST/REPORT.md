# 0577 — What a checker may cost

**PARTIAL — author evidence.** A source-derived hand proof bounds both allowances for *every finite admitted content input* of exact edition-4 program08, including wrong certificates and malformed shapes. The core arithmetic, pair-composition and actual E4 multiplication/division quote inequalities are kernel-checked in Lean4.34 with standard axioms only. Full Lean operational theorem joining exact program's Runs to global count bound is **NOT RUN**. Exact 06/07 formulas follow old tariffs and control paths; E3 07 has earlier bound full kernel theorem, E4 whole-run migration not attempted. All actual tests completed; no adequate-grant failure. Physical resource, compiler, Windows, installation, and independent whole-proof review remain outside this result.

**Main observed result:** a wrong certificate can cost more than a right one of the *same five-component size*. On the separately frozen late-rejection panel, wrong n=55 cost 12,220 W / 867 C versus right fresh-63 at 9,725 W / 667 C, size (6,0,2,2,3) for both. That is 25.66% more work and 29.99% more construction. No orders-of-magnitude wrong/right excess was observed. A guarantee based on right examples alone would not suffice.

## 1. Measure and exact small formulas

SOURCE: E3-b and E4-b; exact source paths bound in EXACT-06-07.md and PROOF.md. Use binary widths including zero=1, maximum natural and tuple-arity width D≥3, and count potential prime leaves L, internal pcert.1 I, factor rows R, plus route r=0/1/2. Counting repeated field occurrences rather than unique physical values prevents shared-value undercount. Root shape rather than certificate arithmetic selects route. Count even malformed internal nodes and rows and any potential 4-field row child.

For 06 natural pair (n,q), W=15+AddW(q,q)+CompareW(2q,n); C=bits(2q)+2. For 07 natural pair (m,n), W=16+CompareW(m,n)+tail; C=2+tail construction; tail equals (1,0) at equality, (2,0)+Sub(m,n) if m>n, (0,0) otherwise. Exact malformed-content formulas, including outside-choice none in 06 and paid unmatched minus call in 07, in EXACT-06-07.md. Both use unchanged E4 old rows. Primary measured 06/07 exact paid totals matched in both editions; 07 actual data used reconstructed constructor-equivalent semantic graph from earlier bound proof, not historical raw JSON bytes.

## 2. Edition 4 program08 allowance

INFERENCE (hand proof). Calculate **B_r(D)+L·L0(D)+I·I0(D)+R·R0(D)**, pairwise work/construction. Table for common widths and formulas for arbitrary D are in USER-PAGE.md and bound.py; exact local path counts and derivation in PROOF.md and STATIC-COUNTS.json. At D=3: B0=102/7, B1=551/34, B2=142/12, L0=161/11, I0=2272/161, R0=3111/209. Formula is polynomial in widths and potential tree counts, not in numeric value of an exponent or multiplicity. Static path vectors reproduce all nine bound source bodies; malformed/wrong-kind guards only shorten paid paths. Every recursive child is a proper structural subtree; row index rises; capped product grows by at least factor two; power exponent halves. Thus each potential visit is bounded, even if a certificate fails late.

Kernel: Bounds.lean final exit0 proves general composition, call, loop, growth cap, halving and funded division arithmetic; PriceBridge.lean exit0 connects exact E4 mulQuote/divmodQuote to both price upper coordinates. No sorry, standard axioms only; prior failed tactic attempts retained. See BOUNDS-R2.log and PRICE-R0.log. Faults.lean proves six concrete counterexamples to weakened statements: removing call fee, terminal visit, strict halving precondition, positive-q growth premise, subtracting one from max funded division schedule, and omitting tuple arity width. Fault controls are statement/quote counterexamples, not a claim that all six alterations defeat the loose aggregate B_r.

NOT RUN: whole operational trace/count theorem in Lean; hand application is explicit and reproducible but not independently machine-checked. No source installation or compiler gate changed.

## 3. Tightness — actual Linux evaluator

SOURCE: measurement/REPORT.md; all 799 staged public SHA-256 inputs checked, source-matched prior Linux OCaml4.14.1 executable reused, full E4 stage checked. 604/604 primary offers (302 instance-edition pairs), 200 distinct fresh contents and 12 shelf/model examples; 16/16 supplemental late offers; six page-only reader offers. Both observers agreed on paid totals. Full ratios split by small plain-text JSONL shards. All formula checks passed, no caps/timeout/refusals for adequate grants. No raw private-event records delivered.

|08 E4 cohort|distinct|W bound/paid min, median, max|C min, median, max|
|---|---:|---|---|
|right|40|2.10, 3.38, 4.52|2.17, 3.56, 4.80|
|wrong exponent|40|5.54, 9.48, 18.24|5.77, 10.10, 19.02|
|malformed|40|1.72, 3.77, 33.09|1.83, 3.30, 34.45|
|shelf|2|2.49, 9.98, 17.46|2.55, 9.29, 16.03|

Shelf n7 right bound 14301/978, actual 5734/383; wrong same-size actual 819/61. The early wrong panel was cheaper than right; late wrong n55 reverses that, showing a size-only envelope must cover expensive rejection, not just positives. Most loss comes from pessimistic D at every site, maximum branch count per coordinate, two modular multiplies per exponent bit rather than popcount, D full cap attempts rather than early rejection, and hypothetical malformed child visits. 2–5x on measured correct answers is useful, 33–34x on malformed is still large. No observed ratio reached 100; no universal tightness promise. For arbitrary huge irrelevant malformed payloads the formula can be arbitrarily loose. PROPOSED next step: shape-and-per-node-width envelope and separate proof of local prefix bounds, without assuming arithmetic validity or running the checker to choose the grant.

## 4. Page-only independent reader

SOURCE: READER.md freeze. Three hand grants: prime n5 5646/388, composite n21 687/42, wrong n65537 111226/6870. Actual paid respectively 2673/177, 446/31, 7850/531; all six observer offers sufficient and correct result tags independently checked. Reader highlighted omission of exact outer wrong-arity rule and executable schema; final USER-PAGE.md explicitly assigns wrong outer arity to check2 and clarifies tag/count and malformed composite payload. Original page preserved as measurement/USER-PAGE-R1.md; revised arithmetic unchanged. Page is a hand allowance guide, not full JSON interchange instructions. Reader did not independently review full proof.

## 5. Source and execution

See INPUT_BINDINGS.json and shards for 799 verified public paths from card base, named cloud branches, and earlier Dot delivery manifests. Source fetched by queue coordinator into immutable staged public files; no owner PC or unlisted repository source. Source-derived E4 graph from exact 0572 constructor term; byte identity of 23,029-byte semantic constructor stream independently reproduced by measurement worker. 53/53 prior E4 stage source hashes and 14/14 E3 cache checks reproduced for PriceBridge; exact E4 module cache reused, no new full compiler build. Lean4.34 core only; 8 GiB virtual process limit for Lean due core cache requirements, timeout120s, single shared lock; actual OCaml measurement 4 GiB/12s per start/120s batch. All cap failures would be reported NOT RUN/incomplete, none reached in final panel. Exact commands and evidence under measurement and COMMANDS.md. No branch/main modifications apart from designated delivery by coordinator.
