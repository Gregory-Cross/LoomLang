# PARTIAL — sound Pell certificate, full small panel; exact family price maxima, not global maximum

**Verdict:** the mathematical proof and E3 checker are delivered. All 828 small frozen cases matched the actual Linux reference result and exact prices, including every d=1..200 and 456 wrong certificates. The largest affordable members of two infinite, exactly priced families are proved within those families: d=2^792+1 and d=2^630−1. The global maximum over all nonsquare d is **OPEN** (proved ceiling d<2^1632). Seven of 31 native scale attempts, including both 10M-work family maxima, were physically incomplete under the frozen time/stream limits, not passes. No installed/Windows/other-machine run or independent external review claimed.

## 1. Mathematics and evidence

SOURCE: PROOFS.md states Mollin–Srinivasan, *Pell Equations: Non-Principal Lagrange Criteria and Central Norms*, CMB 55(4) 774–782 (2012), Theorem 2.1 and equations (2.1)–(2.3), DOI 10.4153/CMB-2011-118-9, opened 2026-12-23 (exact public URL and corroboration in LITERATURE.md). It applies to every positive nonsquare d, not just square-free d. No new mathematical theorem asserted.

INFERENCE: verify first complete period by the exact floor and transition equalities and strict earlier q>1. If L even, its convergent is the first +1 solution and −1 unsolvable; if L odd, convergent gives first −1 solution, whose square is the first +1. The hand proof proves the finite obligations, strict first endpoint and why the square is minimal. Negative nonexistence is positive proof evidence, not a failed search.

PROPOSED: checker.py generates PROGRAM.json, 1,397 written sites, all E3 natural arithmetic and ordinary rule/case/tuple operations, independent of host proposer; no floating arithmetic/division primitive. It checks tuple arities, natural scalar kinds, square exclusion, each complete quotient, floor, period endpoint, parity, and proposed coordinates. Only pell.0/1/2(empty) means accept (+1 fundamental / −1 fundamental / −1 impossible respectively). The last mode requires x=y=0. False claim is truth.0(empty); other results or unresolved stops are not proof. A mathematical wrong or second-but-valid solution is refused even when its norm is correct. All accepted input fields are checked. A separate exact host oracle finds convergents by testing norm until the first +1, not by squaring or assuming the checker answer; 162 of 186 first solutions independently confirmed by direct y scan≤100000, the other 24 bounded no-hit, not false. Host multiplication is used for independent oracle/model, not inside the E3 program.

## 2. Small panel: run on Linux by Dot

All 184 named public input files, including the two entire 0302/0332 manifests and payloads, were staged as public Git blobs by the coordinator at the exact commits in INPUT_BINDINGS.json. The author independently read, checked every SHA-256 and byte count before use. No other repository source. Bedrock E3 EDITION.md at 3240bc189346a71dad3962dae1191fb6033a4ff8. The restored regular evaluator binary SHA c2712bb7b6997cb68345c4a4b0e1208b360543e348b70e640f46e50d9c57ffad was verified; exact 0302 public source and toolchain (OCaml4.14.1, Zarith1.13, GMP6.3.0 portable C, m4 1.4.19). No runtime-source change for this card, no new install. Current draft wire migration is not tested by the old reference profile. REPLAY.md gives exact reproduction route and caps.

| Cohort | Count | Model match | Actual Linux match |
|---|---:|---:|---:|
| +1 fundamental, every nonsquare d≤200 |186|186|186|
| −1 fundamental (odd period) |37|37|37|
| −1 impossible (even period) |149|149|149|
| square d≤200 |14|14|14|
| genuine second +1 unit (square of fundamental) |186|186|186|
| wrong x+1 |186|186|186|
| other targeted wrong/shape/parity/+late-row/zero |70|70|70|
| **Total** |**828**|**828**|**828**|

Every one of 456 refused starts returned truth.0(empty); no unexpected pell acceptance. No native primary cap, nonzero exit, stderr, parse error or missing projection. Model and actual agree exact paid W,C totals, cumulative pair and 3,036,441 paid events (10,784,990,401 stdout bytes, maximum single stream 62,248,042 bytes). 98 groups, active capture 474.235203s; per-start captured elapsed sum 472.594359s (not pure solver CPU); no peak-memory claim. 1 GiB virtual-address limit per child, 4.8s child timeout and 128 MiB stream limit; one native child at a time. No trace-bank full-byte retention claim: per-start document hashes and stream hashes, frozen predictions, actual record totals and four full small raw capture groups archived for independent replay. TABLE-ACTUAL.csv gives every requested coefficient, CF period, decimal/binary digits, sister verdict and both model and native prices. The immutable original TABLE.csv had a missing blank field on its 14 square rows (a shifted CSV presentation only); corrected square rows are reconstructed from frozen predictions and native logs, then verified. All nonsquare data and every original per-start record are unchanged.

SOURCE comparison: 59/59 CRC 33rd-edition square-free pairs under 100, 10/10 displayed Beeson 2022 x rows including 109 and 181 (opened public sources 2026-12-23). Full OEIS files could not be read, so not all186 externally row-compared. See SOURCES-TABLE.csv, SOURCE-CHECKS.txt, LITERATURE.md and ADDITIONAL-SOURCES.md.

| d | L | least +1 x | least +1 y | exact W | exact C |
|---:|---:|---:|---:|---:|---:|
|2|1|3|2|5445|433|
|3|2|2|1|7200|575|
|13|5|649|180|23237|1968|
|61|11|1766319049|226153980|82897|8081|
|181|21|2469645423824185801|183567298683461940|219558|24119|
|199|20|16266196520|1153080099|126008|11950|

d181 has largest x and largest W among the small +1 cases. For d13, odd L=5, negative fundamental(18,5), positive(649,180), second positive(842401,233640). The independent reader froze this by hand before seeing candidate source, including all five norms, and actually attempted four starts with a 1M each grant: pell.0, second truth.0, pell.1, false no-negative truth.0, exactly as expected, all exit0 stderr0. The original frozen hand record and exact four single-document inputs plus stream hashes are in reader/. Separate internal Dot reader, not external human/installation review.

## 3. Price proof and ten-million work

INFERENCE: PRICE-PROOF.md proves the descending numerical ladder and explicit price ceiling from the period L and binary widths b,B. Static site-count bound E≤594+680L+(2+7L)U(b)+4U(B), U(t)=103+79(t+2), with H=2B+4, then W≤E[5H+4+4bits(4H+4)], C≤E(H+1). O(((L+1)(b+1)+(B+1))(B+1)); all372 accepted small model prices below their bound, e.g. d13 W23237 ≤4491144 and d181 W219558≤115299828. The bound deliberately counts untaken branches; exact tariffs much smaller. Construction is cumulative logical cells, not physical memory.

Initial acceleration failure preserved: scale.py froze before scale run, stopped at square-1 on E138 vs132; W753,C59 and refusal exact. No large price escaped this gate. R(k) in prior 0332 counted work, not events at get.inside. SCALE-R1-FREEZE.md gives independent event count correction (ladder base6, branches18/26+child; nonzero mul15+ladder); W,C recurrence and candidate unchanged. Corrected scale-r1.py compared **all 828** exact result,W,C,E to full original graph model first, all matched. All 372 static bounds and 59 source rows repeated. Original traceback preserved with only scratch prefix redacted; raw SHA recorded. Corrected scale then exhaustively priced k1..1024 in each two families, and 19 selected long-period/large-solution record-like cases from an exact oracle screen d≤1000. 2,067 model prices, record screen largest W637309 at d661, L39, x38 decimal digits. Full graph model replay confirmed both exact affordable boundary rows and next unaffordable prefixes.

| Family | Largest affordable k | d | L | x digits | W | C | E | Next k / full W |
|---|---:|---|---:|---:|---:|---:|---:|---|
|2^(2k)+1|396|2^792+1|1|239|9997042|1603825|36509|397 / 10046187|
|2^(2k)−1|315|2^630−1|2|95|9987891|1561940|31296|316 / 10050066|

The next plus starts reach model prefix W9,999,938 then quote210 (total10,000,148), and next minus W9,998,815 then quote2894 (total10,001,709), both beyond 10M before payment. These are abstract charge prefixes, not native completion. GLOBAL-BOUND.md proves any accepted d needs the two floor-guard squares at work ≥15b²+b, b=bits(floor sqrt d); b≥817 impossible under 10M. Thus d<2^1632 globally. In the two families all k≥817 impossible, so exhaustive k1..1024 proves the *entire-family* maxima above, not a monotonic-in-d assumption. The largest model-priced d anywhere in this finite study is 2^792+1 (239 decimal digits). Global largest d within the broad proved ceiling is NOT ESTABLISHED; no global maximum claim.

## 4. Scale native — run on Linux by Dot, honest limits

SCALE-NATIVE-POLICY.md froze the two frontier cases, moderate k8,16,32,64,128 and all affordable record screen members. 31 native attempts, 24 exact MATCH, **7 INCOMPLETE** (no result or accepted debit inferred). Both families at every tested k≤128 completed, including d=2^256+1, largest native-completed d in this panel, not proven maximal under these physical limits. 411,656 events counted in complete scale runs only. Total stdout 2,525,580,401 bytes including incomplete prefixes, capture elapsed sum104.738151s, active104.909826s in18 serial groups, stderr0. Physical caps deliberately unchanged.

| Incomplete start | Limit | stdout bytes | exit |
|---|---|---:|---|
|power-minus k315|4.8s timeout|119199007|timeout|
|power-plus k396|4.8s timeout|117866286|timeout|
|d661|4.8s timeout|122828815|timeout|
|d751|128MiB stream cap|134217729|−25|
|d886|128MiB stream cap|134217729|−25|
|d919|128MiB stream cap|134217729|−25|
|d991|128MiB stream cap|134217729|−25|

The target 4.4s group launch deadline can be crossed by final child/capture; first scale group held lock10.445812s (slow final timeout), all children stayed serial and per-child timeout fixed. No claim every group ended ≤5s. No retries or raised budget. Complete native scale matches exact prices; incomplete native says nothing about mathematics or logical 10M affordability. The model-frontier results stand but a completed physical frontier run is **NOT RUN TO COMPLETION**.

## 5. Deliverables and standing

Frozen source, model, source table, exact primary/scale per-start records and log hashes, proved bounds, 54-line reader PAGE.md, and REPLAY.md. All large exact files archived reversibly with SHA/length in ARCHIVES.json, not rewritten data. Actual runs are bounded author evidence plus separately frozen internal reader. No repository edits beyond proposed packet, no integration, no new theorem or accepted compiler evidence.
