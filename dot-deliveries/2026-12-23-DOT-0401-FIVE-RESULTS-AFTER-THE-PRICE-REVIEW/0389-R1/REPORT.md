# 0389 — A price for the digits really read
 
**PARTIAL — no underpricing found in the draft relative to the explicitly bounded reference schedule.** Propose narrower argument reserve and exact worst-case grouped digit/column actions, with a simpler conservative alternative. Proof covers arbitrary natural widths under the stipulated action/storage model; 2,880 exact width-price grid comparisons, 67,584 independent value schedule tests, 224 attained sampled width-cell maxima, 2,040 exact sealed 0381 inputs in full and no-five arms under old/tight/simple prices. All outputs, construction and paid-event count preserved under ample grants; every full case has lower W, old model cuts with tight grant, no-five baseline unchanged. **NOT RUN:** physical host schedule certification, revised actual evaluator, C runtime, compiled image, exact wire record replay, descriptor adoption. No proof from testing alone, no claim of new CPU price. Text patch only, zero-fuzz dry run. Root independent AND proof and counterexample to too-short raw read reservation included.
 
## 1. SOURCE and method
Parent fetched exact public commits; independently rehashed182 blobs, 3,714,773 bytes, all SHA/size agree. INPUT_BINDINGS.json exact paths/commits; source draft E4 text/patches and corrected review, 0293 positive-division reference action discussion, 0381 six programs/replay logs and 0302 workshop context. No unlisted linked source contents read. The five old tariff rows derive exactly from peer E4-b; no current E3 operation-price change (bitwise not part of E3). Work and construction are logical, not host CPU time. Frozen before tests: 1GiB virtual address, all checks serial, width schedule20s, replay180s and 10M Work/500k model paid events, no cap hit in main checks. No actual native new-price run. The old native 0381 finite evidence remains historical only.
 
## 2. Exact schedule and what the word “cost” means
INFERENCE/PROPOSED SCHEDULES.md. Use validated kind/width metadata only before work check, plus W for SHL certificate. No payload scans before hold. Distinguish α reserve of distinct operand digits (not repeated raw reads), R maximum result digits, T allocated private scratch bits, gamma number of grouped reference transitions. A column transition reads up to two indexed bits, computes Boolean, advances bounded cursor and measures or emits one output digit. An amount step reads and places one bit directly in bounded field; copy/zero step emits one result digit. Explicit unit and memory fields, not hidden arbitrary precision operations, not physical CPU instructions. Four p-bit fields allocated, metadata/record bookkeeping separately bounded. Old α intentionally reserved whole operand widths; shrinking it is a semantic policy decision. Under individual digit-read action granularity the raw read count differs. Root reader confirmed AND's raw count precisely 2(t+1), not 2t nor t+1. 
 
For AND descending size pass t−c+1 columns, ascending emission c, exactly t+1 (including all-zero normalized c1 and repeat of boundary digit). Same for OR/XOR with t=max; OR/XOR unequal widths c=t so only longer top size read and emit a+b reads. Distinct input positions α=2t for AND and a+b otherwise. Equal-width XOR max R=max(1,t−1) from top-bit cancellation for width≥2. SHL reads b amount digits, when a1 one zero-test, then emits c slots including zeros; max attained x>0,y=2^b−1. SHR near b≤bits(a) reads amount then copies surviving positions, zero emission if y≥a. Maximum attained at minimum y=L. Far b>bits(a) forced zero from headers, no operands read, one zero emission, no digit scratch. Work hold before measure, C check, FullHold then emission/Commit, no payment on refusal. 
   
Tight formulas:
| op | α | R | p (T=4p) | gamma |
|---|---|---|---|---|
| AND |2t,t=min|t|bits(t+1)|t+1|
| OR |a+b|m|bits(m+1)|m+1|
| XOR |a+b|m if unequal, max(1,m−1) otherwise|bits(m+1)|m+1|
| SHL |a+b|a+U,U=2^b−1|bits(max(R,b)+1)|b+[a=1]+R|
| SHR near|b+max(0,a−L)|max(1,a−L)|bits(max(a,b,R)+1)|b+R|
| SHR far|0|1|0 (sentinel)|1|
 
L=0 for b1 else 2^(b−1). W=α+R+4p+gamma. Far W2. C=bits(result), same E4, zero occupies1. Tight exact worst actions under stipulated schedule, not minimum arithmetic instruction count or search for optimal grouping. Simple safer formula AND/OR/XOR p=bits(2(t+2)), R=t, gamma=2(t+1); SHL old unchanged; SHR near/far old p, new α as above. Alternative compatibility retention: keep old α=a+b and old p,R, lower AND gamma alone to2(t+1) (root hand 1024×1 old3124→1078), not full reduction. Recommend first agree whether α is whole-width argument reserve or distinct-access reserve; if preserve old convention take compatibility alternative. If new reserve semantics is acceptable, choose tight rows after independent implementation proof; simpler safe option if reviewer wants more slack. 
 
Proof old≥simple≥tight for all widths: compare α,R,p,gamma term-by-term, monotonic logs; full inequalities in SCHEDULES.md. Thus no too-low draft case under this schedule. **Important limitation:** draft amount b read source builds amount using repeated Nat.add, potentially more than one bit placement physically if values rematerialize. Exact host implementation depth not established from bound patch. Implement direct placement or separately prove auxiliary bounds; old W is not a universal CPU cost. Cannot infer too-low host price merely by profiling or finite grid. 
 
## 3. Width tables and ratios
SOURCE 24 widths =1..16 plus32,64,128,256,512,1024,2048,4096; full 24²×5=2,880 mathematical header quotes (for enormous SHL U symbolic integer arithmetic, no huge output allocated). Exact fraction maxima in both directions:
| row | max old/tight (a,b) | max tight/old (a,b) | max old/simple | max simple/old |
|---|---|---|---|---|
| AND |12348/13 (1,4096)|2089/2610 (512,512)|12348/19|1|
| OR |23/13 (1,1)|2089/2610 (512,512)|23/19|1|
| XOR |23/13 (1,1)|4120/5149 (2048,2048)|23/19|1|
| SHL |3/2 (1,1)|(2^4097+24582)/(2^4097+24586) (1,4096)|1|1|
| SHR |4125 (4096,4096 far)|6171/6173 (4096,1)|4111/14 (1,4096)|1|
 
These are sampled grid extrema, not arbitrary-width finite global bounds. AND tight constant13 when smaller width1, old grows with larger width; far SHR tight2 vs old a+b+counter, both ratios unbounded in ideal widths. OR/XOR cost remains linear in max width; SHL result reserve remains exponential in shift amount width, correct worst-case quote before amount read, certificate avoids huge integers when certain too-large W. Example a1024,b1 old AND3124, simple19, tight13; compatibility1078. Equal-width a=b1024 old5174, simple5170, tight4141 (xor4140). Far SHR a=b4096 old8250 simple58 tight2. Width1 SHL24→16, old/simple unchanged. More examples and size medians in TABLES.md; raw exact grid, max ratios with widths in archive. 
 
SOURCE independent digit-schedule check loops x,y 0..127 for all but SHL y0..15 (finite output budget). 16,384 each AND/OR/XOR/SHR, 2,048 SHL, total67,584. Every result equals independent exact integer oracle; c matches bits, reserve bounds hold, observed max gamma equals prediction in each224 complete sampled width cell. Proof handles all widths beyond grid. Phase worksheet 114 cases: 18 certificate threshold probes (6 W ×3 widths), 96 combinations of mode/grants on eight examples incl zero/near/far, exact construction or one short. First launcher duplicate W report key failed no rows, fixed report only; then full-schedule distinct-count field on C refusal clarified and both files kept; actual read-count formulas separate size vs emission. This is a paper/algorithm phase worksheet, not wire record. 
 
## 4. Original six programs
SOURCE exact archived 0381 input/log bytes decoded and SHA checked. Recreate same deterministic 2040 inputs; old full and no-five identical to archived W/C/event count/result, all 4,080 baseline comparisons match. Both variants rerun under tight and simple models: all8,160 new arm comparisons exact value/C/E, lower or equal W. 
| Task 340 each | old full W sum | simple W sum | tight W sum | unchanged C sum |
|---|---:|---:|---:|---:|
| sets |91392|87007|72399|9423|
| code parity |593367|590871|586333|33063|
| reachability |699483|637663|536883|46494|
| sieve |1237416|1058429|887341|114240|
| packing |136699|123374|107420|18424|
| scaling/highest |692067|690889|687530|43684|
| Total |3450424|3188233|2877906|—|
 
Tight saves572,518W (16.59%) vs old, simple262,191W (7.60%) on same six fixed algorithm families. These are not timing. All 2,040 full old cuts at same total tight W with ample C in model (cut row/latest paid prefix logged); new completes under its exact total by positive work and known total. Since old total strictly larger and all events nonnegative, must cut before final completion; old no-five neither has changed cost nor cuts under its unchanged total. No prediction of exact stage byte/wire. C and E unchanged on ample runs; records not equivalent (sample/debit/remaining grants and deficits can differ). Original no-five comparison controls all unchanged. 
 
## 5. Text and evaluator implications
TEXT.patch changes exactly peer text/EDITION.md and MEMBERS.md, dry-run zero fuzz on exact bound original pages. Other peer corrections still apply. No code patch. EVALUATOR-LOCI lists Bits.quote fields and measure amount step, α,p,gamma,R, certificate and header_size, record/sample/deficit changes, numeric comparison fixtures and descriptor/pin renewal. Left certified symbolic expression a+b+R+T+gamma-W remains correct as SHL alpha unchanged; early guard retained before giant power. Width-only S/D sets unchanged because mathematical results unchanged. Independent reader/HAND evidence preserved (READER.md). No silent installation, exact current E3 remains.

## 0401 R1 amendment
Read REVIEW-RESPONSE, PRICE-LIST-R1, RESULTS-R1 first. Historical old/tight/simple evidence and TEXT.patch retained, not current recommendation. Reviewer fourth list and half-short modeled; all six exact original inputs replay, five0373 checkers NOT RUN (not bound). No new tariff installed. Three independent hand checks agree.
