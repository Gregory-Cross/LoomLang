# PARTIAL — both exact planarity certificates work; primary panel complete, native large scales capped

**Verdict.** E3 R1 checker proves either a planar embedding or a K5/K3,3 subdivision, with soundness, completeness under the named classical theorem, and explicit price bounds. All310 frozen primary starts matched actual Linux result, W,C and paid event count, including the ten headliners and all292 invalid starts (160 mathematically false claims). Exact logical ten-million-work maximum for edgeless graphs: n235. Largest *measured* affordable fixed-certificate path n1672 and cycle n1701, each adjacent and larger sampled sizes over budget; a later review ran every path 1..12788 and cycle 3..12787 under the same budget, so with the ceilings of PRICE-PROOF.md both are the maxima of these fixed families. Nine of 15 actual scale runs, including all three nominal work frontiers, reached the stream cap. These are **incomplete**, not passes. Windows/installed execution and external review NOT RUN.

## Evidence, mathematics, checker
SOURCE · 178 named public blob inputs (EDITION.md at 3208040f034c5e68302cc7f29de4a9c4fd25dd5a, bound 0302 and 0348 payloads) staged by coordinator from public Git at exact commits, independently checked by author for every SHA-256 and byte count before use, again at seal. INPUT_BINDINGS.json lists exact paths/commits/hashes. No other repository source files read. The E3 AST utilities, tariff model and capture idiom are direct adaptations of bound 0348; graph proof/witness structure and generator independently authored.

SOURCE · Edmonds 1960 thesis Theorem2 (actual original PDF opened), Makarychev 1997 *A Short Proof of Kuratowski's Graph Planarity Criterion* pp129–131 (actual original article opened), and Erickson author's surface classification Corollary6.4/Theorem6.5 (opened), all accessed 2026-12-23. Kuratowski 1930 original bibliographic source opened but its PDF inaccessible; no invented original quote. Exact URLs in PROOFS.md and SOURCES.md. No new theorem claimed.

INFERENCE · PROOFS.md gives explicit disk-band-face capping proof of the planar certificate. Verify each edge's two darts (different even for loop), cyclic outgoing order, exact inverse position metadata plus every rotation and face position, face successor sigma(alpha(d)), and per-component forest with decreasing depth. No supplied count trusted. Each nonempty face walk is exactly one orbit; every dart occurs exactly once. Euler characteristic for each connected part is V−E+F=2, giving sphere by the classical orientable-surface classification. An isolated vertex has one implicit face, no orbit; empty graph vacuous. A bridge may use the same face twice. Parallel edges have distinct IDs, loops separate ends; mixed component drawing succeeds iff each part succeeds. No global outer-face shortcut and no planar decision from failed proposed rotation. 
Nonplanar fixed pairs require every path's exact vertex and edge-ID sequence and complete inverse owner map. Internal vertices cannot repeat or touch a branch, and all required branch pairs are distinct. Hence a genuine subdivision subgraph; K5/K33 Euler edge inequalities prove impossibility of planar drawing without Kuratowski's hard direction. Kuratowski is used only for the existence/completeness of either forbidden subdivision in a nonplanar simple graph. For multigraph simplify loops/parallel duplicates; a simple planar embedding permits restoring them locally, so every nonplanar multigraph still has a witness. Disconnected case follows componentwise. Whole graph checked before either branch, including unused edge rows.

PROPOSED · checker.py generates PROGRAM.json; only planar.0(empty) / planar.1(empty) / planar.2(empty) accept (plane embedding / K5 witness / K33 witness). False or structural none refuses supplied claim, budget stop unknown. No search/drawing inside checker. Exact tuple arities, scalar bounds and index relations checked. R0 generated after two preserved syntax delimiter repairs, then actual independent reader got seven exit2 B14 "analysis as a live primitive operand" refusals, zero conclusions. Narrow R1 fix: replace inline next-index case analysis passed to get by ordinary helper nextIndex; same mathematics and reader cases. Static live operand analysis scan empty. R0 exact source/graph, input docs/logs and frozen repair preserved; R1 reader rerun all seven correct. R1 source checker.py SHA88b6b563a5e9b5d75ee943f9ce364a58caf24cb04f418509043643a7cd7bd531 / PROGRAM.json SHA0404ac714a0e66eb3efac1cf908f324bb02a5eb564e30b2a219f43e7fe4486b2. No R1 tuning after checks.

## Primary graph and certificate panel — run on Linux by Dot

SOURCE · Bound restored regular evaluator SHA c2712bb7b6997cb68345c4a4b0e1208b360543e348b70e640f46e50d9c57ffad checked; exact 0302 Linux source build with OCaml4.14.1/GMP6.3.0 portable C/Zarith1.13/m4 1.4.19; no new runtime source change or installation. Old reference profile, not current proposed wire migration. Actual author checks each 1 GiB AS, 4.8s child timeout, 128 MiB stream cap, shared native lock one child at a time. Desk exact model and independent direct set/orbit/path validator under 1GiB. Reader separate internal hand+native investigation, not external or Windows.

INFERENCE from PANEL.json, PREDICTIONS.jsonl and native-main.jsonl: 310 unique frozen starts, all310 independent direct validation matched expected; all310 full graph model matched; all310 actual matched result+exact paid W,C+E and record consistency (310 exit0, stderr0, no caps or missing/faulty records). 13 planar.0, 2 K5 planar.1, 3 K33 planar.2, 290 truth.0, 2 structural option.0. All292 invalid refused, zero false accepts. Math-false means the claimed property itself is false; this is not just a bad witness for a true graph. All120 false-plan rotations are complete genuine rotations with non-spherical component (underlying graph has independent verified Kuratowski certificate), not just malformed data.

| Cohort | Count | Actual match |
|---|---:|---:|
|Ten headliner correct claims |10|10|
|Additional correct controls |8|8|
|False plane claim on nonplanar graph (genuine rotations) |120|120|
|False forbidden-subdivision claim on planar graph |40|40|
|Corrupted planar witness, true graph claim |70|70|
|Corrupted nonplanar witness, true graph claim |50|50|
|Invalid whole graph/envelope/shape |12|12|
|**Total** |**310**|**310**|

160/292 invalid are false graph claims (also 160/280 excluding malformed), >half. Mutation classes include omitted/duplicate rotations, missing darts/face positions, altered endpoint/twin, wrong forest and owner fields, repeated branch, interior branch use, missing path, bad indexed edge, and malformed last graph row. Separate exact predictor price table and actual log. The panel is not a test of the single checks: with one of the 98 checks of PROGRAM.json replaced by true, it notices the loss of 11 only. EXTRA-REJECTS.json and extra_rejects.py (added after review) give 39 inputs that notice 52 further losses, 23 of which would accept a false claim about the graph. The correct five Platonic graph incidence constructions have f-vectors as anticipated (derive dodecahedron as dual of exact icosa faces); cube drawn using its actual edges and rotations. Petersen graph outer 5-cycle+inner star+spokes; remove vertex0; its suppressed degree2 vertices1,4,5 give K33 with branch sides (2,8,9)/(3,6,7) and nine specified paths.

| Headliner | n | m | component face cycles / obstruction | W | C | E |
|---|---:|---:|---|---:|---:|---:|
|Tetrahedron|4|6|4|20846|1292|5008|
|Cube|8|12|6|42918|2641|9674|
|Octahedron|6|12|8|41351|2596|9321|
|Dodecahedron|20|30|12|114407|6942|23672|
|Icosahedron|12|30|20|107298|6672|22296|
|Petersen|10|15|K33 subdivision|19295|1176|4347|
|K5|5|10|K5 direct|13406|835|3308|
|K33|6|9|K33 direct|13274|820|3219|
|Mixed|6|5|5 actual +2 isolated implicit|26252|1578|6269|
|Empty|0|0|0 components|694|50|201|

GRAPHS.csv contains all18 full correct graph summaries with model and actual exact price; PANEL.json contains full edges and evidence (archived). Additional controls isolate,3-isolates,triangle,bridge,loop,parallel pair,K5/K33 subdivided. Main total1,924,185 paid events; stdout6,292,615,175 bytes (largest78,558,505), child subprocess elapsed sum175.778548s, captured active239.580734s, 48 serial groups. Time is per invocation/capture, not system-wide CPU. Each stream hash and input SHA exact, full multi-GB stdout bank not retained; four full small teaching samples in raw/ archived byte-exact, enough alongside deterministic starts and hashes for replay.

## Independent reader (separate internal Dot)
Before examining candidate, independently derived triangle two length3 faces (translated hand labels 1..3 to actual zero-based IDs), singleton implicit face, one loop's two singleton orbits, parallel pair two length2 orbits. The K33 cyclic rotations have three length6 face orbits, Euler6−9+3=0, so cannot be planar evidence. The direct nine paths are nonplanar evidence, missing path not. All seven R0 reader attempts pre-entry refused with same B14 error; seven corrected R1 starts actual exit0, empty stderr, four planar accepts, K33 negative accept, two refusals. Reader native W,C respectively (11210,694),(1624,103),(4416,272),(7705,487),(30750,1890),(13274,820),(2196,157), see reader/RESULTS-R1.jsonl. Larger 10M grant, same exact binary; own hand record and R0/R1 raw starts/log hashes sealed. No outside review claim.

## Price and scale
PRICE-PROOF.md proves explicit site expansion bounds with BLOCKS.json and E3-b maximum primitive widths; accepted model all18 proved ceilings checked, all18 native exact matching prices. With n,m and c exact component count, planar W,C=O((n+m+1)(c+1)log(n+m+2)), nonplanar O((n+m+1)log(n+m+2)). Owner inverse maps make total accepted path length linear because internal vertices disjoint. Quadratic component scan remains for many components; no assertion linear overall. Price includes actual bounded scalar sizes and tuple indices, logical construction cumulative not physical memory. Arbitrarily malformed huge supplied data cannot have price bounded solely by claimed n,m.

Freeze included fixed path, cycle and edgeless certificate families, 10M model work grant, generous construction grant, geometric/binary and extra beyond probes, native moderate sizes and largest measured members. Exact countV width-price recurrence for isolated roots confirmed on19 whole ordinary graph model sizes (1..16,32,64,128), then exhaustive analytic total price for n1..377 plus ordinary graph replay at the affordable and first unavailable boundary. Proven W≥70n² for n isolates means no n≥378 can fit. Hence exact edgeless maximum n235 in this certificate format. The other two families have adjacent measured brackets and every beyond probe over, but no monotonicity/global-max proof; min34 compares/edge proves W≥782m, ceilings n≤12788 for path and ≤12787 for cycle. Across all tested families largest observed affordable n1701 cycle. All50 ordinary scale probes (27 complete,23 W cap), no model time/resource cap; plus377 exact analytical isolate totals. No assertion for larger arbitrary graphs or other label/certificate representations.

| Fixed family | greatest priced fit n | W | C | E | next n / prefix+unpaid quote W |
|---|---:|---:|---:|---:|---|
|Isolates (exact family maximum)|235|9951525|621591|1268966|236 / 10000001|
|Path (measured bracket)|1672|9997707|651248|1395799|1673 / 10000008|
|Cycle (measured bracket)|1701|9994676|650010|1413027|1702 / 10000072|

Next isolate prefix W9,999,965 plus quote36; next path W9,999,936 plus72; next cycle W10,000,000 plus72. These are model work stops, no native paid inference. Beyond path probes1675,1677,1681,3346 all over; cycle1703,1706,1710,3404 over. Exact analytical isolation totals and scalar-price comparison, ordinary model prefixes, logical results and SHA documents in ISOLATE-ALL.jsonl, SCALE-PROBES.jsonl, SCALE-NATIVE.jsonl. Table truth independent of price measure.

**Actual scale: run on Linux by Dot.** All six moderate n16,n32 across three families MATCH, 119,558 completed paid events. Nine attempts at n64,n128 and each family work frontier n235/1672/1701 hit the 134,217,728-byte stream cap, exit−25, unobserved paid pair/projection (not passed). No timeout nor stderr. Total stdout1,608,577,294 bytes including caps, child elapsed45.591567s, capture active51.019442s across8 serial groups. Group target4.4s checked before another launch, actual groups can extend with final child/hash read; no claim strict wall≤5. Largest completed selected scale n32 (not physical maximum); true work frontier physical completion NOT RUN TO COMPLETION under fixed cap. Actual scale result evidence does not erase mathematical/model proof.

## Reader page and packet
PAGE.md (56 lines) includes one cube.svg generated from exact cube graph edges; integer segment intersection and every cyclic order checked (same global orientation, 12 edges, no nonincident crossings/vertex hits). No visual renderer/human aesthetic inspection claimed. REPLAY.md shows correct input/build versions and exact separate model/native replay. Original syntax and R0 source failures retained, no data hidden. Exact archives decoded byte-identical and manifested. This is a proposed standalone educational checker, no integration or production claim.
