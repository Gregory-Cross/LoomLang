# 0255 — Does the machine's work follow from the price?

**PARTIAL — conditional source-level work and storage bounds, not exact physical maxima.** The wider sealed list fills the 0251 gaps: natural width/copy/equality/printing and live-counter bodies are present (47/47 digests matched). All currently emitted E3 forms now have source-supported priced or structural rows below. A run-wide theorem follows with named assumptions and explicit size parameters. Neither a universal bound by the two Loom balances alone, nor the exact largest physical C-operation quotient is established. The source and tariff do not fix a unique expansion of C aggregate operations, library calls, or target ABI. Exact marked-loop counts are derived where indicated; remaining ratios are proved ceilings, **not asserted tight maxima**. No native work, installed code, stress program, adversarial input, resource-exhaustion experiment or production qualification was run.

SOURCE: acquired the individual public Git blobs at 7bae139e15a710fc57c1136afbb8a795c8b267cc in cloud scratch and independently verified all hashes. For brevity R means compiler/m2/runtime/a1_runtime.c; N=a1_nat.c, M=m1_nat.c, O=a1_order.h, A=a1_analysis.h, B=a1_case.h, P=a1_records.c, H=a1.h, L=live.c (all under the same runtime directory). Cpy=compiler/m2/machine/calls.py; E=compiler/m2/editions/E3/EDITION.md. Positions refer to physical source lines. INPUT_BINDINGS.json identifies all sources precisely.

## 1. Count model and applicable edition

SOURCE E:19–47 specifies the broad edition's 25 proposed rows. Cpy:104–115 requires every definition to have a root, with "rules not supported yet" at 107; P:521–522 emits empty rule-coverage manifest. Present source forms are entry, local/literal, let, call, tuple, case, add, sub, compare, length, get and (a3b) analysis, per Cpy:338–361, R:1382–1397 and A:107–165. There is no compiled match-head/unmatched-rule execution here. R:1769 also refuses scheduled stops in E3. Separate proposed E3 from the available source route and from an installed binary: installation not checked. The theorem concerns healthy, normally admitted, nonplanted execution of sealed templates, including ordinary allowance cuts; not corrupted state, physical faults, invalid documents or future missing forms.

PROPOSED source counting convention: count one unit per scalar read, scalar write and entered loop-body iteration, including every constituent of a fixed aggregate assignment, repeated positions, metadata and ledger fields. For variable-length memory transfers count reads and writes by byte, not one abstract call. Count zero initialization. Exclude all printing and its buffer preparation, including digit witnesses, provisional stop records and decimal conversion, from this first work column. Count emitted bytes separately. This is deliberately a **source-level access/iteration measure**, not actual hardware traffic, wall time or instructions. Optimization and ABI may change those. "Largest quotient" has to specify precisely which quantity is maximized.

### Symbols

- w,c = event requested work and construction; W,C = initial allowances; Wp,Cp = cumulative committed debit; Npaid = number of paid events. a,b = natural widths, m=max(a,b), p=bits(2(a+b+2)), bits(0)=1. ell(v)=1+floor((v-1)/32) for positive bit-width v. c* = exact measured constructed width. h = natural width, otherwise 1. j = tuple position count (including aliases), s = sum of argument contributions, k = number of ordered call positions.
- T = size of ticket table; Ds = maximum pending argument-set depth; Hs = maximum written ancestor-chain length; F = max cells in one frame; J = max call arity. U = maximum number of generated action groups on any one admitted logical activation's body route, including its departure but not repeated execution after a self-tail jump (new logical activation). Z = size of the development stack fill helper, zero production. These are finite image/build parameters, not the price. Cpy:765–795 computes storage bounds from frames/calls; Cpy:1127–1177 prints the actions and frame copies.
- G = full supplied length bound for decimal grant and selection visiting text; actual clamped read can stop much earlier. R:12–24 returns at size_t overflow; canonical decimal inspected on a 64-bit host need not traverse long text, unlike printed grant. S = maximum length in bytes of relevant definition, occurrence and pool-name strings. Counts G,S and T come from start/image, not solely numerical allowance.
- Kn,Kt = maximum previously installed natural-name and compound-content keys over the run, including seed. Bt = largest compound bucket array. Set X=2+G+S+T+Hs+Ds; Zc=Bt+Kt+1. These are independent ceilings, not a claim that all worst cases coexist.
- Dr,Dp = current event/record and projection successful byte caps, default 4,000,000 each (P:11–13,817–819). Use the build's actual caps. All output bounds include LF.

### Converting loop counts to read/write bounds

The table gives u = a sufficient count of data-sized visits, loop turns and fixed-call groups; the fixed multiplicities of repeated bounded loops/tests and byte accesses are absorbed in K. For compactness a term X includes all shared paths, including repeated uses of the same bounded data dimension. One may bound nonprinting work by K u, where K dominates straight-line read/write/loop-independent arithmetic, counters, fixed aggregate accesses and named host coefficients. The proof uses one fixed coefficient for the chosen source-count convention. This is not an exact physical-time multiplier.

For a deliberately very loose source coefficient in the specified scalar-access model, Q=135106 is the total byte count of 13 nonprinter runtime/helper source/header files listed in audit.py. It overcounts inactive branches and mixed-header printer parts. Use Ksrc=1024(Q+1)^(Q+2). One local acyclic executed piece has fewer than Q+1 source tokens and call sites; the bound treats fixed aggregates as at most 256 scalar members (H:26–269 and m1_nat.h), with spare factor for fixed macro expansion. Internal healthy nonprinting call groups, excluding generated call dispatch and host calls, are acyclic after cutting generated activation invocations, release loops and other explicit loops: event_step -> attempt -> arith/form/compare/choose/measure -> quote/owner/preflight/name/numeric helpers -> simple key/block/hash/counter operations; commit -> insert/retain. Separately a1_release -> drop -> release_slots -> died/expire -> clear/free; release_slots iterates an explicit stack, not recursion (R:118–153). L:27–91 live counter routines terminate in add/inc/debit. Thus depth is bounded by source token count and branching by Q; acyclic pieces are bounded by the geometric call expansion. Every size-dependent repetition cut here has a corresponding counted data visit in the table or setup/teardown. Each grouping can cover fixed repetitions and a loop's final test. For library/data transfers we explicitly include variable amounts and the following separate assumptions. This enormous static coefficient is a certificate of finiteness, *not usable prediction*; engineering should refine it via per-routine path weights. The much smaller exact loop formulas below are useful intermediate evidence.

| Named external/generated function assumption | Required premise; effect |
|---|---|
| calloc | successful zeroing/allocation of b requested bytes costs <= a0+a1 b source-equivalent accesses; object overhead bounded separately. |
| malloc | successful allocation of b bytes <= a0+a1 b; bounded object overhead, no unspecified payload initialization. |
| free | healthy release <= af per object; otherwise add allocator-state cost separately. C does not guarantee a constant. |
| memcpy / memcmp | <=a0+a1 b for b requested bytes; M:45–62 uses these. |
| strlen / strcmp | <=a0+a1(length+1), bounded by name/text widths; full grant text used in printer. |
| snprintf | fixed width numbers in ordinary validation; bounded text rendering in printer; diagnostics separate. |
| _setmode, _fileno, _get_osfhandle | successful bounded housekeeping once or per output; not Loom priced. |
| WriteFile | output bytes counted; host latency not proved. |
| live channel publication | L:114–219 fixed local buffer; OS handle and pipe calls external. |
| a1_image, a1_root, generated definition_f | healthy source's actual emitted metadata and frame/action-order premises, supported by Cpy:1127–1177,1371–1413; installed agreement NOT RUN. a1_cell_full and other diagnostic name functions have generated bodies, used by printer separately. |
| child/offer reader and image loader | wrapper/actual loader not covered by named bodies, use independent setup cost and buffer term. Compiler-time Python and check_image are not part of C evaluation; if included budget them separately. |

Take K=Ksrc(1+a0+a1+af), increasing fixed coefficients to cover all named bounded nonprinting host calls and fixed target scalar sizes. With a different allocator cost, retain its explicit separate term. No sharp maximum is claimed over unspecified physical library implementations.

## 2. Per-form work ledger and proofs

All priced rows include the common envelope X: grant inspection (R:12–24), visit and selected-site accounting (R:1405–1411,1113–1117), destination preflight up to T checks (R:1020–1045), landing ancestor walk and pending-set scan up to Hs+Ds (R:824–829,884–893). Constant owner/refcount bookkeeping is included in K. E3 literal reads are direct preinstalled site lookups (R:1420–1421); the old pool search at 1423 is not selected.

For natural content of positive width v define
  bn(v) = 1 + Kn(1+ell(v)) + 8 ell(v).
R:165–168 walks earlier keys; N:42–47 compares counts then at most ell(v) limbs (only when counts agree). A miss copies exact digits (R:155–160,1257–1264; M:45–52); N:29–40 reserves ceil-to-word storage. A hit skips key copy. Fixed allocation and per-byte/limb factors are in K. For j compound slots define
  bt(j) = 1 + 6j + j(S+1) + Kt(1+j) + Zc.
Six j against quote/slot fill/hash/key slots/field checks/commit (R:1291–1297,1310,183–186,206,1374–1378,1101). Pool-label hash reads text (R:172–176); comparisons of names use fixed pairs (R:179). Each of up to Kt earlier chain entries may compare j name slots (R:190–195). On resize, R:207–217 scans old bucket array and entries and initializes at most twice the old bucket count; K covers the constant factor and pointer bytes. On no-resize/hit the actual count is smaller. No assumed average hash behavior.

| Form (tariff E line) | Requested w,c | Sufficient u for K u nonprinting work | Variable loop lines/count | Published bytes, successful |
|---|---|---|---|---|
| top.entry (46) | 1,0 | X | R:1405–1459,1020–1045,1047–1075, one binding | <=Dr |
| literal.read (39) | 1,0 | X | R:1420–1421, shared ticket path | <=Dr |
| local.read (40) | 1,0 | X | R:725–742,1427–1433 selected holder | <=Dr |
| add.natural (23) | a+b+3(m+1)+4p, bits(x+y) | X+p+m+a+b+2ell(m+1)+32+bn(c*) | N:11 p turns; N:58–66 m size iterations, a+b digit reads; N:81–88 ell(c*) output turns, 89 at most that many trims; M:84–90 <=31 width turns; lookup R:1246 | <=Dr |
| sub.natural (44) | a+b+a+4p+2(m+1), bits(max(x-y,0)) | X+p+m+a+b+2ell(a)+2ell(c*)+32+bn(c*) | same sizing, N:94–100 compares <=ell(a) limbs when counts equal or returns zero; N:102–112 ell(a) positive-subtract turns, 113 trim <=ell(c*); R:1246–1264 | <=Dr |
| add/sub.wrong-kind (24,45) | h(x)+h(y)+1,0 | X | R:1164–1174,1148–1156; none retained, no sizing/lookup | <=Dr |
| compare.different-width (30) | a+b+3+4p+1,2 | X+p+bt(1) | O:39–44, R:1144 p bits; O:77–84 0 digit pairs; O:87–92 case+lookup | <=Dr |
| compare.same-width (31) | a+b+3+4p+1+2m,2 | X+p+3m+bt(1) | O:77–84 t pairs down to first difference or through zero, 1<=t<=m; exactly 2t digits; case even on hit | <=Dr |
| compare.wrong-kind (32) | h(x)+h(y)+1,0 | X | O:57–69 none | <=Dr |
| tuple.form (47) | s+j+1,j+1 | X+bt(j) | R:1287–1312 and compound loops above, j=0 permitted | <=Dr |
| case.form (27) | h(v)+2,2 | X+bt(1) | R:1287–1312; B:1–4; tag resolved in node | <=Dr |
| get.inside (33) | 2+bits(i),0 | X+64+ell(bits(i)) | R:1327–1339,1144 <=64 arity bit-width turns; 1335 <=2 index words when funded test allows; one slot | <=Dr |
| get.outside (34) | h(t)+h(i)+1,0 | X+64+ell(bits(i)) | R:1333–1336 skips index body at j=0 or too-wide index; otherwise index read but no slot | <=Dr |
| get.wrong-kind (35) | h(t)+h(i)+1,0 | X | R:1329 retain none; no index loop | <=Dr |
| length.tuple (36) | 1+bits(j),bits(j) | X+64+ell(bits(j))+bn(bits(j)) | R:1343–1370,1144; 1362 <=2 output limbs; whole natural-key lookup and potential copy | <=Dr |
| length.wrong-kind (37) | h(t)+1,0 | X | R:1351 none | <=Dr |
| call.ordinary (26) | 1,0 | X+1+6k+k(k-1)/2+F+Z | R:839 k initialize; 910–925 k validation; 926–929 exactly k(k-1)/2 pair checks on healthy distinct holders; 930–931 k mark; Cpy:1170–1174 copy/clear k, frame init 1134, receive 1161; R:934–941,950–965 | <=Dr |
| self-tail call (26) | 1,0 | X+1+6k+k(k-1)/2+F+Z | R:986–1017 verifies k then transfers k in two loops; reuse frame; Cpy:1158–1159 new activation at jump; overbound F,Z even when not used | <=Dr |
| arguments.order / return.transfer.propagate (25,43) | structural | <=K(1+X+F+Ds) per generated group, excluding actual slot cascade | Cpy:1153–1177; R:842–863,934–980 | no separate paid line |
| let (38) | structural | <=K(1+X) | R:868–879, B:43–47; move holder/extension | <=Dr structural line |
| choice.analysis (29) | structural a3b | <=K(1+X+ja+T), ja written arms | A:107–116 setup,133 <=ja comparisons,146 <=T ticket tests,159–165 retain then release | <=2Dr enter+select or enter+cut |
| match.heads, match.unmatched (41,42) | structural proposed | NOT IMPLEMENTED in compiled route | Cpy:107, P:521–522 | NOT APPLICABLE |
| choice.admission (28) | pre-entry | A0, see §3 | R:1596–1707,1725–1808 | not healthy priced line; diagnostics separate |

The u entries in the table intentionally count some work more than once in order to upper bound. E.g. creation of a zero subtraction skips word emission loop when truncation occurs, but the stated ceiling still covers it. Ownership cascades accounted separately. Actual work depends on state: knowing only operand widths does not tell which key hit, how many other keys were compared, or which content index grew. Construction is logical payload width/slots and not the host's heap bytes. A work/ordinary construction cut has only the reached prefix of its full-row effort, but zero debit for that event: treat it in Atry, not as a paid row.

### Ratios of the table

Common positive-price term X/w <= X. For Add/Sub each of p,m,a+b,ell(a),ell(m+1) <= w; exact c* <= m+1 for add, <= a for sub. Hence bn(c*)/w <=1+2Kn+8; fixed 32/w <=32. Summing yields a valid shared natural row ceiling X+64+2Kn. Compare p<=w, equal-width w>=2m gives 3m/w<=3/2, unequal no digit loop; bt(1)<=1+6+(S+1)+2Kt+Zc yields X+12+S+2Kt+Zc for either compare. The tuple and case have w>=j+1, so j/w<=1, Kt(1+j)/w<=Kt and Zc/w<=Zc: ceiling X+8+S+Kt+Zc including j=0. Length w>=positive width, gives X+80+2Kn. Natural-index get gives X+66 (its ell(bits(i))<=bits(i)<=w), wrong-kind and plain reads X. Call w=1, the bound polynomial is at most X+1+6J+J(J-1)/2+F+Z. There is no local ratio for zero-price structural rows.

Therefore when ceilings on the named sizes are supplied, a certified all-paid-row normalized multiplier Mbar is the maximum of
  X, X+80+2Kn, X+12+S+2Kt+Zc,
  X+8+S+Kt+Zc, X+66, X+1+6J+J(J-1)/2+F+Z
with their cap values substituted. This is the maximum of **proved upper bounds**; not the exact reachable supremum. The actual fixed target bounds many sizes (H:6 A1_LIMIT, R:11 sizeof(size_t)==8, a1_emit.py:23–24 DEPTH=64). Literal infinity is not possible on one fixed host. Symbolic size growth is not a proof that all sizes are jointly reachable on a conforming start.

Exact maxima of selected loop counts/debits: on a healthy call the distinctness pair loop is exactly k(k-1)/2, so its maximum ratio with w=1 and 1<=k<=J is J(J-1)/2. Same-width comparison has at most m pairs, attained for equal values, with corresponding exact ratio m/(4m+4+4p), while unequal widths use zero. Add/Sub sizing loop visits exactly m regardless of numerical value; its ratio for fixed widths is exactly m/w. Over symbolic positive widths without machine caps, Add measurement-loop ratio has supremum 1/4 (not attained, w>=4m+4+4p, smaller width fixed and m increasing gives the limit). Sub measurement-loop ratio has supremum 1/3 (not attained, w>=3m+2+4p+2a; fixed a and growing b gives the limit). These are maxima/suprema of **individual loop counts**, not all accesses. Finite fixed-target maximizing attainable widths need actual image/offer domain and vector constraints.

## 3. Costs without local prices

SOURCE (normal route):
* R:1596–1674 validates all nodes/children/literals/tag arms; R:1679–1692 declaration/schedule checks; R:1744–1754 checks selected site. Catalogue R:534–575 allocates and checks all entries, names, root labels. R:283–340 probes tables/compares slots; R:343–357 parses stored values; M:23–42 has nested decimal-prefix/word parsing. R:495–516 descends entry graph with explicit stack; R:405–446 walks roots; R:452–490 installs, R:580–651 installs numeric keys and rooted blocks/constants. Even numbers for unused catalogue entries get keys at R:578–594. No settled debit yet. Input preparation or image loading is not work paid by these rows.
* Cpy:1127–1177 automatic frame initialization, argument copies, receiving, transfer, normal releases and sweeps have no own price. Storage bounds from Cpy:765–795 incorporate whole live-frame chains; self-tail uses same frame, new activation after paid call (R:1015–1017). A healthy entered execution has at most Npaid+1 activation intervals including a final partial interval or allowance cut before entry; every logical activation after first comes from a call commit (R:1047–1055). Each interval executes at most U generated groups. There is no repeated structural iteration in a body except the explicit self-tail paid jump (Cpy:1158–1159); nested ordinary calls enter their own intervals. R:862 abandonment visits <=Ds own sets; generated sweep Cpy:1167 visits <=F cells per frame.
* R:122–143 release_slots pops one dying block or releases one slot per iteration. Every healthy block dies once and every owned slot releases once. If P0 seeded blocks and E0 seeded slots, all actual cascade turns together are <=P0+E0+2Cp: each newly constructed block and its slots individually count toward committed construction (natural c>=1, tuples j+1, case/compare c=2). A normal allowance cut does not allocate a new committed block: natural size/shortfall R:1217–1218 before stage R:1242; form/Compare pair checks at R:1302/O:74 before stage. Development quarantine retains already expired headers, not extra slot-release operations (R:90–95,723). Per-holder counters are fixed L:27–91. This is a cumulative charge, not a local release price. Ordinary let/analysis transfers allocate their holders from existing arrays, retaining payload before releasing source.
* R:664–683 graph walk marks non-pool blocks once, scans their slots and tickets. R:691–724 close walks tickets/pool/content map/natural keys/quarantine. Terminal work bound is a linear multiple of T+P0+E0+Cp+Kn+Kt+Bt. No attribution to last event's price.

Let I offered bytes, Vs written image nodes, Es written edges/arms, N0 all initial entry/handle/choice counts, E0' all supplied slots, R0 roots, B0 initial buckets. Bound ordinary root-path visits by Qroot=2*100000*(1+E0')+R0+1: R:412 caps uncached/pushed walks for offered+literal roots then separately reserved roots; cached children can skip push at 409–410, each entered parent has at most E0' children, pops bounded by pushes at 429–432. Use
  Y=1+I+Vs+Es+N0+E0'+R0+Qroot+B0+T+F+S.
A generous setup envelope on the supplied C source is K Y^3: shape verification visits nodes/edges with bounded strings or binary search among <=N0 choices; each natural parsing loop uses <=I input chars and <=I word turns per char, even with another parse R:586. Each table probe visits <=table size (R:292,298,337), compares at most source-provided string/limb/slot length, and O(entries+edges+roots) probes are required. Descend visits an active child and then after finishing advances slot (R:500–515); caches do not revisit completed entries. The separate Qroot term bounds expanded paths. Seeding allocations/copy, content rehash per insertion, and outer scans likewise have at most cubic polynomial envelopes in these counts. Fixed repetitions in the finite acyclic setup routines can be absorbed in K. A0=KY^3 + Achild+Aload names the unbound child decoding/host image-load cost. We do not price input as a work event.

Let Amax be maximum arm count, and
  As = K(U+1)(1+X+F+Ds+Amax+T+Z).
Nonprinting structural generated groups, frame work, return and sweep cost at most As(Npaid+1); cascade and terminal are separate. Bound the one final refused reached operation by Atry=K u for actual requested route sizes before the cut (zero if success). This is an unfunded term, not a second charge. The envelope double-counts ordinary transfer already covered by call row, intentionally safe.

## 4. Printing bytes are not printing work

SOURCE P:11–13 and 817–819 set provisional build caps Dr,Dp. P:716–725 appends LF. On success R:1481–1561 emits one chosen event line; R:1120–1135 prepares a possible-stop line but does not also emit it on a successful paid event. B:8–19 let extension is one line with no own price. A:58–65 analysis enter, select, or cut prints two lines total per reached analysis; cut loop on already-entered open subjects replaces the missing select. Future ruled matching lines are absent. Let nl,na reached let extensions and analyses. The healthy stdout bound is
  bytes <= Dr(Npaid+1+nl+2na)+Dp,
  nl+na <= (Npaid+1)U.
One unpaid attempt and terminal projection accounted. This is a ceiling, not an exact stream prediction; damaged transport/diagnostic cases excluded. L:114–219 also sends a separate fixed live record, not a priced line; P:696–712 uses chunked writes, without a host latency theorem.

Separate **printer preparation work**: P:241–255 bit witness text is generated during measurement; P:80–98 and 492–533 construct balances/context each time; P:166–239 walks pending callers/parents and positions, with nested walks at 215–223. With D live frames and Hs ancestors, each pending-list traversal has a quadratic upper in D and Hs (sum <=D^2+D(1+Hs)^2, plus scans of completed positions and supplied name text); context loops over choices at 495–500. P:15–38 buffer append grows geometrically. Both fallback and successful event line builds must be counted even when only one emitted. Projection expands each retained path (P:847–885), not each distinct mathematical value just once. P:66–71 calls M:93–118; for d decimal digits and ni remaining limb count before division i, exactly sum_{i=1}^d ni inner turns plus trim/reverse; <= d ell(a). This is data-dependent printing cost; output byte count alone does not measure it. Add independent printer budget Aprint for these traversals, decimal work and named library/host transfers; no timing predictions from successful bytes. No larger output or stress runs attempted.

## 5. Work theorem and exact limits

INFERENCE Each committed price w_i>0 (E:19–47); successful checks and commit (R:1111–1112 etc.) give Wp<=W,Cp<=C, Npaid<=Wp. Moreover c_i<=w_i for every actual charged formation: natural width <=reserve, tuple j+1<=s+j+1, case compare 2<=w, length width<=width+1; remaining forms c=0. Thus Cp<=Wp. Summing table and structural bounds plus end/setup gives
  Work_np <= A0 + K Mbar Wp + As(Npaid+1) + Atry
          + K[1+2T+2(P0+E0+2Cp)+Kn+Kt+Bt].
Hence
  Work_np <= (K Mbar+As+4K) W
          + A0+As+Atry + K[1+2T+2(P0+E0)+Kn+Kt+Bt].
This is a conditional affine source-level theorem. Under independent caps on all image/index/text/structural sizes and the exceptional final attempted-work/start costs, for W>=1 the additive constant A_fixed is <=A_fixed W, so the expression implies a multiplicative coefficient K Mbar+As+4K+A_fixed. W=0 still permits startup and an attempted event; the unqualified multiplicative theorem for entire run cannot include that endpoint. A source operation count isn't wall-time, and including printing adds Aprint; no host execution or installation is inferred.

Dependence is explicit:
- R:578–594 and 722 keep natural names beyond the originating held value (each miss paid >=1). H:87–96 and R:710–711 keep compound content keys. Thus Kn<=Kn0+Cp and Kt<=Kt0+Cp (add one staged key for precommit cap). At a successful table growth old keys fill old array; doubling makes Bt<=max(B0,2(Kt+1)); transient old+new <=B0+3(Kt+1) (R:207–217). Rehash alone can be amortized geometrically, but neither lookup has a proved uniform constant key-chain bound. Substituting dependent caps yields a polynomial run bound rather than a fixed uniform linear multiplier.
- Ticket preflight R:1031 and pending-set scan R:825 depend on generated capacities (Cpy:789–795), not the read price. Ancestor count at 886 similarly depends on resolved structure.
- For committed calls, E:26 distinct earlier paid positions across run; R:910–931 checks and assigns tickets. On a conforming trace sum k<=Npaid<=W, so sum k(k-1)/2 <=(J-1)W/2. This pays for linear transfer/copy totals, not all pair checks uniformly across J. The final refused quote and its earlier paid positions must not be counted twice. The local call price is one, but cannot drop the earlier prefix premise.
- Attached/seeded values and input metadata exist before work; records and release cost need accounting even for returns of given values that construct nothing. No meaningful pure construction multiplier for C_p=0 and whole-run memory.

Small ordinary discriminators, not scale/stress recipes: entry/read of an admitted singleton constructs zero but uses a physical holder; equal-width one-bit compare versus unequal-width compare exercises one versus zero digit-pair turns; one-argument versus two-argument call with paid positions exercises zero versus one pair check at same call price; known one-word sum hit versus ordinary new one-word sum separates key creation; (2) versus (2,2) separates one vs two retained slots, even for equal references. These isolate dimensions of the source ledger without constructing any high-pressure executable input. Abstract caps may vary, increasing the certified per-row ceilings, but **complete-run tight lower bounds and smallest reachable witnessing program families are not established**. Proving those would require a feasible family respecting actual admission, byte, frame and allowance constraints; no resource-exhaustion program construction or execution is supplied. This is the remaining qualification of point 3, not a claim of a proven unbounded physical run on the fixed host.

## 6. Memory against logical construction

SOURCE H:26–171 defines value blocks, key slots, cells/tickets/frames/arrays; N:29–40 reserves words, M:45–52 copies limbs, R:82–87 and 201–206 allocate block/content header with slots. Let sb,sk,sh,sp,sn be actual target sizeof(block), sizeof(key), sizeof(content), sizeof(pointer), sizeof(name), and scell,sticket,sproducer,sset,ssubject similarly. Target sizeof(size_t)==8 is asserted (R:11); specific full ABI not measured. Using exact-width uint32_t and 8-bit bytes as target premise, each requested limb occupies 4 bytes; do not count pointer name as label string copy (seed/input owns text).

| Formation | Requested block payload | Additional durable key on miss | Paid construction |
|---|---:|---:|---:|
| natural Add/Sub/Length | sb+4ell(c) | sk+4ell(c), even if trimmed | c>=1 |
| tuple j slots | sb+j sp | sh+j sn | j+1 |
| case / Compare | sb+sp | sh+sn | 2 |
| read, entry, get, wrong-kind, call, let, analysis transfer | no constructed backing; existing/preallocated holder storage | none | 0 |

Compare and tuple/case formation create fresh blocks even when content has a name (E:27,55, R:1287–1312, O:87–92); key miss only once. Actual result and its copy may coexist until commit. Development quarantine retains expired headers/slots (R:90–95,723) until close, but cumulative paid constructor count still bounds them; durable names remain regardless of live blocks. Let C_h be construction held in a currently staged normal event, 0 outside full hold. C_p+C_h<=C for healthy paths; c is exact positive result width or j+1. Aform=max(sb+sk+8,sb+sh,sp+sn) bounds payload per unit because ell(c)<=c and j+1=c. Add 3sp per unit for migration old/new table (previous section) plus start envelope sp(B0+3Kt0+3). B:37–39 specifically asserts case block+slot+content+name+24<=200; it is not a theorem about all allocator/record/frame memory.

Other storage classes:
* M0 covers supplied input and generated text/metadata, initial catalogue/seeded blocks and keys, temporary one-time validation arrays and parse copies; exact requested capacities R:534–557,580–595 and M:15–42. Seeded values may never be constructed in the run.
* Mtables=T sticket + Vs sizeof(uint64_t)+Dcap sset+Pcap sproducer+Ocap ssubject+scell. Dcap/Pcap allocated argument-set and position counts, Ocap open subjects (H:146–171, Cpy:765–795,1393–1399). Keep source text in M0.
* Mstack<=Dframes(sizeof(activation)+(F+J)scell+Z+Mlocal+MABI) at most 64 live frames. Cpy:1127–1135,1170–1174 initializes cells/passes; 1403–1404 development fill runs then returns, counted generously. Self-tail reuses frame; fixed local metadata/ABI per-frame overhead separate. No universal target stack bytes inferred from source.
* Mrecords separate printer scratch: P:15–38 caps line and doubles capacity; count both old/new for realloc. Fallback/event/read/pending buffers and projection's two buffers/cursor stack (P:847–895); decimal and balance temporary copies (M:93–99,111–118; P:80–92). Conservative local healthy ceiling 32 max(Dr,Dp,256)+2 max(16,Dprojection) sizeof(cursor)+14ell(amax)+2G+Mprintlocal, where Dprojection is the actual allowed projection cursor depth (and max(16,Dprojection) covers the initial allocation) (P:814–831), amax max formatted natural width including given values, G full supplied grant text, not clamped prefix. The 32 factor covers simultaneous bounded line buffers and growth duplication, with per-structure fixed overhead separately. One decimal conversion can allocate 10n+1 string and 4n temporary before appending; it does not inherit only output-byte cap. Host input/output channel buffers Mhost separate.
* Mallocator bounds real object overhead, retained arenas, alignment etc. Named assumption of bounded extra overhead per requested allocation, or independent allocator contract. Not established by sizeof or logical cells.

INFERENCE conditional requested-payload theorem, at any normal healthy cut:
  Mpeak <= M0+Mtables+Mstack+Mrecords+Mhost+Mallocator
          + sp(B0+3Kt0+3)+(Aform+3sp)(Cp+C_h).
Proof: partition live/retained allocations by the classes above. Each formation block+fresh key fits its c, and repeated slots count separately. Sum cumulative committed and current held construction; geometric table migration accounted, even with both tables concurrently. This also bounds development-retained block storage by all past formations. The peaks need not coincide; summing upper ceilings is safe. Construction *paid* alone cannot bound whole-run memory: successful entry/read can have Cp=0 but seed, tickets, frames, output buffers already exist. A statement for newly requested value backing after Commit with separate pre-existing state, current hold and work/observer/host storage is the defensible premise. Real allocator/ABI bytes and RSS remain NOT ESTABLISHED; no native assumptions verified.

## 7. Remove each exception, at what cost?

PROPOSED only; choices not adopted.

| Dependency or exception | Change and cost |
|---|---|
| Durable natural-name scans | Exact content index with a proved comparison/count bound; extra index storage and equivalence/collision-correctness proof. |
| Compound chains/migration | Bounded chains or explicit reserve covering lookup/reindex; old+new peak storage and stable name proof. |
| Ticket scan | Checked available-slot queue with retirement/holder invariant, additional metadata. |
| Pending set/ancestor landing | Direct resolved producer-position data, maintained through transfer and checked relative to reference; extra index per live holder. |
| Call pairs | Checked linear uniqueness tracking or separately proven uniqueness via ticket ownership; temporary marks/index and all-position agreement. |
| Frame/init/sweep, structural zero prices | Independent per-image size reserve or explicitly priced structural work; observer/tariff proof change if new priced row. |
| Input/seed startup | Separate ingress bound and allocated initial storage; contract for source/admission and loading. |
| Last unpaid attempt, release | Residual attempt/cleanup reserve or structural accounting; new failure/observation proof. |
| Site text and decimal grant parsing | Resolve once, maintain exact binding and balance representation; validate correspondence/header-only decisions. |
| Serialization/projection, host output | Independent byte and preparation/transport budget with exact record comparison; no codec change here. |
| ABI/allocation overhead | Bind compiler extents, target allocator/lifetime and measured physical budgets; independent qualification. |
| Rules unsupported | New explicit matcher proof, priced or bounded structural traversal and failure evidence; cannot reuse a row absent in compiled lane. |

## Executed author checks and omissions

Audit script independently rehashes 47 public inputs, enumerates 186 lexical loop locations in 18 C/header inputs (includes inactive plant/legacy and printer branches; LOOP-INDEX.tsv is a location census, not an executed trace), verifies 361 small ordinary arithmetic width-pair controls for displayed tariff/loop inequalities, 8 arities for pair-count formula and 4 small formation rows for cumulative slot accounting. It imports no repository code. LOG.txt and COMMANDS.md specify exact Python version, serial cap and command. Helpers missing from 0251 now present; no unlisted sources opened. Native timing, installed descriptor, actual physical allocator/ABI, exact largest total machine access ratios, and smallest dynamic witness-family lower bounds remain NOT ESTABLISHED. No hypothetical fault, executable pressure case, or resource-exhaustion tests. The conditional theorem and all price/constructor rows are delivered as bounded author evidence; independent reviewer must refine the coefficient and count four real healthy source paths under an agreed access convention rather than treat this proof as time qualification.
