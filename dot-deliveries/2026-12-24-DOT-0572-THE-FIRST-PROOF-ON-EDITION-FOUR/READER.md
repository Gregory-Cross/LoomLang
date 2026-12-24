# 0572 independent E4 arithmetic/value/price reader

Restricted source reading: exact staged E4 EDITION.md, DIVISION-PRICE.md §1 schedule and §2 statement; OPERATIONS.md; LoomE4 Price.lean, Value.lean, Digits.lean and definition snippets of LongDivision.lean/LongProduct.lean (schedule/action declarations, no proof bodies). No author proof, model output, result or test panels inspected, no kernel/evaluator execution. Source digests recorded in reader-inputs.sha256. All below are independently hand-derived operation-only prices, excluding entry/operands/read/call charges. Width bits(0)=1.

**PASS for the sampled value/price-definition correspondence; limits are explicit.** Price definitions use exactly page's a+b+R+T+γ, correct row selection including x=0 shl and y=0 divmod. They are a mathematical abstraction (full exact certified-shift price, interval endpoints, content-only values), not proof of all E4 records, representation, allocation, actual instruction reads or proof bodies.

## Independent arithmetic controls

|Operation|a,b|R,p,T,γ|Result; [w,c]|Possible c per page|
|---|---|---|---|---|
|0 mul 13|1,4|5,4,37,14|0; [61,1]|set{1,4}|
|1 mul 13|1,4|5,4,37,14|13; [61,4]|set{1,4}|
|2 mul 3|2,2|4,4,36,12|6; [56,3]|set{3,4}|
|13 divmod 0|4,1|3,4,0,1|⟨0,13⟩; [9,3]|known3; quotient/dividend reused|
|0 divmod 8|1,4|5,4,32,5|⟨0,0⟩; [47,5]|known5; two newly formed widths1 despite equal contents, tuple3|
|7 divmod 1|3,1|7,4,37,19|⟨7,0⟩; [67,7]|interval7..7; new q,r notwithstanding existing contents|
|5 divmod 6|3,3|7,5,45,19|⟨0,5⟩; [77,7]|interval5..7; funded because widths equal despite dividend smaller|
|7 divmod 3|3,2|7,4,37,20|⟨2,1⟩; [69,6]|interval5..7 (exception actual7 unattained)|
|0 shl 2^64|1,65|1,3,12,1|0; [80,1]|known1; paired, no read of amount|
|1 shl 4|1,3|8,5,20,11|16; [43,5]|interval5..8; W=1 certified, W=2 explicit price both refuse|
|13 shr 16|4,5|1,4,16,1|0; [27,1]|interval1..1; far header-sized|
|0 shr 1|1,1|1,3,12,2|0; [17,1]|interval1..1; near (b≤bits(a))|
|0 and 1|1,1|1,4,16,2|0; [21,1]|set{1}, width 1 even zero|
|8 and 3|4,2|2,5,20,3|0; [31,1]|interval1..2|
|1 or 8|1,4|4,4,16,5|9; [30,4]|set{4}|
|13 xor 8|4,4|4,5,20,5|5; [37,3]|interval1..3|

Work-only wrong-kind control: tuple ⟨⟩ divmod natural0 returns admitted none, [1+1+1,0]=[3,0], not divmod.zero; no formation. Wrong-kind price same for the seven; Value.lean borrows E3 content domain, no identity naming theorem. Rows classify wrong kind before testing zero.

## Digits, action counts, widths and limits

- Product 0 or1 times width4: 4 digit-pair additions, five close actions, five emission copies, γ14 for both even when c differs. Product 2*3 closes four columns, γ12. Lean schedule partners enumerates every valid (i,j) once by i+j=k, then closes all R columns (including final carry), reverse copies count R. Digits.columns reads both operands up in size, stage some[]; page says retained digits, no recomputation. Formation price not storage peak.
- Funded 7/3: B3,K2, size load3, rounds2×(3+1)=8, remainder2, emissionK+b+3=7, total20. Independent nonrestoring recurrence: load floor7/4=1, k1 incoming1: 2*1+1−3=0, store q1=1; k0 incoming1: 2*0+1−3=−2, q0=0; final correction +3 gives r1. For 5/6 B4,K1 load2, incoming1 gives −1, q0=0, correction +6→5. Signed buffer stays −d≤s<d, one signed B-bit word enough. Same action count even if output digits omitted on copy. Lean sizeSteps/load/rounds/remainder and emissionSteps lists visibly implement counts; not checked action correctness proof.
- Special widths a3,b2: d2 or3, n4..7. c7 requires q width2 plus r width2; d2 has r≤1, d3 with r2 and q≥2 requires n≥8. Thus actual c7 absent although page deliberately reports interval5..7 and Price ends match. c5 occurs 4/3=(1,1); c6 occurs 5/3=(1,2) or7/3=(2,1). Do not “tighten” the page evidence on refusal if matching existing record.
- Mul gap {1,4} is non-contiguous at a1,b4; Price.lo=1,hi=4 gives same endpoints, not full set. OPERATIONS explicitly says gap lost. If W insufficient and C2, true page D set{0,2}, interval representation also contains1; classification undetermined/exact_deficit null unchanged but exact evidence differs. Not claim about record equality. Same issue degenerate singleton tags vs intervals unless row reconstructs.
- Shift 1<<4: b3, certified iff 3≥bits(W)+2, true at W0/1, false W2. Positive price43 still >2. Width interval5..8; at C4 D1..4; at C≥8 D0..0. Page certified Quote and requested are null/null, work deficit null, width evidence symbolic powers. Lean exact numerical price doesn't implement same certificate encoding but result/stop reason equivalent under stated theorem (not inspected). x=0 classified first, tariff b+15, no certification no matter b or W. Paired deficits exact. For 0<<2^64 and W79 C0, PairCheck refuses work with [1,1]; W80 C0 refuses construction; at [80,1] forms fresh zero width1. 
- Far 13>>16: b5>bits(a=4)=3, header determines c1, no SizePass, stage empty range. Still sized WorkCheck/WorkHold/FullHold rather than paired. Near 0>>1: read amount range0..0 but no x copy because a=1≤y. Positive shift1<<4 reads amount2..0, emission x0..0; zero shift neither. For bitwise 8&3 (a4,b2,t2,c1) size operand1 1..0 and operand2 1..0, emission each0..0; for 1 or8 (a1,b4,t4,c4) operand1 size absent, operand2 3..3, emission first0..0 and second0..3; for xor13,8 (a=b4,c3) both size3..2, emission0..2. Digits definitions match page directional rules. Digits compare equal x=y would use bits(x xor y)−1=0 because zero width1, appropriate scan through digit0.
- Short division 0/8 only dividend range0..0 stage, no size or divisor read. Zero divisor no digit pass; standing names preserved by page, Value.of merely returns tuple contents. Funded schedule size reads dividend from a−1 down0, divisor0..b−1, stage[]; independent schedule counts and retained contents distinct from a proof of actual machine physical storage.

## Boundaries and potential remaining differences

OPERATIONS is explicit: exact page correspondence is comparison not proved, records/host limits absent, step counts for other arithmetic are numbers not a detailed micro-schedule. Value.lean consists of Borrow of E3 Value only; no separate original E4 value name/formation history implementation in inspected file, cannot infer logical identity or wire records from content equality. Price.Quote cons exact even where page quote at a prescribed before-size boundary may not use operand digits; as mathematical model it knows cons while operational phases restrict what is exposed. Avoid equating actual Quote accessor behavior to physical reads. The eight p-bit auxiliary-field proof for long division/product runtime storage remains prose or separate uninspected proof; formal action lists and unbounded Lean naturals don't establish layout, constant memory or no additional reads. No actual kernel claims verified, no universal range adequacy derived from these examples. No false numeric price found in sixteen controls; no broad coverage or runtime evidence inferred.
