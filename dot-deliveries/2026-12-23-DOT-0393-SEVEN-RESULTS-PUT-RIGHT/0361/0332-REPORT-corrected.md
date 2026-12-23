# 0332 — SEALED, corrected integers and fractions (bounded author evidence)

**Verdict (INFERENCE).** Both public E3 libraries refuse wrong shapes, including malformed command envelopes. Select guards on every exported integer operation (F), with private proved-input workers; retain the fraction library's canonicality guards and add exact multivariate command arity. Both multiply along the numerically smaller nonzero factor. All 4,943 actual authored Linux observations matched independent expected values, exact W,C and committed events; zero caps, false successes or missing observations. Independent same-Dot reader separately matched 558/558 actual observations.

**Important price changes.** Corrected mul(3,2^127) costs (4,011;565), versus old (139,537;17,552), with exactly the same new price in the other order. The opposite old order (3,521;549) was already favourable; checks add cost. Smaller factor is not universally cheaper. More surprisingly, harmonic reduction scheduling reverses: final-only is now cheaper in W at *every* sampled positive n (1..20,24,28,32,40), cheaper in C at sampled n≥2 (tie at1). Earlier repeated-reduction wins at19..40 do not carry over.

**Limits.** Run on Linux by Dot, exact regular OCaml4.14.1 workshop ELF; no compiled rule-bearing programs, installed Windows OCaml5.5.2, owner-PC run or external integration acceptance. Large harmonic and full historical price-bank reprices are model evidence, not new native results at every size. No universal claim that smaller factor always cheaper or checking always wins. All requested finite actual tests including 1,000 DISTINCT wrong and 1,000 DISTINCT right command values PER library, ten author hand prices and separate reader completed.

## 1. Exact inputs and libraries

SOURCE: public cb15f11581c51b7ef87a05d9788ffefd95e1704a, compiler/m2/editions/E3/EDITION.md. All 216 staged public named input hashes and lengths independently verified from immutable Git objects at base, workshop 53f1845667a9658a2554350943732c97b142c5a7, integers 9b032cf36734402b0066fe6e42cef836c56a6253, fractions 4152aa339e7b883517df1702ce2631219f8de61e, review 49224190e50102f079fb90483c25c8ca452975d9; INPUT_BINDINGS records each. No other repository source read for library changes.

PROPOSED: integer-F.json (27 definitions) SHA e0b0228efbfa157934af407109430b524490d54c51142861686597856c1e2500 and fraction-F.json (66 definitions) SHA 45e08491bdf73a1de220b962f34409dbb70c7325981621d7e7bb6352992ce80d. library.py constructs both from exact previous generator inputs. Deliver O old, U multiply only, E checked entry, F public-function guards+strict envelope; fraction O/M/F (M multiply only). Static syntax/B14 audit passes all seven candidate graphs, no evaluator or new tariff edit. Previously unreachable sign helper removed. fraction-F.json still holds eight definitions that main never reaches (divpp, divpn, divnp, divnn, div, checkpos, checkneg, check) and the unused declaration zsign.

## 2. Wrong shapes and choice of placement

PROOF: see PROOFS.md §1. The zrow.0(n)/zrow.1(n) carrier decodes n/−n−1; n natural, row1(0)=−1 and not negative zero. z_isnat(a) compares a to0 and accepts only order.1(empty) or .2(empty) by ruled head (non-natural Compare gives none); z_isint matches either zrow and checks actual payload. Every exported integer operation validates all actual arguments before its core, fromnat expects raw natural, check expects four signed rows. Wrong shape returns explicit option.0(empty), or 0 for check. No zero multiplication, mixed comparison, zero divisor or size bypass. Multivariate command exact tuple length must pass before Get; wrong overall command retains structural none. Unary payload is the argument itself. Fractions keep qout.1 for well-kinded zero denominator, qout.2 for wrong shape/noncanonical, qout.3 for singular, and 0 checker refusal. q_read intentionally normalizes legitimate unreduced input. Raw claimant must establish canonicality with Bézout. Internal helpers are private by documented API and called only with established carrier premises; arbitrary graph changes exposing them are outside this proof. No weakened evaluator admission.

INFERENCE: Jnat(x)=7R+K(x,0)+K(1,1), Jint(x)=9R+K(x,0)+K(1,1) on raw natural payload x, both C4. Correct multivariate envelope H(n)=5R+(1+β(n),β(n))+K(n,n)+K(1,1), 0 for unary, e.g. H2=(60,6), H4/5/6=(69,7). U uses condition only (unverified data not promised); E adds all guards+H+nR for multivariate dispatch; F adds guards+H and 5R only on ruled checker. F cheaper by 2W for each ordinary valid binary call, same for unary, 1W more for checker than E; same construction. Model totals over original 1,000 right integer starts:

| Placement | W | C | Events | Protection |
|---|---:|---:|---:|---|
| U condition only |187295|16111|31739|trusted input only|
| E checked main |338318|27770|59165|entry only|
| F public operations |337319|27770|58166|named public functions too|

Across original 1,000 wrong argument starts E/F W135833/137010, C11277 both; 100 malformed commands E/F W4336/C472 both. U NOT RUN on unchecked wrong shapes (no stated contract). Actual confirmations O/U/E/F four valid calls each and E three wrong-shape calls all passed. Recommend F despite small guard cost: independent clients may call named public functions. Fraction workers use previously validated carrier facts, no duplicate checking.

## 3. Multiply value, exact price, and where it pays

PROPOSED: preserve both zero tests; positive a,b compare numerically, choose ladder(min,1,max), tie old orientation. Ladder returns (w floor(n/d),n mod d) for d>0, so exact commutative product ab; signs/offset unchanged. Division/GCD and remainder descents are not swapped. If β(x)=max(1,bitwidth(x)), R=(1,0) and original E3 primitive row prices K,A,S,F,T, new positive-body price is 4R+K(a,0)+K(b,0)+2R+K(a,b)+8R+L(min,1,max). Old used L(b,1,a) without 2R+K(a,b); zeros unchanged. Full exact recurrence proof for L and all guard/head rules in PROOFS.md. Same helper changes signed product, denominators and cross/checker products in both libraries.

INFERENCE: actual confirmations, all values and prices match independent arithmetic:

| product | O old | U multiply only | E | F |
|---|---:|---:|---:|---:|
| 3·2^127 |139537,17552|3693,551|4013,565|4011,565|
| 2^127·3 |3521,549|3693,551|4013,565|4011,565|
| 7·8 |856,73|909,83|1086,97|1084,97|

The fixed width panel 2..16,32,64,128: for (3,2^(h−1)) body savings on both axes start at h3 (delta −57,−1), h4 −220,−13, h128 −135844,−17001. Public F vs old O (includes checks): h3 (630,52)→(746,65), h4 (825,68)→(779,69), h5 (1034,86)→(812,73): both axes save from h5 in this family. Reverse already-favourable and ties always pay 2R+K comparison. Both orders cost the same, except with a zero and a positive factor: mul(n,0) makes one test more than mul(0,n). Numeric smaller does not minimize selected bits or result widths. Exploratory after-reveal exact scan all 8128 pairs 1≤a<b≤128 found 1559 not improving both axes after swap; first by b (5,6) body (732,64)→(758,65); (7,8) body (830,71)→(883,81). Do not generalize a threshold to all numbers or optimize by tuning this bank.

## 4. Everything depending on old prices

INFERENCE: all 1270 sealed integer and 631 fraction rows repriced; old model exactly reproduces value and W,C,E beforehand, new model all correct. All 1270 new integer closed direct recurrences and 486 independent new fraction direct recurrences match the new graph meter (245 pair,98 checker,27 unary,11 raw,55 GCD,50 harmonic). No need a new primitive tariff. New guard/envelope prices and M replacement enter existing compositional price equations. Historical 0260 aggregate vs 0303 and F on same small panel below; 0260 individual old prices not available in allowed inputs, so no new per-row old direction counts.

| op | old 0260 W,C | old 0303 | U | F |
|---|---:|---:|---:|---:|
| neg |490,52|661,66|661,66|1398,118|
| size |133,26|252,14|252,14|989,66|
| add |26922,1879|13769,1087|13769,1087|43071,3453|
| sub |33292,2555|13847,1097|13847,1097|43149,3463|
| cmp |14480,846|5273,338|5273,338|34575,2704|
| mul |74673,5378|91218,7816|84634,7296|113936,9662|
| div |51983,4397|51169,4747|51169,4747|80471,7113|

F guarded and 0260/0303 unchecked are not equal contracts. Original semantic proof remains, numerical table superseded; size vs old abs presentation distinction remains.

Integer division checker (same 169 small and28 long valid claims): old both-axis cheaper36/8; F26/10. Small W less/equal/more26/5/138, C less/more49/120; long W less/more14/14, C less/more10/18. Old constant divider (51,7) at b=0 is only unchecked O/U; its general impossibility argument against *any* cheaper verifier no longer applies to the width-priced guarded divider. This F checker still costs more W and C on valid b=0 claim (proof PROOFS §4). For a=b=n>0,q=1,r=0, no multiplication involved, old D−V W saving must subtract128 and C saving16 becomes7; exact width-only threshold h≥4 both strict, h3 ties W, h1–2 W worse. The previous all-width cheaper-family claim changes; not entire cheaper regime.

Fraction Bézout checker: all 98 existing small claims still more expensive both W,C after multiplying along smaller. That is not universal. First new target1 common-factor model family (1/d+(d−1)/d, d·1/d) at 2,4,8,16,32,64,128 bits: seven W wins, no C wins. Separately frozen varied targets3/5,13/21,55/89 at8,16,32,64,128, prior O0/30 both; corrected F30/30 W wins, 22/30 both, all six both at each h≥32. Actual confirmation examples h8 target3/5 sum calculator/check (17958,1539)/(16941,1568), product (13605,1112)/(13328,1167); h32 target13/21 add (118128,13211)/(106749,12737), product (47482,4373)/(42225,4210). New cheaper on both in wider common-factor cases. Review's alternative Euclid-quotient witness is SOURCE peer finding, not implemented here; no general cost lower bound. Existing canonicality and relation proof holds, named witness not dropped.

Harmonic: all 25 prior n and both schedules yield same mathematical H_n. Complete exact model table follows. For every sampled positive n, final-only wins W; C tie at1, final wins every n≥2. At0 each still cheaper. At40 the improved final W790044 and C101057 versus corrected each2062975/216391. Mechanism: raw cross term 1·huge denominator now climbs along1, so raw accumulator benefits disproportionately. Old n13/19/20/24/28/32/40 each-wins observation is historical; new table changes recommendation for tested trusted internal folds, not public fraction canonicality. Large new costs model-only, small harmonic actual bank; peer completed former old caps but not new big harmonic. Linear solve same exact values and singular/shape behavior, model reprice all old rows and present actual checks. Old fuel-short and linked grants tied to old prices do not transfer; ten fresh actual linked hand samples correct.

| n | each old W,C | final old W,C | each F W,C | final F W,C |
|---:|---:|---:|---:|---:|
| 0 | 105,13 | 154,18 | 105,13 | 154,18 |
| 1 | 918,90 | 915,90 | 970,94 | 967,94 |
| 2 | 2767,244 | 2686,237 | 2631,236 | 2550,229 |
| 3 | 5371,459 | 4714,411 | 5118,441 | 4461,393 |
| 4 | 10866,913 | 9212,799 | 10333,873 | 8679,759 |
| 5 | 15622,1302 | 14808,1293 | 14605,1225 | 13595,1199 |
| 6 | 24647,2063 | 18595,1643 | 22495,1888 | 15973,1426 |
| 7 | 30518,2548 | 27864,2538 | 27690,2320 | 22931,2115 |
| 8 | 44497,3762 | 37442,3481 | 40164,3406 | 28816,2706 |
| 9 | 54230,4581 | 52568,4995 | 48106,4070 | 38948,3733 |
| 10 | 75692,6572 | 63916,6221 | 66258,5750 | 43875,4325 |
| 11 | 88019,7687 | 84293,8472 | 75275,6554 | 54713,5578 |
| 12 | 116046,10305 | 102313,10297 | 98748,8732 | 62207,6315 |
| 13 | 133828,11901 | 135759,13988 | 111976,9888 | 81331,8453 |
| 14 | 174477,16000 | 159502,16847 | 144708,13164 | 87641,9405 |
| 15 | 216287,20276 | 191885,20621 | 178601,16617 | 99527,10916 |
| 16 | 261430,24733 | 234938,25370 | 215829,20251 | 115718,12600 |
| 17 | 287617,27204 | 283525,30950 | 233485,21832 | 133240,14611 |
| 18 | 342394,32910 | 328961,36761 | 277268,26372 | 140914,16006 |
| 19 | 372483,35770 | 398651,44549 | 297926,28246 | 167137,18673 |
| 20 | 436519,42404 | 454507,51519 | 350720,33703 | 178954,20511 |
| 24 | 656955,64817 | 797975,93376 | 525713,51258 | 256622,30277 |
| 28 | 1007890,101919 | 1329208,159306 | 801811,80019 | 377645,45562 |
| 32 | 1425307,147067 | 2076785,254503 | 1108376,112463 | 520095,64501 |
| 40 | 2658793,283686 | 4283226,539888 | 2062975,216391 | 790044,101057 |

## 5. Actual checks and reader

INFERENCE: 4226 primary authored observations (1000 wrong +100 envelope +1000 right per library, ten hand and sixteen skew). All exact against independent Python int/Fraction semantic oracle and exact price model. Every one of 17 integer and34 fraction positions covered, minimum58/29 original cases per coordinate. Input duplicate audit supplementary freeze, no result-based selection:

| Bank | original labelled | original distinct | top-up | final distinct |
|---|---:|---:|---:|---:|
| integer wrong |1000|886|114|1000|
| integer right |1000|740|260|1000|
| fraction wrong |1000|971|29|1000|
| fraction right |1000|723|277|1000|

All 680 additional distinct top-ups actual. Original duplicates retained. Ten author hand prices independently pre-model frozen, all exact; ten linked-exact additional same-document purchases sample entry [1,0] and availability [W−1,C], all match. 27 supplemental confirmation actual, all exact. 4943/4943 author captures complete, correct value/denial and both exact debit axes plus cumulative agreement and paid event count. Zero cap, pre-entry refusal, tool error or mismatched result. 4933 unique fully archived exact documents, plus ten linked reuses. Raw actual stdout streamed 4,579,688,534 bytes, largest 31,480,059 bytes; sum child capture/parse elapsed291.692s (not lock wait). Shared exclusive slot, 1GiB address-space cap, 4.8s child and64MiB streams. Exact Linux regular ELF c2712bb7b6997cb68345c4a4b0e1208b360543e348b70e640f46e50d9c57ffad rebuilt by coordinator, source-locked same reference tree as workshop, OCaml4.14.1 Linux amd64, GCC14.2.0, Python3.12.16. No altered evaluator, physical timing not a price proof. Exact full start JSON bytes 308,125,710 verified and losslessly archived under ARCHIVES.json; per-run actual record lengths/digests and price/outcome ledgers. Raw event stdout not retained wholesale; replay using exact inputs and executable.

Independent same-Dot reader (READER.md, reader/): 10 distinct wrong shapes per EVERY public argument coordinate, 510 total (170 integer/340 fraction), 45 envelope controls, three hand price probes. 558/558 actual expected result/W,C/events, 555 denials, zero cap. Two of three initial independent hand prices exact; one omitted one local subject read, preserved original and correction W87→88/E18→19, matches actual/model. No negative-zero confusion, no participation in implementation. This counts as independent author-side review, not external integration acceptance.

## 6. Review correction checklist

- 0303 shape gap: guarded all exported ops; legal but wrong types return explicit none, not plausible integer/order/tuple.
- 0303 checker wrong-shape answer: canonical 0 now guaranteed for funded wrong input under command; valid claim theorem retained.
- 0303 cheaper family not full regime: revised a=b threshold h≥4, no universal checker claim.
- 0303 head dispatch price nit: explicit 16 ordered heads and zero-divisor priority PROOFS §4, closed recurrence; unused sign removed.
- 0303 product asymmetry: implemented smaller factor, both orders actual; cost exceptions recorded.
- 0310 checking/computing sentence: restricted small98 observation retained; new common-factor evidence wins, not universal. Peer quotient witness and explicit scale witness not rewritten here, source review evidence only; next experiment.
- 0310 handoff lesson: certificate and product order can reverse price; new harmonic crossover also reverses.
- 0310 outer command shape: extra/missing/non-tuple now explicitly denied; foreign overall tag remains none.
- 0310 uniqueness implicit m≠0: explicit in PROOFS §5. Earlier run coverage claims remain historical; new bounded author evidence separate, large harmonic model-only.
- Prior checker-v1, compiled rules, installed Windows, written type acceptance: NOT RUN or separate standing, no external acceptance.

PROPOSED: F for public library; preserve checked invariants for trusted internal workers. A price-aware choice of factor count (popcount/width awareness without new tariffs) and Euclid quotient witness at identical public checks are worth a separate frozen evaluation. Re-evaluate trusted raw accumulators after the price change. No general speed theorem, no repo writes.
