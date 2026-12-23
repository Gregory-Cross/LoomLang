# 0272 · R1 of the price/work comparison

**PARTIAL — corrected width identity and conditional per-form/run theorem; not an exact physical-work maximum.** The false inequality in 0255 line 90 is corrected for both operand orders. The old Sub sizing-loop supremum 1/3 and the shared natural-row ceiling survive. The 1,600 valid ordered width pairs, 81 invalid zero-header boundary pairs, and 6,400 endpoint-value pairs pass the corrected claims; the old inequality fails on precisely 780 pairs. We deliver all 25 E3 rows, their priced/structural disposition, source-count envelopes and proofs, and 16 small ordinary candidate starts. **The missing parts are** a uniquely specified, attained largest quotient of total physical machine work (including unlisted helpers/host costs); a re-count of the historical 18-file/47-input population (only eight C/header files are named here); a full installed document descriptor/adapter check; exact source-to-image activation and cleanup correspondence; and dynamic exceptional-family witnesses. None follows from the sealed source set. No stress or adversarial program is provided or run.

SOURCE: 19/19 public blob SHA-256 values match the card. The parent fetched the full named commit and the prior delivery's named commit into cloud scratch, then acquired individual blobs by commit:path. The independent check rehashes every acquired blob. INPUT_BINDINGS.json binds only these public paths and commits. The prior report's lines are **historical claims** to audit, not proof that unlisted helper code was read here. Notation below: E=compiler/m2/editions/E3/EDITION.md; H, N, O, R, P, B, A are respectively compiler/m2/runtime/a1.h, a1_nat.c, a1_order.h, a1_runtime.c, a1_records.c, a1_case.h, a1_analysis.h; old=0255 REPORT.md. All line numbers are physical source lines of the sealed bytes. Where the prior report cites other files, the citation is to old, not to a fresh reading of those files.

## 1. Corrected width inequality

SOURCE E:19,23,30–31,44; N:7–26; O:37–44; evaluator ADD.md Domain/price, SUB.md Domain/price. Define β(x)=max(1, ordinary binary length of value x), so β(0)=1. Let a=β(x), b=β(y), m=max(a,b), n=min(a,b), p=β(2(a+b+2)). All actual widths are positive. A zero-width header is rejected by N:9 and O:41, and is not the zero value.

INFERENCE (identities)
```
wAdd = a+b+3(m+1)+4p = 4m+n+3+4p
wSub = a+b+a+2(m+1)+4p = 3m+2+4p+a+n
wCompareDifferent = a+b+4+4p
wCompareSame = 4m+4+4p
```

The old line 90 asserted wSub ≥ 3m+2+4p+2a. Subtracting this right-hand side from the exact invoice gives n−a. Hence equality when a≤b, and strict failure whenever a>b. The corrected equality is the second displayed identity; an order-independent lower bound is wSub ≥ 3m+2+4p+2n, since a≥n. At a=2,b=1 (x=2,y=0), m=2,n=1,p=4; the actual invoice is 27 and the false bound 28. Reversing the operands gives invoice 26 and old bound 26. The source never has to infer width from a physical representation of zero in this argument.

Proof: a+b=m+n in both orders, substitute into the invoice. For addition n≥1 gives wAdd≥4m+4+4p. For subtraction a+n≥2 gives wSub≥3m+4+4p. Thus on all valid widths m/wAdd<1/4 and m/wSub<1/3 (strict). On the purely mathematical unbounded-width domain the suprema of these two quotient functions are exactly 1/4 and 1/3: take n fixed at one and m tending upward for Add, and a=n=1, b=m for Sub. Since p=O(log m), the p/m term tends to zero. These are analytic limits of tariff functions, not realizable large starts certified for a particular machine. For a fixed finite image/offer/record capacity, a supremum need not be approached.

SOURCE N:58–66 performs exactly m iterations of sizing and a+b actual operand digit reads on a reached, funded, healthy arithmetic measurement. N:81–89 fills at most β(result) rounded to words by the staged reservation; N:94–113 may take the zero shortcut or a positive-subtraction loop of ceil(a/32) words. The limiting work bounds refer to the measurement loop count, **not** all accesses. O:77–84 scans t pairs on equal widths, 1≤t≤m, and zero pairs otherwise; equality attains t=m, so the exact maximal pair-count quotient for each equal width is m/(4m+4+4p). Its symbolic supremum is 1/4, also strict. No wider machine-instruction claim.

INFERENCE (construction width): value intervals for width v≥2 are [2^(v−1),2^v−1], width one is [0,1]. Add yields width in [m,m+1], with exactly m+1 when a=b≥2; the minimum at those equal widths sums two numbers ≥2^(m−1). Sub yields width 1 if a<b; if equal widths, floor at zero and upper bound 2^(a−1)−1 (width one handled separately). If a=b+1, floor width at least one and maximum a. If a≥b+2, the least difference is at least 2^(a−1)−(2^(a−2)−1)>2^(a−2), and greatest difference less than 2^a, so width belongs to {a−1,a}. These imply cAdd≤m+1 and cSub≤a≤wSub.

No other formula in old §2 uses the false bound: the natural envelope uses p,m,a+b,ell(a),ell(m+1)≤w and c* bounds, all independently true. The source invoice, both ordinary price rows, the arithmetic interval proofs, Mbar, and conditional run theorem need no numerical change on account of this error. The stated limit argument for Sub is retained with the corrected inequality.

## 2. What is being counted, and what cannot be inferred

SOURCE old:11–25 distinguishes scalar read/write/entered-turn access counts and price. Use the same nonprinting convention here: fixed local operations, aggregate constituents, transfers by byte, zeroing, included; printer preparation (including digit witnesses), emitted bytes, external transport and time separate. Logical work/formation debit is not the physical charge. Exclude planted or faulted paths. Ordinary healthy allowance cuts included. Source-visible *loop visits* count one entered body, independent of its local operations. Let K be a single fixed dominating coefficient over each bounded local group of source accesses/turns with all below premises. Different legitimate decompositions give different K and u; "largest quotient" cannot mean a unique physical scalar unless the expansion of each aggregate/host operation, actual interpreter/generated route and reachable maxima are fixed. The exact selected-loop quotients below are well-defined. K*u/w is a conservative certificate, not a measured exact supremum. In particular we do not repeat old's gigantic numerical Ksrc as a newly proved coefficient: Q=135106 and the 13-file nonprinter count require an unlisted source population.

Named assumptions that are **not** all discharged here:
- malloc/calloc/realloc cost and requested-payload overhead bounded by fixed constants/linear requested+copied bytes; free constant per object or explicit extra cost; memcpy/memcmp bounded linearly by byte extent; strlen/strcmp by inspected string extent; snprintf bounded by local fixed numeric/text extent. Source of these library functions and actual ABI/allocator behavior NOT RUN. Retain external transport cost independently (WriteFile, _fileno, _get_osfhandle, _setmode and live publication).
- Each individual m1_nat helper omitted from the binding is an external premise: m1_nat_copy linear in requested limbs; m1_nat_clear bounded release; m1_nat_width bounded by 32 highest-word inspections after normalized limbs; m1_nat_equal bounded linear limb comparisons; m1_nat_zero constant on canonical words; m1_nat_parse at most quadratic in decimal input length; m1_nat_decimal cost separately bounded by an explicitly named conversion budget, not by successful byte count only. These are inherited or proposed premises, not rechecked bodies.
- live_allocated, live_freed, live_acquire, live_release, live_pool_close, live_walk and each other named healthy live_* bookkeeping call in R: fixed-scale access group, except live transport external. Source helper bodies are not named. Fixed layout assumptions cover host scalar fields, not actual wall time.
- a1_image supplies validated finite image dimensions; a1_root and each generated definition function must execute only the admitted ordered actions for each activation interval, at most U groups, including one ordinary call/jump edge per committed call. Transfer initializes/copies at most F+J cells per interval. Each group has the bounded local work shown below; no uncharged repeated activation. Actual generated body and image agreement NOT RUN. a1_cell_full is diagnostics, not healthy normal access counting. Offer decoder/loader cost separate Achild+Aload.
- Healthy committed/held value width and slot counts match the tariff; destination, producer, ownership, successful preflights and exactly-once release premise preserved. Only one final uncommitted allowance attempt; all other reached paid quotes commit. E3 no external interruption chosen here; broader E3 matcher not in this route. Failed allocation, transport, capacity or invalid start excluded.

These assumptions explicitly bind the mathematical theorem to callable functions and route obligations, not to a claim about production agreement.

## 3. Full ledger

Symbols (old §1 adapted): w,c event invoice; W,C initial allowances, Wp,Cp committed debits, Npaid committed events. q=β(i) for natural index; h(value)=β(value) for natural, 1 for tuple/case. j slots, s=sum h by written positions, k positive call arity, ell(v)=ceil(v/32) (v≥1), c*=actual natural result width. G bounds relevant grant/visit text; S bounds definition/occurrence/pool-name bytes; T allocated ticket-table capacity; Hs parent depth; Ds pending argument-set depth; F maximum frame cells; J maximum call arity; Z optional development-stack-helper size (zero on intended production route); ja arm count, Amax its cap. Kn,Kt previous durable natural/compound content counts, including seeded; Bt buckets. X=2+G+S+T+Hs+Ds, Zc=Bt+Kt+1. All are nonnegative except X≥2, positive widths. Define

```
bn(v)=1+Kn(1+ell(v))+8ell(v)
bt(j)=1+6j+j(S+1)+Kt(1+j)+Zc
```

SOURCE R:12–24 quote clamp, 1113–1117 sample, 1405–1411 visit, 1020–1045 first-free search and destination checks, 824–829 and 884–893 landing scans. Common envelope X in every paid row; fixed repetitions and straight-line costs in K. R:165–168 natural-key loop, N:42–47 at most ell(v) comparisons on equal limb counts, key creation R:155–160 and 1257–1264; result backing N:29–40. With named copy/width/allocator assumptions this is bounded by K*bn(v). R:172–195 hashes each slot name, checks same kind/tag/arity, compares ≤j slot names per earlier candidate. R:206–217 allocates/migrates keys and bucket array; R:1291–1310,1374–1378,1101 check, fill and acquire slot references. K*bt(j) covers those finite traversals, byte copies and proportional allocation as grouped units. No assumption of average hash-chain behavior; lookup may hit sooner. Counts intentionally overbound and double-count.

|E3 row (E line)|w,c or class|nonprinting units u (work ≤ K u)|certified u/w ceiling (not exact total max) and source path|
|---|---|---|---|
|add.natural (23)|wAdd, β(x+y)|X+p+m+a+b+2ell(m+1)+32+bn(c*)|X+64+2Kn; N:11,58–66,81–89,R:1242–1264; named width/copy assumptions|
|add.wrong-kind (24)|h(x)+h(y)+1,0|X|X; R:1164–1174,1148–1156|
|arguments.order (25)|structural|1+X+F+Ds per generated group|no local ratio; R:832–863; generated group premise|
|call.ordinary (26), both ordinary and selected self-tail|1,0|X+1+6k+k(k−1)/2+F+Z|X+1+6J+J(J−1)/2+F+Z; R:839,910–931,934–941,950–965,986–1017; group premise|
|case.form (27)|h(v)+2,2|X+bt(1)|X+8+S+Kt+Zc; R:1287–1312,B:37–39|
|choice.admission (28)|pre-entry|A0 (already in work units)|no paid event; R:1596–1808|
|choice.analysis (29)|structural|1+X+ja+T per selection group|no local ratio; A:107–165|
|compare.different-width (30)|a+b+4+4p,2|X+p+bt(1)|X+12+S+2Kt+Zc; O:39–44,77–92,R:1144|
|compare.same-width (31)|4m+4+4p,2|X+p+3m+bt(1)|same ceiling; O:77–84,87–92|
|compare.wrong-kind (32)|h(x)+h(y)+1,0|X|X; O:57–69|
|get.inside (33)|2+q,0|X+64+ell(q)|X+66; R:1327–1339,1144|
|get.outside (34)|h(t)+h(i)+1,0 (=2+q)|X+64+ell(q)|X+66; same path but no slot read|
|get.wrong-kind (35)|h(t)+h(i)+1,0|X|X; R:1329|
|length.tuple (36)|1+β(j),β(j)|X+64+ell(β(j))+bn(β(j))|X+80+2Kn; R:1343–1370|
|length.wrong-kind (37)|h(t)+1,0|X|X; R:1351|
|let (38)|structural|1+X per group|no local ratio; R:868–879,B:43–47; enclosing sweep separate|
|literal.read (39)|1,0|X|X; R:1420–1421 uses preinstalled literal site|
|local.read (40)|1,0|X|X; R:1427–1433|
|match.heads (41)|structural proposed|NOT RUN; no evidenced compiled matcher body|no local ratio; E:69, H:101–105 operation list; old:9|
|match.unmatched (42)|structural proposed|NOT RUN; unsupported compiled route|same|
|return.transfer.propagate (43)|structural|1+X+F+Ds per group|no local ratio; R:842–863,934–980|
|sub.natural (44)|wSub, β(max(x−y,0))|X+p+m+a+b+2ell(a)+2ell(c*)+32+bn(c*)|X+64+2Kn; N:11,58–66,94–113; R:1242–1264|
|sub.wrong-kind (45)|h(x)+h(y)+1,0|X|X; R:1164–1174|
|top.entry (46)|1,0|X|X; R:1405–1459,1047–1075|
|tuple.form (47)|s+j+1,j+1|X+bt(j)|X+8+S+Kt+Zc; R:1287–1312|

18 priced rows, 7 nonpaid/pre-entry rows. All charged routes have w≥1; a single terminal attempted event can debit zero, so division by its **paid debit** does not give the local invoice ratio. Separately record actual attempted work. A structural route is not a zero-cost physical path. Let/analysis release cascades accounted in the run bound. For concrete E3 source row support, H:101–105 and R:1393–1397 bind the operation tags; exact generated source is absent. E:9,26,69 describe broader ruled definitions not proved present; no matcher theorem sneaks in.

## 4. Row-envelope inequalities and largest justified quotients

INFERENCE: X/w≤X on every positive paid row. p, m, a+b, ell(a), ell(m+1), and ell(c*) are all ≤w on both natural routes. Proof: the invoice contains a+b, 4p, 2(m+1) as nonnegative summands; ell(v)≤v for v≥1, c*≤m+1 for Add, c*≤a for Sub. Then bn(c*)/w≤1+2Kn+8. Add's additional terms have ratio ≤1+1+1+2+32+(1+2Kn+8)=46+2Kn; Sub's extra two ell terms raise this to 48+2Kn. Thus old's retained X+64+2Kn is safe. Source doesn't fix an attained combined maximum of u/w, let alone K u/w. Natural bit-width terms were checked on all valid ordered width pairs and endpoint result widths with Kn=0,1,4.

Compare's unmatched-width row has no digit loop, p≤w. Equal widths satisfy w≥2m, so 3m/w≤3/2. bt(1)=8+S+2Kt+Zc. Together their ratios ≤X+1+3/2+8+S+2Kt+Zc≤X+12+S+2Kt+Zc. E:31 gives the exact denominator, source O:77–84 the separately attained maximum. The arithmetic upper bound in O:38, W≤4m+4+4·64, follows from a+b≤2m and the optional 2m surcharge, and p≤64 on the stated representable target range.

Tuple/case: h≥1 implies s≥j, w≥2j+1≥j+1 (case j=1). Hence 1/w≤1, j/w≤1, (1+j)/w≤1, giving X+8+S+Kt+Zc; directly 1+7j+Sj≤(7+S)(j+1), so even X+7+S+Kt+Zc is sufficient. Retain old conservative upper bound for consistency. For the exact **single j-slot loop** ratio the largest at a given j is j/(2j+1) on the minimum contribution row; it tends to 1/2 symbolically. At a fixed bound Jt it is ≤Jt/(2Jt+1) by cross multiplication, achieved as an invoice quotient for all-h=1 positions if that row is admitted. A case one-slot loop has j=1 and w≥3, maximum 1/3 in that local mathematical model; a slot-copy hit may skip work.

Get and Length: R:11 fixes size_t 8 bytes, R:1144 positive bits count at most 64 for arity, and natural index read under hold only when q≤β(j) and j nonzero. The index scan then uses ≤2 limbs and zero otherwise. R:1338 reads one slot on an inside result. Local get has 64+ell(q)≤64+q≤66w; c=0. Length c=β(j), w=1+c, exact allocated limb loop ≤ell(c)≤c. bn(c)/w≤1+2Kn+8, 64/w≤64; hence ≤X+74+2Kn≤old X+80+2Kn. Wrong-kind and reads have the common group, positive invoice, so ≤X.

Calls: healthy distinct producers pass every pair check; R:926–931 nested loops enumerate 0+1+...+(k−1)=k(k−1)/2, and mark k. With w=1, exact pair-loop quotient at arity k is that integer. It is increasing on positive k so largest allowed by cap J is J(J−1)/2. Actual maximal reachable k still needs image, admission and ticket premises. Linear transfer loops and fixed frame costs require their separate group assumptions. Local call price doesn't pay separately for earlier operand reads; don't count the same event twice in a run.

Largest exact selected-loop arithmetic quotients on the specified finite domain (one maximizing pair from exhaustive quotient comparison by integer cross products):
|loop|maximum count/invoice|argmax|
|---|---|---|
|Add size|40/192|a=40,b=1, or reversal|
|Sub size|40/152|a=1,b=40|
|Compare digit pairs|40/196|a=b=40, equal values|
These are rational exact, not decimal roundings. Enumeration establishes finite max on the width domain alone, not reachable host measurements. Symbolic suprema as proved in §1. For complete source groups the certified normalized upper-bound maximum is
```
Mbar = max(X, X+80+2Kn, X+12+S+2Kt+Zc, X+8+S+Kt+Zc,
           X+66, X+1+6J+J(J−1)/2+F+Z)
```
where sizes are set to independent run caps. Mbar is the maximum **of the stated ceilings**. Every other purported largest total quotient depends on missing input and access models; no new exact scalar is asserted.

## 5. Whole-run theorem, exceptional costs and assumptions

INFERENCE. Under the healthy-route and named single-function assumptions in §2, cap all image/table/text dimensions as above; pre-entry cost A0, one final unpaid reached attempt Atry, printer preparation Aprint and transport separate. Let P0 and E0 be counts of seeded blocks/slots. No price-only theorem holds at W=0: the setup comes first. Nor can an output byte cap alone bound host latency. The following is a conditional accounting theorem, not a claim of any unlimited physically reachable bad run.

Source-level startup: R:534–575 sizes arrays from supplied catalogue, slots and entries; R:526–530 sizes ordinary index table to a power of two at least 16 and ≥2*count, <4*count when 2*count>16. R:283–340 probes at most table size per successful bounded probe; each compares strings/slots/limbs bounded by supplied input sizes. R:495–516 walks each admitted acyclic element, completed nodes cached. Root-path multiplicity is bound separately by R:405–446: two pass classes each cap uncached pushes at 100000; traversed edges are at most pushes times supplied slot bound E0', cached root returns and root calls R0 extra. Thus Qroot=2·100000(1+E0')+R0+1 covers those groups, with K absorbing tests/pops. If I=offered bytes, Vs nodes, Es written edges/arms, N0 input entries/handles/choices, R0 roots, B0 initial buckets, then Y=1+I+Vs+Es+N0+E0'+R0+Qroot+B0+T+F+S. Cubic startup envelope K Y³: ≤O(Y) table probes/entries per outer lookup, probes ≤O(Y), length of each comparison ≤O(Y); natural parses ≤O(Y²) each by named premise and at most O(Y) entries/reads; setup walks, allocations and copying have no larger bound under the helper premises and generated-image shape. This is deliberately coarse, no tight coefficient established. A0=KY³+Achild+Aload. Applicable only healthy prepared input route; reader/loader bodies not here.

An entry or paid call begins each logical activation, R:1047–1055 and 1015–1017, so ≤Npaid+1 activation intervals including the initial or incomplete last. Ordinary body-route groups and frame operations each bounded by U, F, Ds, Amax, J under generated-body premise. R:839 initializes up to k positions per argument set: if U counts scalar groups (including that traversal), use old As=K(U+1)(1+X+F+Ds+Amax+T+Z). If instead U counts group **occurrences**, include maximum set width J in As:
```
As = K(U+1)(1+X+F+Ds+Amax+T+Z+J).
```
This explicit extra J avoids assuming frame F≥all pending set widths without the missing generator; if F already dominates J the old As can absorb it into K. Each group's return/let/analysis work bounded by §3, including pending scans and compare arms; sweep ≤F and abandon ≤Ds. Term As(Npaid+1) is intentionally conservative and can double-count some call work.

R:122–143 a release-loop iteration consumes one slot or pops a dying block. On healthy paths each installed block/slot terminates once, and each new block+slots ≤its committed c (natural c≥1, cases c=2, tuples c=j+1). Bound actual cascade turns by P0+E0+2Cp (loose). R:1217–1218 natural construction check precedes block allocation; other allowance checks at R:1302 and O:74. Healthy refusal does not install a new block. Terminal mark/close R:664–724 scans tickets, dying/active blocks, slots, pool holders, durable natural/compound keys and bucket array once; bound release plus end by K[1+2T+2(P0+E0+2Cp)+Kn+Kt+Bt], with fixed duplicate scans overcounted. If helper release clears arbitrary-length payload separately, include its cost in assumptions or separate term; cannot infer arbitrary allocator complexity.

Each committed w_i≥1 so Npaid≤Wp≤W. Each formation c_i≤w_i (natural width bounds, case/compare 2≤w, tuple j+1≤s+j+1, length β(j)≤1+β(j), remaining c=0), thus Cp≤Wp and Cp≤C. Summation yields
```
Work_np ≤ A0 + K Mbar Wp + As(Npaid+1) + Atry
          + K[1+2T+2(P0+E0+2Cp)+Kn+Kt+Bt]
        ≤ (K Mbar+As+4K)W + A0+As+Atry
          + K[1+2T+2(P0+E0)+Kn+Kt+Bt].
```
Add Aprint and explicitly bounded host output work for total count. With fixed independent caps, W≥1 makes this affine bound multiplicative after absorbing its constant (not when W=0). Reached terminal unfunded quote may have nonzero work: Atry covers actual route quantities before cut, not a second paid event. These formulas are algebra, so their finite substitutions cannot prove the named route assumptions.

SOURCE R:580–594,722 durable natural keys; H:87–96 and R:710–711 durable compound entries. Each committed miss constructs at least one logical cell, giving Kn≤Kn0+Cp, Kt≤Kt0+Cp (add one privately staged in cap). R:207–217 doubles B only when current count≥B, so Bt≤max(B0,2(Kt+1)) and migration peak ≤B0+3(Kt+1) pointers. Substitution gives polynomial envelope with dynamic caps, not constant multiplier independent of size. Rehash insertion total follows geometric growth; lookup chains have no similarly proved constant bound. SOURCE E:26 and R:910–931 distinct earlier producers, so for committed calls sum k≤Npaid≤W; pair checks sum k(k−1)/2≤(J−1)W/2, linear transfers paid across earlier producers, not uniform per-call quadratic check. Refusal treated separately so no double charge.

Exception ledger (mathematical size dependencies, not executable resource-pressure families):
|Block of assumptions|Growth of source-count envelope / obligation|Evidence limits|
|---|---|---|
|input/seed/loader|A0, cubic envelope in Y plus named decoding/load cost|setup not a paid step|
|durable natural lookup|Kn(1+ell(v)), local quotient depends on Kn|R:165–168; no maximum attainable key population established|
|compound lookup/migration|Kt(1+j)+Bt plus j(S+1); peak old+new indices separate|R:172–217; feasible chain extrema not established|
|ticket/parent/pending navigation|T+Hs+Ds per shared envelope|R:824–829,884–893,1031; independent allocation/image premises|
|call/frame groups|pair polynomial above, F,Z, As grouped cost|generated route absent; no largest reachable call width proved|
|zero-priced structure, unpaid final attempt and teardown|As(Npaid+1), Atry, terminal scan bound|not paid as own event, reserve/account separately|
|text/grant and printing|G,S, path/output preparation and transport terms below|logical work cannot alone establish physical throughput|
|allocator/ABI/live counters, matcher|named functions, independent costs|neither exact helper work nor ruled execution bound from this packet|

Point 4 of the card asks for the smallest witnessing program families for all purportedly unbounded quotients. This is **not established**: the symbolic terms depend on state and finite caps, and do not by themselves prove unbounded reachability on a fixed healthy target. No adverse/workload amplification recipes or executable large controls are supplied. Tiny, normal natural-operation controls are delivered below; no host-fault experiment. This is a material limitation and one reason for PARTIAL.

## 6. Printing and storage inequalities, checked scope

SOURCE P:11–13,817–819 per-line caps Dr,Dp (default 4,000,000 bytes); P:716–725 final LF and transport; R:1553–1561 sends one chosen line per event and cut if applicable; B:8–19 one let line, A:58–65 analysis enter/select or cut. A normally successful returned or ordinary cut prefix, with at most one projection, therefore has
```
bytes ≤ Dr (Npaid+1+nl+2na)+Dp,   nl+na ≤ U(Npaid+1).
```
nl,na are counts of reached let extensions and analyses. Each has at most respectively one/two successful lines, if cut replaces select. Coverage premise for per-activation group count U as before. Byte quotient not physical source-count. P:166–239 traverses callers in repeated search and parents in nested walks; for D live frames and ancestor bound Hs, O(D²+D(1+Hs)²) visits before completed positions/payload text, additional term for completed positions and text. P:80–98 prints full supplied balance text even where R:12–24 clamped quote inspects only prefix. P:241–255 bit witnesses cost per emitted digit/metadata, separate Aprint. P:847–885 traverses repeated projection occurrences, not only distinct stored value blocks. P:66–71 m1_nat_decimal body external; old:115's d ell(a) turns assumes digit-at-time conversion, cited only as conditional prior report. No exact decimal conversion implementation bound promoted. All prepared fallback lines count even if not emitted. Realloc growth at P:15–38, cursor growth at P:867–872; those alone are not a proof of old:152's concrete 32 max(...) and 14ell(...) coefficients, which depend on helper and full buffer/ABI model. Use Mrecords independent bound instead of repeating unverified coefficient. Host transport time remains separate.

INFERENCE storage under requested-payload measure, not RSS. Let sb,sk,sh,sp,sn be requested block header, natural-key header, compound-key header, pointer and name cell bytes; all fixed nonnegative for a target; 4 bytes per uint32_t limb under ordinary 8-bit byte premise. Natural formation reserves sb+4ell(c) and at most sk+4ell(c) on miss; tuple j requests sb+j sp and sh+j sn on miss; case/Compare one slot. H:26–96 fields, N:29–40 allocation, R:82–87,201–206. Assume a copy stores exactly the same canonical limb extent. c≥1 and ell(c)≤c gives Aform=max(sb+sk+8,sb+sh,sp+sn) per construction unit: natural bound sb+sk+8ell(c)≤Aform c; compound bound sb+sh+j(sp+sn)≤Aform(j+1). Source B:37–39 independently checks case header+slot+key+name+24≤200, not whole-machine memory. With C_h a current full hold construction amount and Cp+C_h≤C, retained prior formations covered by cumulative c; transient table old+new migration covered by sp(B0+3Kt0+3)+3sp(Cp+C_h), assuming no other simultaneous migration. Thus
```
Mpeak ≤ M0+Mtables+Mstack+Mrecords+Mhost+Mallocator
        + sp(B0+3Kt0+3)+(Aform+3sp)(Cp+C_h).
```
M0=seed/source/image/preparation; Mtables=ticket, visits, sets, position, subject and projection arrays from H:146–171 with actual capacity premises; Mstack=generated per-frame bound times depth (actual frame sizes not available); Mrecords=printer/decoder buffers and decimal intermediate budget; Mhost/Mallocator external. This partitions requested allocations with agreed helper extent bounds; no actual ABI/compiler stack, allocator/RSS measurement. Old:151's 64 depth and old:152's exact buffer-size coefficients not rederived from unlisted generator/converter/target. Paid C alone cannot cover already existing objects, held staging or output/storage outside logical construction.

## 7. Small controls and proof audit of old inequalities

The table below accounts for the inequalities from the old report. "Width panel" means all 1..40 ordered pairs, 0 width explicitly rejected; additional arithmetic exercises dependent counts on bounded representative data. Other nonwidth claims are proved conditionally above; a width sweep cannot test host/runtime premises.

|Old lines|Recheck/proof location|Disposition|
|---|---|---|
|23–25,41 K*u and Ksrc numeric bound|§2 function/group premises|conditional generic K; prior numeric coefficient not certified here|
|47–51 bn,bt|§3 source loops and slot/word/count assumptions|retained envelope, no exact lookup extrema|
|55–78 route-specific loop bounds|§3; N/O exact turn loops, R index/transfer/release|all paid rows audited; structural generated group/matcher gap|
|83 positive price, width/c*, bn/w, normalized all-row ceilings|§1,4 and check.py|valid width panel; envelope substitutions pass|
|85–88 Mbar and fixed target|§4; symbolic maximum of ceilings|unchanged; not exact reachable maximum|
|90 call pair, Compare pair, Add and Sub ratios|§1,4|Sub denominator lower bound corrected; remaining ratio/bound valid|
|95–103 root visit, Y cubic startup, release/terminal linear|§5|conditional; root substitution controls; missing helper bodies|
|105–106 structural group work and refused attempt|§5 explicit J allowance for fixed-count groups|qualified; no generated correspondence|
|111–115 stdout counts, ancestry traversal, decimal turn claim|§6|byte formula conditional; decimal bound unbound helper|
|119–125 cumulative debit/copy/sum and affine simplification|§5|all algebra retained; run-bound substitution passes|
|128–131 key population/resize/pair amortization|§5; second.py|algebra valid under paid miss & distinct producer conditions|
|139–146 allocation extent, case assertion and Aform|§6; check.py memory panel|conditional requested payload; each hold separately|
|149–158 stack/cursor/record cap and peak|§6 partition and explicit missing bound|peak formula conditional; concrete old record/stack coefficient not signed off|

Two families of tiny ordinary candidate starts are in TINY-STARTS.json. Family 1: unary entry with x, two ordered operands local x and literal y, primitive Add or Sub, widths ≤4, y=0 controls and both Sub orders. Family 2: same resolved AST using Compare, equal value inputs of width ≤4. All work is three plain entry/operand events of (1,0) plus displayed primitive invoice; construction only primitive c. Predicted event ordering [main.entry, main.xread, main.yread, main.op]; selected site main.op; exact requested grant total (w+3,c), after Commit (0,0) and selected debit (w,c). Source E:13–15 exact inner syntax, E:19–47 tariffs; E:49–55 funded arithmetic and paired check. No reading modes, analysis-fed operands, matcher, or interruptions. Equal references still have separately reached local/literal reads. A normal result is natural x+y or truncated x−y, or order.1(empty) for equal Compare. Tiny chosen controls expose orientation and unit price separation without stressing the machine.

**Document qualification**: the candidate file contains the full resolved inner definition/site tree, exact offered/literal values, pool contents without duplicate labels for equal values, grant, chosen profile, selection and ordinary expected record fields. It uses a neutral envelope because E3-a refers to unlisted PROGRAM-INPUT, MixA/MixB and exact descriptor files. It is an input specification for the reviewer to wrap using the actual runner, **not** a claimed byte-ready M2-offer-1 document or accepted replay. Source-specific framing, actual descriptor and checker are NOT RUN. Growth on these small families is algebraic wAdd or wSub as above, measurement m and a+b read count; equal Compare pair t=m, w=4m+4+4p. Timings and actual physical cost must be separately measured by reviewer, not inferred.

## 8. Census and finite checks

Executed commands, tool version and cap in COMMANDS.md, raw CHECK.log and SECOND.log. Independent script restores no inputs, does not import repo code, uses standard library only; input hashes seal exact source blobs.
- 1,681 header pairs, 1,600 valid, 81 invalid 0-width. Both ordered Add/Sub/Compare formula sets, all endpoint reps (6,400), exact integer ratios, checks of construction intervals, logical width and prior inequalities. False old bound occurs exactly a>b (780 pairs); corrected no failures. Representative arithmetic scan model agrees with direct numeric result width at every endpoint pair.
- 1,107 compound envelope cases, 1,681 small get/length controls, 40 arity sums, 1,920 memory algebra cases, 2,583 affine run-bound substitutions. Second serial pass: 3,280 resize algebra cases, 68,921 root-bound substitutions, 6,724 stdout substitutions, 820 call amortization controls. These are tests of inequalities, not executions of 68,921 programs.
- Distinct C/header inputs actually listed here = 8 (three .c, five .h), 3,544 physical lines, 136 lexical for/while sites in these files inclusive of inactive textual branches. Counts by source in CHECK.log; LOOP-INDEX.tsv makes the convention auditable, comments/string contents skipped, lexical sites not runtime traces. The 0255 report at line 181 says 18 C/header inputs, 186 locations, 373 checks. We cannot correct its claimed historical C/header count by inspecting the other files because the historical manifest, original loop index and those files are *not* named here. Correct the count for this delivery to eight direct C/header inputs; do not misrepresent it as a census of all transitive runtime files, or assert a historical correction of 17/19 from the review's unspecific note. The 18-file count remains unresolved pending the historical list.
- Exact model/source audits only; no native build, no installed compiler agreement, no installed descriptor binding, no real access/time maxima, no dynamic physical storage proof. Neither these bounded controls nor source formulas qualify any installed artifact. No changes to source or existing fixtures. Independent review may recalculate widths and wrap the tiny start specifications on its actual authorized evaluator.

**Verdict:** Correct line 90 to the exact asymmetric identity and order-independent lower bound in §1; previous Sub slope and Mbar survive. Distinguish arithmetic exact ratios, source-access envelopes with explicit dimensions, and external work. The pricing theorem is a conditional affine bound, not a full physical uniform ratio. Further certification requires precise generated/helper definitions and bound target model, not simply more width checks.
