# SEALED — both proposals sound with explicit fused-unit and temporary-storage amendments; prefer A before freeze, retention later

Limits first: actual exact digit-schedule model and independent mathematical reader, not changed OCaml/C execution or allocator fault behavior. All 1,049,576 tested n,d pairs correct, including 698,555 funded division and 1,049,576 retained products. All 1,104 archived baseline comparisons match expected SHA/length/exit. All four candidate arms finish, with changed records quantified. Workload figures are primitive-charge ledgers, not whole Loom programs. New observer schedules are proposals, not agreement with current E4.

## Source and methods
SOURCE: 416 staged files checked for SHA-256 and byte length including explicitly sealed manifest expansions (INPUT_BINDINGS); intake obtained exact named public commit bytes. No additional source read. E4 path reconstruction applied nine bound patches in order, each checked; patch9 intentional CR whitespace warning. E4 EDITION 70538a712b4d7866dc9e4b76c428109791e425ac9942bd54c9fb69c14f19a1a9, DIVISION 0d8394627f300e6074d849eaaf7e407bb61973b19014457955df17acb56f10e1, MEMBERS 73fe5f2567af12841ee2392c4d26b178a136513d489cc84accfe5cd08822544b, descriptor fd5d3617ab3e8f5f09a4bacb6d2fc6e8da80e0dea17218e5fc43966abbd36831. No repository write. Freeze first, then separate freeze for each new test. 4GiB memory bound, one heavy run at a time flock; schedule 300s, model 120s per arm, C and retention 120s, order 30s, workloads 60s. No cap reached. Linux by Dot, no native installation.

## 1–3. Exact mathematical schedules
INFERENCE: five-sentence crux and full hand proofs PROOFS.md. Nonrestoring shift plus ±d can be one upward ripple if dividend digit preloaded; mathematically shifted intermediate can exceed signed B, so use modular fused arithmetic, never branch on truncated intermediate. Proposal B's literal division formula already assumes fusion; B and AB identical. Added retention-only restoring B-independent. Candidate C merges correction and width/output sweep, saves 2b more than A without new scratch.

SOURCE: schedules.py simulates signed buffer digits/carry, reserves and counts all actions, verifies arithmetic, width and product pair/column counts. All 1024² pairs plus 1000 draws to400 bits deterministic seed526; 698555 funded,335127 final corrections,349997 short,1024 zero divisor; all 1049576 products. Zero division follows tuple convention, not mathematical quotient. Retention check independently copies normalized oracle-derived quotient/remainder from scratch and counts c emitted vs R reserved; no second full nonrestoring implementation. Order-check validates reordered load and descending dividend reads all80200 width pairs. Candidate-C separately tests all signed t in [-d,d-1] for d<=1023 plus1000 draws to400 bits, 1048552 states pass. This is finite corroboration of all-naturals hand proof, not formal concrete runtime qualification.

SOURCE: independent reader INDEPENDENT-READER.md derives both schedules without our proof, including n=0,d=1 [64,5] old vs [60,5] A vs [55,5] B; 1·1 old [42,1], B [43,1]. This is a separating case where fewer actions cost more, due to extra storage allowance.

## 4. The temporary storage promise
SOURCE E4-b: “A sized row reads no digit before its WorkHold, a paired row none before its FullHold.” “A size pass that is reached runs also if C = 0.” “An event that is refused or interrupted before its Commit pays nothing, and what it held is released.” E4-c: “A division by a positive number forms three.” “This is an order of names. It doesn't say in which order a build fills its storage.” “An event that doesn't commit takes no number.” E4-e, No room for the buffer: “An image asks for them after the WorkHold, when c isn't known yet. If there is no room, the hold is released and the run is incomplete,” and this “can come before a refusal for construction and before a stop at hold of the same event.” E3-b: “Storage failure releases that hold once, sends no event,” and “Under full hold prepare Stage privately, including paid record and sample.”

INFERENCE: R product digits or K quotient digits and B remainder buffer are temporary work storage, not logical result cells or names. Retention does not break the formation-before-payment promise if increased T buys them after WorkHold, no formed value is visible, and refusal/incomplete discards them. Otherwise breaks promise: named result cannot enter observable ledger during SizePass, nor can scratch allocation failure be faked as construction refusal. More scratch can fail earlier in a real build; amended E4-e must state exact extra cells, failure incomplete/releases original hold, zero names/debit and no later record. After successful check FullHold then Stage emits c logical cells; positive div commits all three names atomically. Work refusal reads no digits; construction refusal executes size even C0, only allowed width/deficit evidence, no scratch. S,D,c unchanged. Actual allocator fault injection NOT RUN.

## 5. Changed archive records
SOURCE: exact 0521 revised model copied, variants.py changes arithmetic price and operand ranges only. Old arm matches all 1,104 archived SHA/length/exit. Each variant arm 1,104 complete. A reads dividend descending as proved and divisor upward new add-or-subtract range (abstract range summary irrespective of final correction); B/AB retains digits so Stage has empty operand ranges on mul/funded div (reads scratch instead). B-independent preserves old size ranges, empties emission. New range label and standing explicit proposed observer amendment, not licensed by E4 currently. Model uses mathematical operations, not the actual temporary allocator; schedule tests justify arithmetic/counts separately. Original interpreter recomputes downstream prices/holds/refusals and names with unchanged starts and construction cost.

| Arm | Changed record docs/runs | Changed complete ending line docs/runs | Changed semantic ending docs/runs |
|---|---:|---:|---:|
| A |52 /101|29 /34|5 /10|
| B literal |104 /205|59 /72|13 /26|
| AB |104 /205|59 /72|13 /26|
| B-independent |104 /205|59 /72|13 /26|

Ending line means last emitted line digest or exit differs (including linked-exact sample). Semantic ending includes result, stop/failure/public actions/later readable state or pre-entry report, excludes observer account fields. Document count means either observer. Baseline exits: 978 exit0,126 exit2. Every row exact new length/SHA and change flags in VARIANT shards; semantic names in VARIANT-SUMMARY. B and AB identical all rows. Independent B same aggregate change counts but 101 runs across52 docs differ from literal B. No raw records published. No altered reference execution; draft expected record digests under stated proposal only.

## 6. Primitive-charge workloads
SOURCE: deterministic algorithms fixed independent of tariff; values checked using exact math/Fraction. All mul/divmod/add charged exactly; reads/calls/branches and program overhead excluded. Not timing or whole-program running.

| Workload | ops | Old W | A W | B/AB W | B-independent W | C W | construction all arms |
|---|---:|---:|---:|---:|---:|---:|---:|
| gcd consecutive Fibonacci 150/151 |149|153960|116298|87352|106183|100770|8259|
| trial division prime1009 |30|9692|5856|4704|6622|5600|371|
| modular power 7^257 mod65537 |20|14836|9328|6510|9264|9090|451|
| fraction sum reciprocal1..40 |925|535765|364107|278027|363856|334691|24000|

Exact ledger WORKLOADS.jsonl. B gains on these traces but narrow product 1·1 costs one more; could turn previously funded start into refusal. A reduces every funded division work; other rows unchanged.

## 7. Verdict and strongest objections
PROPOSED **A: before freeze**, contingent on review of exact fused action/range and choosing whether to take C's smaller no-scratch improvement now. Straight invariant, no new buffer width. C has full hand proof and finite state test but not archive record variant; if schedule simplicity/review budget dominates use A as written, C later separately. Best case against A now: 52 documents change byte identity, 5 semantic endings change; 0293's existing math proved and current E4 independent evaluator matches. Host can implement faster physical schedule while retaining old price and permitted abstract projection, so speed alone need not reopen descriptor. But if work means reserved reference actions, permanent avoidable sweeps are unfair.

PROPOSED **B: later**, not never. Best case for now: 278027 vs535765 W fractions, no changed c; funded division gain bigger than A. But scratch reservation and possible earlier storage abort, changed read evidence, narrow multiplication more expensive. Literal B depends on A; independent B separates storage. Owner must explicitly revise E4-e scratch request/storage order, Stage range standing, settle pair-product action unit, and decide whether width-dependent price or cheap narrow fallback is desirable (separate schedule decision). Do not silently adopt any. C is available without retention uncertainty. Independent reader supports conditional math, not concrete implementation pass.

