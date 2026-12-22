# Revised minimal separating starts and competing record obligations (0203)

All starts below are new **PROPOSED** pen-and-paper fixtures, not frozen results. Syntax is E3 shorthand which can be expanded into the same resolved document: d entry has unary parameter x, each written node has a fresh occurrence in its definition, x means local d.x, numeral means a distinct pooled literal label for its value, repeated reads are distinct reached positions, all choices have declared counts, builtin_pool list may be empty, pool is acyclic/content-unique, admission offered handle maps to specified value, both grant members present, context export b, serial-root, named a3a (a3b only where stated), no-external-interruption unless indicated. Selection d.entry visit 1 unless stated. Context labels, reviewed descriptor and fixture binding assumed fixed; shapes not signed offers. W,C denotes grants; paid cumulative charge; avail remaining pair. L/O linked-exact/ordinary. SOURCES P/E/R and uppercase operation-page abbreviations as in DECISIONS.md. Each 0201 gap is reassessed with expanded pages; 0203 paragraphs supersede any broader prior uncertainty. No frozen results consulted.

“Record” below means distinguishing obligation slices (field names where supplied by source). Full private wire is precisely a missing premise. Alternatives are locally plausible completions, **not** asserted conforming to any unavailable inherited rule. Smallest means no additional syntax needed for the difference shown; global minimality not claimed.

## G01. Lexical and exact reader boundary (D01b)
SOURCE P15 lexical subset and E11 UTF-8 JSON LF. E110 explicitly excludes BOM on output; not explicitly input. Ordinary JSON whitespace implied by JSON; the three pages omit complete byte grammar/BOM policy.
- d(x)=x, input1, W2 C0. Valid compact UTF-8 start control; change only prepending bytes EF BB BF. Reader treating BOM ignorable: exit0, paid=[2,0], O.result=1. Strict unprefixed JSON reader: exit2, no records, root pointer, invalid leading byte. Earliest divergence at decoding. This is an interchange-policy gap, not a discovered disagreement. Recommend strict no-BOM input and explicit allowed whitespace. No parser executed.

**0203 reassessment (UNCHANGED) · SOURCE ENTRY15; OUTCOME32.** No complete byte grammar/BOM decision in added pages; both reader-policy candidates remain locally conditional. E11/P15 and output E110 unchanged.

## G02. External descriptor and identity premise (D07b)
SOURCE E9 stated digest and closed-row requirements, E11 K0/H0 labels, E116 separate bindings. Descriptor, prerequisite map and actual source/build/admission receipt unlisted; P15 labels distinct from underlying identity.
- d(x)=x, input1 W2 C0; change one context descriptor association, same program. A assumes supplied label associated to intended verified binding: result1, selected_debit=[1,0], available=[1,0]. B fails binding check: no accepted comparison (NOT an invented evaluator pre-entry ground). This is a missing start premise, not two evaluator semantics once binding is supplied. Need actual data binding, not another priced row.

**0203 reassessment (UNCHANGED) · SOURCE STORE-IDENTITY3,11,17,29; OBSERVATION29.** The new identity page distinguishes exact canonical/hash profile and logical content; the observer page calls for independent matched receipt. Neither supplies actual E3 descriptor or binding. Prior separator is missing premise, not semantic contradiction.

## G03. Exact diagnostic bytes (D11b,D69)
SOURCE E108 multiple grounds exact-count diagnostic exit2, P65 byte/pointer coordinates.
- d(x)=x, 1, W2 C0; L selection ["d","absent",0] gives two independent grounds E102. Both exit2/no records. Candidate stderr A 'pre-entry faults: 2' LF; B JSON {"fault_count":2} LF. Known count; actual text not specified here. Neither actual wire predicted.
- Duplicate W member within grant object: both refuse at repeated member closing quote, pointer /grant/W; one may emit plain coordinate/pointer, other JSON diagnostic object. E110 canonical records does not settle stderr. No real parser run.

**0203 reassessment (UNCHANGED) · SOURCE OUTCOME69,92; OBSERVATION9,80.** B20 logical report explicitly binds no serialized bytes; exact-count diagnostic and pointer value unchanged, both candidate stderr layouts still locally possible under absent wire.

## G04. Activation/commit/ticket ordinals (D14b)
SOURCE E3 visit counts reaches, activation invocation, E71 bounds separately; E59 formed ordinal begins 1, P84 machine counters older.
- d(x)=x, input1 W1 C0. Entry commits once, x Quote work refusal by1, L selected debit(1,0), avail(0,0). Visit1 each distinct site. A private slice entry activation=0, binding ticket=0, local activation=0, axis=W; B corresponding identities 1. Public/price same. Numerical activation/ticket identifiers not explicit; do not confuse visit count with activation IDs. Exact shape G09.

**0203 reassessment (REFINED) · SOURCE OWNERSHIP11,70; CALL3,13; ENTRY3.** CALL/ENTRY explicit visit numbering starts one. OWNERSHIP activation0 and made.j count0 are explicitly use-once trial; E3 formed ordinal1 is different namespace. Strong default activation0 but both candidate E3 activation IDs not settled without actual rule. Keep ordinal/cap scope OPEN.

## G05. Exact Quote read ordering (D17,D32b,D37)
SOURCE E49 both binary headers at Quote after both values and hook; E51 fund get before position; P125 before headers. No explicit later header pair order or memoization count. GET29/40/44 newly local: quote kinds/widths, funded PositionCheck obtains arity.
- d(x)=get(x,0), x=t=(1), pool includes0/1, W6 C0. Entry/local/literal 3, get3, inside result1. Candidate Quote accesses A [header(t),header(0)] vs B reversed; position check under hold, slot0 once; result retained before drop. Both paid=[6,0], L entry debit=[1,0], avail=[5,0].
- d(x)=add(x,0), x=1 W27 C1: 3 prefix, quote24/1; header order difference likewise, both result1 hit. E25 left-first evaluation of operands not a later header access order. Exact diagnostic lookup/count may be a stricter inherited rule, absent.

**0203 reassessment (REFINED) · SOURCE ENTRY16; LITERAL15; LOCAL15; CALL23; GET29,40,44; LENGTH38; ADD7.** Constant leaf quote needs no value/header/digit; actual selection after funding. For get only kinds/widths at Quote, arity from header during funded PositionCheck, not needed in quote. A/B header order in G05 still separates exact diagnostics; not logical result.

## G06. PositionCheck digit trace (D33b)
SOURCE E33–35,51: common tuple/natural quote 2+bits(i), skip body at j=0 or bits(i)>bits(j); only inside reads slot; under hold.
- d(x)=get(x,6), x tuple(1,1,1,1), j=4 binary100, i=6 binary110, W8 C0. Prefix3, quote5, outside admitted none. A reads all i digits high-to-low [i2,i1,i0], B low-to-high [i0,i1,i2], then both compare exact i against j; neither reads any slot. Both paid=[8,0]. Width3 also gives an early unequal middle digit, but earlier partial-scan candidate retired to satisfy GET44 read-value wording. Smaller revised separator for full scan order alone: j=2, i=3 (same width2), d(x)=get(x,3) with x=(1,1), W7 C0. Prefix3, quote4, outside; full i-digit order [1,0] versus [0,1], no field read. Width1 has no two-bit order to distinguish. GET44 now specifies the older G1 position check reads the value of i to decide in equal-width case. It does not specify individual digit trace order. E3 51 skips the index body in its explicit shortcut cases. No actual access tariff inferred.

**0203 reassessment (REFINED) · SOURCE GET44,83–95; E51.** GET says “reads the value of i to decide” for equal width; both non-shortcut full-digit-order examples satisfy that required value check; earlier partial-scan distinction withdrawn. E3 explicit skip stronger than old optional shortcut read. No exact digit order/short circuit by bit count. Keep residual OPEN, not missing defined route.

## G07. Length arity / width trace (D36b)
SOURCE E36,37,55, R20; named L1 now read (LENGTH5,27–42).
- d(x)=length(x), x tuple(1), W4 C1. Prefix2, length(2,1), natural1 hit, paid=[4,1]. A at Quote observes header with arity1 once and derives width; B observes kind header, separate count-read(t):1. Both A and B obtain arity from the validated header: B is a separate header-field access, not a separate arity payload/slot. Same charge/name and output; diagnostic metadata granularity differs. Minimal nonempty tuple avoids known empty. No operand backing reads, size pass, or physical-location claim; exact field read count/schema open.

**0203 reassessment (REFINED) · SOURCE LENGTH27–42,65–76,84–87.** Explicit validated header arity, bits(j), no backing/slot reads, no provisional size pass, emitted digits staged under full pair. Old possibility of separate nonheader arity source rejected within named L1 transition; residual only split header-field access, bit emission trace and exact wire. Adjust competing records to both read validated header metadata.

## G08. Natural arithmetic exact traversal (D43b)
SOURCE E53 funding/width sets; P192 a1-add-pair low-to-high left-before-right Add, E3 cites E1-d/ADD/SUB/U; ADD/SUB are now available, E1-d/U still opaque. P194 older Sub one read pass for width. No full E3 scan order locally.
- d(x)=sub(x,0), x=1 W26 C1, prefix3, widths1/1, p=4,m=1,R=1,T=16, W quote=23,C=1, result1 hit. A work-funded sizing reads (left,0),(right,0); B reversed; both once, same full hold/Stage/Commit. Distinct access records, not value. Add analogue W27 C1 quote24/1. Lean P192 Add schedule if explicitly retained, but import exact timing not rely on legacy wire.
- Control Sub W25 C0: remaining W22, W shortage1, no digit access, S={1}, D={1}, exact C deficit1; both agree. Gap only funded access or exact symbolic-deficit encoding, not arithmetic semantics.

**0203 reassessment (REFINED) · SOURCE ADD7–11; SUB18,24–37; E53.** Direct E3 citations now read: both header-only W refusal, work hold and read-only sizing before C, then Stage. SUB18 size/emission scans; no exact per-digit order. Old E1 P192 is corroboration not imported trace grammar. Same A/B funded traces differ; price and mandatory phase rule certain.

## G09. Whole private event and producer bytes (D53b,D71,D79)
SOURCE E116 A12 and REF 5275–79, E124 fragments, E118 partial field overrides. P216 publication, producer order fixed; referenced schemas opaque.
- d(x)=x, 1, W2 C0. Entry/read each (1,0); L result1, debit=[1,0], available=[1,0]. Local candidate private slice A {kind:"private-event",site:"d.entry",commit:{event_debit:[1,0]}} vs B same but commit:{debit:[1,0]}. These are proposed alternative layouts absent REF, not purported valid wire. E124 prescribes event_debit on before-quote stop, not full normal layout. Activation numbering G04. Need complete canonical grammar.
- Entry-only Commit interruption (W1 C0): only one paid event containing sibling terminal.stop; no separate stop event. E124 settles augmentation, not whole normal event inherited fields. No native claim.

**0203 reassessment (REFINED) · SOURCE ARGS21–34; CALL39–52; GET99–111; LENGTH80–87; TUPLE41–53; OUTCOME69.** Now normal logical sequences and evidence fields known on old scopes, E118 maps Hold→FullHold and overrides PairCheck flag. Must not invent extra release fragment or omit required phases. Distinguishing candidate byte layouts remain not fixed by logical grammar. E3 REF/A12 still opaque; B20 explicitly no wire.

## G10. Pending frames / origin record encoding (D68)
SOURCE E49 contrast formation receipt/binary Quote; E65 producer, R14/19 origin and payment distinct. Full shape opaque.
- d(x)=tuple(x,1), x=1 W2 C3, select second literal visit1. Entry and first local paid; second literal refuses work; no quote. paid=[2,0], final avail=[0,3]; O stop axis work; L zero debit, [0,3]. First field ref/origin/contribution1 known. A pending=[{field:0,origin:<first Commit>,reference:"n",amount:1}] vs B pending={positions:[0],origins:[<first Commit>],refs:["n"],amounts:[1]}. Both required content, distinct bytes; neither claimed actual. Binary add with same children/grant must retain first origin but no contribution amount.
- Smallest two-position pending difference; f call return separates value origin (body) from caller witness. Exact IDs and field nesting absent (R19 supplies some required fields, not full schema).

**0203 reassessment (REFINED) · SOURCE ARGS5,13,32; CALL27–31,50; LET13; TUPLE49,51; WRONG-KIND24.** Completed positions and caller activation, current position, reference and earlier paid witness explicit; ordered vector retains aliases; pending amount differs from binary under E49. Two normalized encodings still local alternatives, not actual bytes. Scope old structural empty fragments superseded by E3 delivery/let lines.

## G11. Compound text rendering and access sequence (D67b)
SOURCE E116 REF5221–46 opaque; P149 general rendering open outside frozen choice names; P131 illustrates empty/none notation, not full delimiters.
- d(x)=tuple(x,x), x=1 W8 C3 (distinct local nodes); prefix3, tuple s=2 j=2 costs(5,3). A result:"⟨1,1⟩" vs B result:"⟨1, 1⟩". Both expanded text, compact JSON preserving internal string contents. E116/P149 repeat path access, but exact private schema and punctuation unavailable. One-field/empty cannot distinguish comma spacing.
- Arbitrary choice labels allowed P15/E15 incl punctuation and empty. Need explicit label grammar and escaping, not extrapolate named examples. Natural JSON number decided.

**0203 reassessment (UNCHANGED) · SOURCE TUPLE11,53,59; GET3; RESULT15.** Notation and full content in written order not a complete compound-rendering grammar; punctuation and arbitrary choice escaping still E116 opaque REF/P149. Two comma strings still illustrative, not actual wire.

## G12. Complete holder/ticket and physical backing state (D30,D56,D74)
SOURCE E51 retain result before release; E55 reverse drop/fresh backing on hit; E122 O9 actual live holders; P216/218 joint install, transfer and unwind. Physical details opaque.
- d(x)=tuple(1), offered x=pooled t=(1), literal n=1. W5 C2: entry1, literal1, tuple3/2. Interrupt after tuple Commit, select tuple. Known paid=[5,2], outstanding=[0,0], L debit=[3,2], available=[0,0], cause only. Input x and obtained operand still live before normal drops, published result logical name t (interned true).
- A retains original t backing for destination and disposes newly allocated private stage backing on hit; B installs fresh backing for result while old backing remains for input. Both stage fresh backing, logical content/name upheld. Candidate slices destination logical=t backing=old vs backing=fresh. Exact live ticket/backing and cleanup sequence not fixed here; both must unwind actual holders and not traverse value on stop. Not an installed implementation or real memory test.
- Entry-only W0 C0 refusal: pool installed, no entry binding; number of physical pins and alias root handling unknown. A slot/edge occurrence is not automatically a separate physical owner. Need explicit holder semantics or restrict observations to logical accounting.

**0203 reassessment (REFINED) · SOURCE TUPLE21,37,47; LENGTH46,72; OWNERSHIP3,11,19–24,37,41; OBSERVATION24.** The older tuple allocation alternatives private, E55 explicitly fresh backing even on hit so find-first/no backing is not allowed if that rule applies. Both proposed A/B mapping candidates indeed stage fresh. OWNERSHIP holder is last receiver of USE-ONCE name; not actual E3 live-use ticket. Distinct physical cleanup and reference identity remain OPEN, no linear held-set projection in E3.

## G13. Resource and delivery failures (D61,D78)
SOURCE P220/222 status/first-status, E55/E128 storage/transport and private publication, E71 bounds. Host resource criteria/schema not fixed by document.
- d(x)=f(x), f(y)=y, x=1 W4 C0. Healthy entry/local/call/read commits total4, returns1. A successful callee frame allowed; B unavailable resource at preflight/transfer ends incomplete: exit4 storage, no complete return, actual last committed prefix separately recorded. Same abstract document but unspecified host premise differs; no claim two readers with same fully specified resource conditions can disagree. Exact paid prefix of B depends on whether failure before publication or after delivered call; E55 vs P218. Explicit failure preparing entry hold-stop line yields storage incomplete before pay, compared with healthy entry; only upon supplied host-failure premise. No real host fault executed.
- Need numerical bounds and deterministic failure fixture inputs; semantic value/charge not unresolved on healthy bounded starts.

**0203 reassessment (REFINED) · SOURCE OBSERVATION9,41–53,86; OUTCOME7,50–55,92; CALL23,33; MISS21.** Additional distinction of qualified memory guard, stack separately qualified, stopped-not-agreement and independent evidence of actual cause/permission/prefix/account. No E3 numeric capacity or actual stop qualification from paper. Same old healthy-vs-unavailable-host conditional separator; no new host-failure protocol.

## G14. Standing of A04 walk bounds (D75,D78)
SOURCE E104 A04 three bounds and exact count, P65 names 100,000 for legacy admission_mode offered/literal visits, reserved fresh labels, reserved-ground saturation. P111 specializes without mode. Strong lean same limits intended; A04 absent and P65's wording explicitly mode-scoped.
- Smallest in binary doubling family exceeding 100,000 visited nodes: n=1, t0=n, t_i=(t_{i-1},t_{i-1}) i=1..16; offer t16; d(x)=1 literal n, W2 C0. Offered visits 2^17−1=131071 plus literal1; t15 count65535. Fresh labels17. A carries numeric bound: exit2 walk error no records. B treats opaque A04 bound unspecified/higher, returns1 if healthy. Conditional on chosen bound; NOT claim higher bound legal or universal minimum. Need actual A04 numeric standing. Inherited schemas likewise G03/G09.

**0203 reassessment (UNCHANGED) · SOURCE GET42; LENGTH40; CALL33; OWNERSHIP70; STORE-IDENTITY60.** Metadata and logical account bounds are not A04 root-visitation caps. No new E3 actual three bounds or explicit legacy mode-held inheritance. Doubling family remains conditional; no higher bound adopted.

## G15. Failure traversal wording (D80)
SOURCE E116 expanded failure arguments and access labels; E69 committed vector through projection; P218 “Only a returned result permits value traversal” directly follows cut/interruption rule.
- Adjacent a3b extension, not needed by core ordinary root-body calls: d(x)=f(x), x tuple(1); f(y) only rule constructor pattern option.1(z), body literal1. W3 C0. Paid call unmatched, one tuple arg, held=[].
- A scopes P218 to controlled cuts/interruptions; follows E116: failure argument expanded tuple text and its one-based argument path accesses. B reads P218 globally: same failure argument text but no accesses. B cannot fulfill E116's required access reading under that scope. Thus wording tension, NOT two fully conforming records or proven same-scope conflict. Strong lean A given express failure rule. Clarify especially before rule calls. Plain core not affected.

**0203 reassessment (UNCHANGED) · SOURCE OUTCOME37–48,84; OWNERSHIP37–51; OBSERVATION33–35.** These other scoped pages also distinguish failure payload and cut; reinforce contextual reading A of P218 against E116. No direct new E3 normative amendment. B remains tension only, not fully conforming; plain root-body unaffected.

## G16. Self-tail jump eligibility vs mandate (D25b)
SOURCE E71 “Jump only to self in whole-result position ...” with S3 B09–12 unchanged. Only-if excludes other calls, not explicit iff; opaque S3 may settle.
- d(x)=call d(x), input1 W3 C0. Entry/read/call commit3, next local visit2 W refusal. A jump replaces activation, depth unchanged; B ordinary call grows depth and retains continuation. Same paid prefix, cut axis; different frame/creator records. No claim either is legal under full S3. Need mandate or expressly permitted alternatives and comparer; no recursive evaluation run.

**0203 reassessment (UNCHANGED) · SOURCE CALL13; MISS7,27; OWNERSHIP11.** Ordinary old self call fresh activation, marked pending re-entry another scope. No explicit all-eligible E3 jump mandate or byte comparer. Both competing continuation shapes conditional on opaque B09–12.

## G17. Zero-construction check class (D32c)
SOURCE E51 pairs or work-only checks, E33–35 get C0, E118 construction_affordable in PairCheck even work fails. P78 explicit WorkCheck for entry/read/call, tuple PairCheck. G1/L1 pages now read below; A09 still opaque.
- d(x)=get(x,0), x tuple(1), W3 C0. Entry/local/literal paid, get request(3,0), deficits3,0, no body/slot. A WorkCheck {work_affordable:false}; B PairCheck {work_affordable:false,construction_affordable:true}. Both work stop, no hold, no result. GET33/101–107 explicitly chose WorkCheck on prior b11 get routes; LENGTH20/31 chooses WorkCheck wrong kind, PairCheck tuple; WRONG-KIND13–14 work-only. Lean A as intended logical inheritance from named G1/L1 and E3 51; exact E3 field/schema classification not stated for every zero-C row. Not a price difference.
- Where PairCheck exists, E118 explicitly C flag even W failure, E51 preserves both deficits and work primary; no conflict from older P82 work-first phrase.

**0203 reassessment (REFINED) · SOURCE GET33,35,74,101–107; LENGTH20,31,84–87; WRONG-KIND13–14; E33,36,51,118.** B11 G1 every get route WorkCheck; LENGTH wrong kind WorkCheck, tuple PairCheck. Wrong-kind arithmetic work only, no sizing. Strong lean A WorkCheck, not simply an arbitrary choice; E3 names G1/L1 price and work-only rule, but does not expressly import every check field of older B11 or classify every C0 route. Exact same-scope E3 schema residual; don't mislabel older PairCheck semantics conflict.

## G18. Let bound_at_prefix field (D19b)
SOURCE P117/133 binder reads carry bound_at_prefix, E65 nested call supplier distinct from body payment, E38 same activation. No numerical field definition here.
- d(x)=let y=f(x) in y, f(z)=1 literal, input1 W5 C0. Order entry#1/local x#2/call#3/body literal#4/delivered let extension/local y#5. Both return1, paid=[5,0]. A local bound_at_prefix=4 (committed-event count at bind); B bound_at_prefix=5 (delivered record-prefix length, four paid event lines plus let-extension delivered before move). Both agree binding time. Strong lean A by field name/timing and E124 committed_prefix, now supported by TUPLE49 retaining binding prefix position. The prior B=3 is precisely the distinct supplier witness (CALL29), not a plausible binding time; retired. Exact field convention remains open. E65 prevents substitution of callee payment for caller witness but binding timestamp distinct. Direct literal initializer coincides for old supplier-vs-bind comparison. For the surviving count convention a smaller d(x)=let y=x in y, W3 C0 suffices: entry/local paid count2, delivered let-extension makes record-prefix count3 at move, then final read. Keep the call example to distinguish supplier identity from binding timestamp. Require definition of count and separate named supplier.

**0203 reassessment (REFINED) · SOURCE TUPLE49; LET5,13; CALL29; E124.** TUPLE requires let prefix position, LET bind after initializer return; CALL supplier is earlier caller-site Commit. Stronger inference A binding prefix count4 (E124 defines committed_prefix), B=3 is supplier not bind time and retired. Surviving encoding alternatives committed-event count4 vs delivered record-prefix count5 including let-extension. Exact E3 bound_at_prefix field's numerical convention still absent. Clarify directly instead of guessing; no general lexical order gap.

