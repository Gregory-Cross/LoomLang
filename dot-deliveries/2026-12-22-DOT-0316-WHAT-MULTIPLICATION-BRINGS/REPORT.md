# 0316 — precise E4 arithmetic price experiment

**PARTIAL — all mathematical models and price comparisons complete; actual draft-peer execution limited by physical bounds.** All 2,000 exact model starts (500 per library) match the same mathematical expected answer, and all 1,697 previously sealed old invoice triples match exactly. 148 fixed width/envelope cases and 110 GCD cases also agree. Initial actual replay is 187/187 (81 E3 workshop Linux reference, 106 E4 draft peer), all returns, W,C, committed-event counts. All five hand-derived prices match actual E4. Continuation under a separate freeze attempted remaining E4 inputs under physical/event caps: integer 500/500, fraction 499/500 (one fatal heap cap), linear certificates 243/500, polynomial 20/500 actual across original and expanded panels. Missing physical cases are 1 incomplete and 737 unlaunched at budget. All 2000 complete exact model comparisons stand. Later priority pass attempts only unlaunched width/GCD rows; final counts below. No changed E4 row, price, carrier contract or guard, no universal speed claim. 
**Limits.** E4 is a draft, not installed/adopted. Public draft peer run by Dot on Linux, not accepted reference, compiled image, owner PC or complete wire review. Logical price models and actual E4 comparison are distinct; no general solver research, no search for new certificate, no extrapolation from matched finite grid as unrestricted maximum. Full E4 descriptor, exact phase/cut/ownership replay and adoption NOT RUN. 
   
## Input source and method
SOURCE · Coordinator staged exact public blobs at LoomLang e674e4593585ad6bb6077faea7a2de9600e10587, prior 0302, 0303, 0310, 0270 and 0313 public pinned Dot commits, and approved cloud drafts 38edc4eb81f7f0a9df593f1cbf34b6aef38959d9 / 5bcbe5051327f5eff66517ff177d5c16bf167dc6. All 313 checked by SHA-256 and each nested output manifest payload (97+58+54+23+71=303), byte lengths too, before use. See INPUT_BINDINGS.json and INPUT-CHECK-LOG. No other repository source files. Read full peer evaluator/e4.mjs before execution (only node:fs/readline imports; stdin/stdout, no network); its exact SHA 48ac1bf19d14dad53e8ed7204c6cb4ecbb1e325d5e68523e01fff0a5869c409b was rechecked at compared runs. E4 second text and relevant arithmetic/formation MEMBERS rows read against all 17 corrections. No prices change. 
SOURCE · E3 EDITION at card base, E4-b table; precise semantic replacement, price recurrences, GCD proof in PROOFS.md. Existing libraries' named arithmetic function proofs and prior price ledgers are source-bound; no new E3 primitive. Graph files *-old-program.json and *-new-program.json hold exact program graph/catalogue/declared choices; emitted standalone examples and emit_start.py reconstruct every completed model start by hash. Integer/fraction/linear system/polynomial main entry as previously defined. New graph replaces nmul by natural mul, positive-step unit-weight ladder calls with divmod, remainder helper by Get(divmod,1), and 0270 repeated-add multiply by natural mul; no omitted guard and no change to signed Euclidean zero-divisor convention. Or/xor not gratuitously invoked because these tasks do not need them; and/shr/shl used for binary gcd. 
INFERENCE · Equal mathematical output proven by induction and existing trusted-input function contracts, then exact finite model comparison. Meter from E3-b and E4-b actual reached operands. Memoized successful full-funded call body invoices are repeated at every occurrence in exact model; not a speed claim or change to paid events. Actual Linux witness counts checked independently by reading resulting private-event debit sums, cumulative pair and result. 
SOURCE · Linux x86_64 glibc2.41, GCC14.2.0, Python3.12.16, OCaml4.14.1, GNU m4 1.4.19, GMP6.3.0 (--disable-assembly), Zarith1.13 rebuilt by coordinator; same public reference src tree and 18 regular locks as bound 0302, Linux compatibility List.find_index/filter_mapi, no reference-source edits. ELF SHA c2712bb7b6997cb68345c4a4b0e1208b360543e348b70e640f46e50d9c57ffad. Node24.24.0 standard plain startup under 1GiB failed CodeRange reserve in coordinator probe, --jitless --max-old-space-size=128 within same hard cap succeeds. No memory-cap relaxation. 
   
## 500 per library, exact model
Old and new W/C/E triples sum only same-input complete matching cases. W <,=,> count refers to new vs old W, not physical time. 
| Library | Both agree | Old W/C/E total | New W/C/E total | New W less/equal/more |
|---|---:|---:|---:|---:|
| Integer | 500/500 | 3594268/503806/53224 | 394340/17960/12075 |132/333/35|
| Fraction |500/500|16131863/1784783/754473|2921294/163971/197786|418/72/10|
| Linear certificates |500/500|3991864/287355/785644|3266708/218506/644396|498/2/0|
| Polynomials |500/500|4855390/382166/911234|3712656/289515/747465|487/10/3|
Integer/fraction/system selected 500 evenly spaced across earlier sealed operation bank; polynomial all 197 prior ordinary + 303 new fixed 2-term exact dict/Fraction oracle operations. Prior prices match all 500+500+500+197. Prior 0270 paper model is not claimed as historic native evidence; old native replay below confirms selected cases. Each row immutable expected/math answer and input SHA; historical natural decimal text vs numeric normalized before any model result (same integer, not a price change).
   
## Width price curves: W/C/E
Rows sample exact model data (curves JSONL all 148). Historical 0303 included 40 decimal digit operands actually executed, about 133 binary digits; 0310 native harmonic through n20 both schedules, larger stream caps. Historical max is not proven tool limit; all larger widths here predicted unless E4 continuation actually completed. 
| Width | Positive mul old | new | Dividend/1 old | new |
|---:|---:|---:|---:|---:|
|1|284/24/59|65/3/18|273/27/63|132/14/30|
|8|3232/346/233|278/18/18|2656/251/245|259/21/30|
|32|35576/4822/857|2454/66/18|24520/2879/869|683/45/30|
|128|491928/74566/3353|34150/258/18|312208/42191/3365|2331/141/30|
|133|530037/80471/3483|36810/268/18|335933/45501/3495|2416/146/30|
|2048|118163864/18887686/53273|8409222/4098/18|72032800/10505231/53285|35003/2061/30|
All sampled positive multiplication, multiplication by one (wide first), and two division families had new W lower from width1, no crossing within these families. But *zero-first multiplication* is genuinely cheaper in old W at every sampled width: old exact (48,4,19) independent of other operand width, new (65,3,18) at w1, (897,3,18) w133, (12419,3,18) w2048. Old guard returns zero before reading wide other payload for multiplication. E4 table charges width even on zero product; only C/E improve. An implementation may avoid physical unnecessary digit work but cannot change quoted tariff. Simple check (-4) divmod (-6) old 244/23/46 vs new 295/25/39; old base returns when n<d, new short division reserves/formal copies q/r. Fraction cmp(0,0) old 948/72/231 vs new 1068/76/231, zero-weight SOS refused old 850/65/183 vs 893/68/184 via validation paths. New expensive small cases genuine; no universal price dominance. 
 
## Ten-million-work envelopes
PROPOSED fixed finite grids, no solver. These compare work of checking/evaluation, not constructing the external certificate. C must be separately funded. Fraction family multiply ((2^w−1)/2^w)*((2^w+1)/2^w). Dense system A all ones, b_i=n, witness d=1,z_i=1. Polynomial square (1+X+...+X^(n−1))². The largest sampled under W≤10m:
| Family | Old max point and W/C/E | New max point and W/C/E | Next failed grid point |
|---|---|---|---|
|Fraction width|256:4995940/635692/23504|1536:9762568/17015/326|384 old,2048 new|
|Dense system size|128:8087576/604763/1264899|128:6569624/489179/951171|160 both; local refinement separate|
|Polynomial support|64:4632796/414305/1024493|96:8411239/741281/1905901|96 old; new top frozen grid, no higher point tested|
At new affordable fraction w1536 the old model W169920024. At polynomial support96 old W10441255; new 8411239. Thus the exact defined programs fit a work grant they previously exceeded; not claim runtime storage allows these sizes. Separate predeclared dense-system refinement tested all 31 n=129..159. Old largest in combined grid and local bracket n141: W9925932,C743265,E1532660; n142 W10075100 exceeds grant. New largest n155: W9891947,C739037,E1390326; n156 W10027932 exceeds. Every old/new model result agreed; all higher tested bracket points exceed. At n155 old W12115112, so this exact new system is logically affordable where old is not. This is an exact local bracket result, not a global monotonicity assertion. No exhaustive global maximum: different coefficient patterns, signs, exponents, shapes, and available C may move these frontiers. Exact model beyond old actual frontier is not an old native result. No physically running million-event giant system merely to claim resource allowance.

## GCD division vs shifting
110 exact results, 55 matched pairs, model comparison against host gcd as independent oracle. Proof in PROOFS.md. E4 Euclid uses divmod+Get; E4 binary Stein uses and(,1), shr and shl for common factors, comparisons/subtractions. Sampled widths 1,2,4,8,16,32,64,128,256,512,1024; deterministic equal, near, one, powers-two, consecutive Fibonacci. 
| Family at 1024 bits (logical) | Euclid W/C/E | Stein W/C/E |
|---|---:|---:|
|equal odd|15615/11/27|12658/14/33|
|Fibonacci|14711865/762570/14757|11546850/1143593/34655|
|near|38388/1049/47|6649906/1059855/26652|
|divisor one|16600/1034/27|6637311/1060865/26631|
|powers-two|1585907/523/27|5290957/796163/23560|
Equal odd: Euclid W cheaper through16, shift W cheaper at sampled32+ (extra C/E). Fibonacci Euclid through32, shift W cheaper64+; no exact adjacent-width threshold inferred. Near, divisor1, powers-two Euclid cheaper all sampled widths, refuting prediction shift might win for power-two. One quotient handles large power gap; binary recursive per-bit parity tests, shifts and calls cost more. Even when Stein W wins on Fibonacci, C/E larger. Keep Euclid default for fraction reduction; choose different route only with checked theorem on profile/cost. No cost based on arithmetic bit complexity substituted for exact tariff.

## Remaining proposals/text separations
CORRECTIONS-AND-PROPOSALS.md covers all 17 corrections and three later-edition ideas only: remainder-only row, trailing-zero/strip-powers helper, multiply-accumulate. No price or edition decision made. Actual candidate E4 peer keeps full mul emission range for zero factor despite corrected T10/T11 choice, a source-observed record distinction, not a value or tariff failure. Peer full record correctness, exact fresh formation naming, unpaid transitions/cuts and compiled correspondence NOT RUN. 

## Actual physical replay, final reconciliation
**187/187 initial purchases** (81 old E3, 106 new draft-peer E4) agree on return, paid W/C, cumulative pair and committed event count. All five independent q299 hand prices verified; HAND-PRICE-REVIEW.md. Exact per-start hashes and actual results in NATIVE-RUNS*.jsonl.
**Continuation:** 2157 distinct remaining E4 keys, 1190 successful, 1 fatal heap-cap, 966 NOT RUN-budget at 360.758s active (last bounded request finished, queue wait excluded). No retries or changes to expected values. **Priority pass:** 229 previously unlaunched widths/GCD keys, 201 successful, 19 NOT RUN-frontier (E>20000 or input limit), 5 incomplete heap aborts, 4 draft-peer error-code frames, 113.865s active. Original NOT RUN-budget records retained and only explicitly unlaunched ones superseded for final coverage. No earlier failure retried. 
   
Final E4 coverage over all 2258 originally modeled starts plus five separate primitive starts:
| Group | matched | fatal incomplete | peer error | NOT RUN |
|---|---:|---:|---:|---:|
| Integer panel |500|0|0|0|
| Fraction panel |499|1|0|0|
| Linear system panel |243|0|0|257 budget|
| Polynomial panel |20|0|0|480 budget|
| Integer curves |100|0|0|0|
| Fraction curves |20|0|0|0|
| System curves |6|1|0|8 frontier|
| Polynomial curves |4|2|0|7 frontier|
| GCD cases |100|2|4|4 frontier|
| Primitive examples |5|0|0|0|
| **Total E4** |**1497**|**6**|**4**|**756**|
Plus 81 old actual successes = 1578 matched physical purchases. No completed result or invoice discrepancy; the ten actual nonpasses are failures to produce normal records and not passes. Exact model remains the only evidence for 737 panel cases never launched, and the six resource failures. 
   
Fatal incomplete: fraction 0624-harmeach, system dense-16, polynomial square-6 and square-8, gcd-256-powtwo-1 and gcd-512-powtwo-1 each peer EOF before frame and exit −6, JavaScript heap allocation failure (diagnostics retained). The peer's fixed heap/trace cost matters independently of the logical W allowance. Four different GCD keys gcd-512-fib-1, gcd-512-near-1, gcd-512-one-1, gcd-1024-fib-0 returned peer serve code 9; that is the peer's exception-frame path. These are actual peer errors, not a timeout and not a mathematical false return. Framed raw byte lengths and SHA retained, exact exception text not retained by the frozen stream reader; precise cause UNSURE, do not infer stack overflow or blame arithmetic. No retry or weakening of limit. 19 frontier skips obeyed fixed predicted event/input cap. Old full 2000 native replay NOT RUN except the original selected 81 and earlier bound native/model deliveries; all 2000 both-arm exact model prices/results checked.
   
Every model/native input byte hash bound in ledgers; native actual uses same frozen documents for original and expansion. E4 full curve physical successes include 1536-bit affordable fraction family (and 2048 exact higher grant); upper dense/polynomial capacities are model price evidence only, intentionally not physical executions. Exact coverage in FINAL-COUNTS.txt, per-case outcomes in original/continuation/priority ledgers, separate frozen scheduling, cap and input hash logs. Shared lock bounded batches; no overlap, queue waiting excluded from active limits. No full E4 byte oracle; actual parsed old/new record values, paid sums, cumulative and commit count only. No use of results as accepted evaluator or installed source.
