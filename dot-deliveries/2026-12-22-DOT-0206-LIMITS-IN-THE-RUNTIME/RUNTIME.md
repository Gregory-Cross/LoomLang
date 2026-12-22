# Defensive desk audit: runtime holders, allocations, records and live receipt

**INFERENCE — PARTIAL, source only.** The runtime checks grant settlement before physical publication, separates pool and ticket ownership, stages borrowed tuple fields until Commit, and does not equate failed transport with a completed observation. This is not a proof of C memory safety. Generated image/frame extents, lawful scheduling, decoded array lengths, pointer lifetimes and platform interfaces remain premises. No native build, source execution, fault-plant replay, unsafe-input construction or memory-fault reproduction. The complete smallest-unsafe-start component is NOT RUN. Arithmetic/natural internals and child ingress are covered separately by the parent team.

SOURCE abbreviations: R = compiler/m2/runtime/a1_runtime.c; H = compiler/m2/runtime/a1.h; P = compiler/m2/runtime/a1_records.c; L = compiler/m2/runtime/live.c; LH = compiler/m2/runtime/live.h. All references at the sealed public pin. BOUNDED means a source-local check or induction under stated lawful-array/ownership premises; BOUNDED BY THE GRANT is a logical accounting argument, not a RAM guarantee. OPEN means missing proof. Development plants excluded from ordinary route. A live tag/count does not itself confer valid C pointer provenance.

## 1. Logical and physical distinctions

SOURCE R11 asserts eight-byte size_t; H6 limits prefix/visit/formed/activation to 2^62−1. H19–40 defines flexible slots and separates kind from arity; refs is the owner count while LIVE and the slot cursor while DYING. H42–58 separates cells, tickets, producers and activation frames; a tail jump can reuse a frame for a fresh activation. H63–72: compound content records hold names, not blocks. R167–194 compares kind/tag/arity and ordered child identities; a hash only chooses a chain. H176–178 and R85–92: development quarantine aids diagnostic checking; production frees immediately. R62–75's live-state inspection presupposes an allocated header before reading it.

INFERENCE based on R78–150, 318–342, 428–459, 542–559, 626–638, 681–799, 828–895, 1043–1082, 1215–1272:
- A private block has zero owners, owns digits and borrows any child slots; cancellation expires it without decrementing borrowed children. A committed block acquires a ticket owner or an admission-pool owner. Each installed compound slot owns its child once. Transfers forward one ticket, not two. A last release clears the holder before decrementing. A dying compound keeps its still-held child slots until the iterative release loop clears each. Shared children count once per slot, not once per child identity.
- Legitimate graph is acyclic: catalogue checks back edges (R347–367); new tuple borrows already obtained children (R1046–1066). The release stack lies in the dying blocks and does not allocate. A pool block stays rooted independently from runtime tickets. Built-in none owns empty tuple in its sole slot; if rooted empty tuple already exists no second pool holder is added to it (R428–459).
- Logical content identity does not imply physical reuse: arithmetic and tuple stage fresh blocks and may find an existing name (R1013–1035,1063–1073). Full price still applies. A key owns copied natural digits (R151–160). A compound key contains only child names (H63–72, R197–220), so its persistence does not keep a physical block alive. Label strings borrowed from catalogue/static constants must outlive the run.
- The source's physical accounting is not the later logical use-once account. SOURCE docs/spec/evaluator/OWNERSHIP.md:9–24,35–53,59–72 distinguish occurrence identity, consuming, held names and private storage. TUPLE.md:9–21 distinguishes full logical price from physical sharing. CALL.md:25–34 bounds injective prepayment positions, not physical frame storage.

## 2. Table A: sizes, products, shifts, counters

| SOURCE family | INFERENCE bound / premise |
|---|---|
| Decimal clamping/deficit R12–25 | BOUNDED for valid decimal text: digit 0…9 after admission, n checked against (SIZE_MAX−d)/10 before multiplication and addition; saturation preserves affordability for representable request. Subtraction conditional on v>n. |
| Flexible block sizing R78–84 | BOUNDED: slots≤(PTRDIFF_MAX−sizeof(block))/sizeof(pointer); only then allocate header+slots·pointer. Fixed header means even empty tuple nonzero bytes. Null checked. |
| Dying cursor R118–139 | BOUNDED by induction: starts at 0 on final release, advances once per cleared slot while less than arity, expires at equality. Equality check needs this invariant. |
| Hash mixing/shift R167–183,292–297 | BOUNDED deliberate unsigned modular wrap; shift 32 < size_t bits. Equality checked separately R185–194,299–313. |
| Content flexible name slots and rehash R197–214 | BOUNDED explicit arity/product guard. Mask=length−1 of power-of-two table, doubles as 2·oldmask+1. Initial size bounded by catalogue (below); each installed mask below PTRDIFF_MAX/sizeof(pointer), so successor computation and mask+1 representable under target. Reallocation failure leaves old table. |
| Content counter R217–221 | BOUNDED: installed contents ≤ admitted entries+2 constants+one name formation per paid event; prefix and formed counters guarded by A1_LIMIT at R825,1030,1072,1218. Count's own increment unchecked; admission-bound premise necessary. |
| A1 seed array R224–256 | BOUNDED pool_count≤PTRDIFF_MAX/sizeof(pointer); 1 element if zero. Iterate entries below count. Extents of decoded arrays caller premise. |
| Catalogue table R273–290,374–398 | BOUNDED conditional on R379–381's stated input ≤8,000,000 bytes, and decoded counts each ≤ byte count. Table length max(16,next power of two ≥2count)≤2^24, at least half vacant on valid distinct items. count+1 and slots+1 representable. |
| Catalogue arrays R384–395 | BOUNDED with preceding admitted bounds and image count≤8,000,001 (R1288); n+1,n+2,slot_count+1 and fixed-size element allocations. Null pointers rejected R396–398. |
| Catalogue indices R281–289,293–313,318–341,347–367 | BOUNDED conditional on validated pool/slot segment extent: sentinel i+1 for actual i<count, first+slot cursor bounded by segment, name lookup returns actual entry index. Cursor advances after child finished. Actual segment validation belongs to ingress. |
| Pool registered R340–341,434–459,463–471 | BOUNDED each entry becomes MADE once; at most two more constants. Pool allocated n+2 at R392, reverse registered order close at R527–528. |
| Admission refs R314–342,428–437 | BOUNDED by pool/slot count and at most two constants plus one built-in child. Runtime positive increments checked separately. |
| Walk and diagnostic count R98–101,118–149,481–503,508,516–520 | BOUNDED BY THE GRANT: nonpool acquisitions per paid step at most one ticket+arity child slots, tuple w≥n+1; reads/arith w≥1, paid calls transfer without acquisitions. Aggregate runtime acquisitions≤spent.w≤SIZE_MAX. Walk counts remaining runtime holders (pool-account excluded) by visiting each live unpooled block once and each held edge once. Development fault-only counters OPEN beyond ordinary route. |
| Ticket generation R626–629,H42–46 | BOUNDED C unsigned wrap arithmetic; OPEN nonreuse uniqueness across long runs. No separate generation-ceiling check here, A1_LIMIT wider. Other holder/activation/block checks distinct. Require generation lifetime/retirement proof; no stale-address experiment. |
| Argument tables R641–679,690–731 | BOUNDED by induction depth≤set_count, used≤position_count; k≤position_count−used and depth not at limit before reserve; pop restores offset and assumes matching nonempty set. Site/cell extent external. CALL.md:33 gives separate logical bound on assigned positions by paid work. |
| Formal/transfer arithmetic R733–761,782–799 | OPEN local frame extent proof: actual cells, formal vector and caller chain generated outside named functions. Loops j<arity rely on those extents. Ordinary call depth check R1154–1157 uses external A1_DEPTH, tail deliberately reuses frame. |
| Prefix, activation, visit, formed, published R825–843,875–895,1030–1035,1072–1074,1102–1104,1173–1175,1218,1251; P596 | BOUNDED next logical numbers by A1_LIMIT checks; record prospective +1 fits 64 bits too. Under first-stop terminal sequencing, publications ≤prefix+one refusal+final report/projection/reader records; unlisted root must enforce. No equivalence of visit and prefix. |
| Retain R1220–1227,850–852,875–878,1077–1081 | BOUNDED new ticket e.box->refs!=SIZE_MAX; each child refs≤SIZE_MAX−arity before slot retains, even repeated child all slots. Private block distinct from its borrowed child graph. |
| Simple work and wrong-kind quote R1148–1157,923–931,943–948 | BOUNDED spent.w!=SIZE_MAX before +1; x.width+y.width+1 checked before evaluating. Wrong-kind returns pool none, no digit reads. |
| Natural request/account/stage R951–995 | BOUNDED local q.w/upper q.hi heads checked against SIZE_MAX−spent, construction exact sizing must satisfy [lo,hi] premise (nat audit); a1_space plus combined size bound before reserving blocks and digits. No arbitrary grant is assumed to fit size_t. |
| Tuple sum/pair R1048–1062 | BOUNDED check each width against remaining sum headroom; n!=SIZE_MAX and sum≤SIZE_MAX−n−1 before (sum+n+1,n+1), then both against remaining account headroom and grants. |
| Commit/record pair R888–894,P289–303,348–409,446–462,548–558 | BOUNDED on checked quote/paid paths. OPEN blanket claim that all prospective record sums are covered on every unquoted nonpaid route. Keep prospective metadata tied to checked request domain or avoid unnecessary unquoted arithmetic. |
| Image scan and grounds counter R1288–1346,1385–1433 | BOUNDED image count≤8,000,001; literals≤count; ordinary small number grounds per written occurrence. OPEN generated choice_faults size_t bound before adding to unsigned grounds R1408. Verify producer premise before claiming no narrowing. |
| Record append P15–38 | BOUNDED n≤PTRDIFF_MAX−length, finite limit if set checked before addition (length≤limit invariant), cap doubles only ≤PTRDIFF_MAX/2 then need. Failed realloc leaves old allocation. memcpy requires readable n-byte source independent of reallocated storage. |
| Encoding/decimal/balance P39–70,80–94 | BOUNDED valid terminated text and ingress bounds; size_t ≤20 decimal digits, stack buffer25; escape index 0…15. remaining copy length+1 rests on valid bounded input. Borrow increment follows division by 10; small signed digit arithmetic and input grammar. |
| Record index/number arithmetic P124–180,190–223,245–251,258–276,289–336,364–369,509–543 | BOUNDED on valid frame/tree shape: next ordinals from A1_LIMIT, child positions within arity, limb print i/32 and i%32 rely on normalized digit buffer; shift ≤31. Parent/caller traversals require finite well-formed chain. |
| Transport P567–600 | BOUNDED amount≤min(length−off,1,048,576); only successful full chunk advances offset; fits DWORD. OPEN aggregate accepted uint64_t (P585) independent of launcher stream-limit evidence; no observed use of accepted in these files except increment. Record stdout independently saturates via L50. |
| Projection cursor growth/limits P658–723 | BOUNDED defaults B=4,000,000, floor(B/87)=45,977, next power 65,536; compare accesses before ++ and depth before push. Cursor capacities 16…65,536; size product fits target. OPEN arbitrary macro override range: assert/check multiplication and capacity before growth regardless of ceiling. A limit is tool refusal, not workload result. |
| Live counters L27–37,50–92,103–112 | BOUNDED saturating increment with OVERFLOWED flag; only subtract after order test, debit guarded by appropriate remainder. Legacy live_snapshot L94–100 requires external ledger extent. |
| Fixed live record L114–195 | BOUNDED cursor≤4096; char writes stop at capacity. uint64_t decimal ≤20 digits; 20-byte buffer; finite control-label lookups assume valid enum. DWORD cast of record size safe. |
| Handle parse L198–219 | BOUNDED length 1…31, valid digit and checked uintptr_t multiply/add; challenge length exactly32 in buffer33 on ordinary platform API contract. Conversion and inherited-handle provenance separate from numeric bounds. |

## 3. Table B: pointer/index families and legitimate-domain obligations

| SOURCE range | INFERENCE |
|---|---|
| R12–75 | Metadata pointers to valid NUL-terminated strings; snprintf bounded diagnostic arrays. Live header inspection requires actual allocated address; live_slot assumes i<arity from caller. |
| R78–150 | Flexible object size proved above, read/release slot via cursor induction. Caller clears owning holder and checks positive live before drop. Debug quarantine not a production pointer validator. |
| R151–220 | Key and chain iteration uses null termination; child indices <arity; matching content record arity checked. Name text immutable through close. Mask bound established by hash-array allocation. |
| R224–256 | Decoded admission/pool arrays and image nodes traversed below counts; key text and digits valid, input borrowed under pool ownership. |
| R273–313 | Text/content hash arrays allocated lengths; sentinel index i+1 to actual entry. Probes stop at vacant bucket under distinct admitted count. |
| R318–367 | Each parent slot obtains MADE child before publish; indices derive from resolved catalog labels, extent of slot segment checked by ingress premise. Acyclic traversal uses finite arrays. |
| R382–471 | All allocation pointers checked; registered range n+2; literal index from written table range-validated at R1340–1346. Actual written-literal coverage, not just in-range distinct entries, relies on generated source correspondence. |
| R475–540 | Walk loops over ticket capacity and compound slots up to arity; marked unpooled block visited once, each shared edge separately. Close depends on legitimate initialized ticket tables, live graph, no dangling production pointer. |
| R542–559,615–638 | owner validates nonempty cell, ticket index, nonempty ticket, generation, holder/activation and block identity/liveness. Correct initial cell extent and block pointer provenance still prerequisites. Clear cell and retire ticket before drop. |
| R641–679 | Pending set/position tables reserved then filled; pop requires specific earlier successful open (R666 comment), abandon checks nonempty before pop. |
| R681–731 | Child, binding, dest positions obtained from generated image; landing walks parent chain to pending ordered caller set. Check call argument tickets and distinctness, assign only after all checks. |
| R733–799 | Receive assumes preceding ordered pass; return checks outgoing owner; jump assumes checked call then old-formal release. Several destination emptiness checks development only (H7–11). Actual frame extents, no-overwrite and caller lifetime remain OPEN. |
| R801–895 | Ticket free scan capacity-bound, sentinel refusal; writes reserved ticket/cell, position witness and pending line; visits, site/dest and position pointers require generated extents. |
| R920–1088 | Arithmetic operands checked by owner; tuple verifies all field owners then borrows fields. Kind/width metadata from successful parse/form. Borrowed operands valid during Stage and printer. |
| R1090–1272 | Site, visits, literal and frame pointers rely on valid generated index. Preflight and count guards before retain. Private stages cancelled on failure. |
| R1285–1373 | Valid checks node count, tags, children's parent/position and ordering, written literal indexes. Does not build allocations or establish all actual array extents, frame/activation links or immutable metadata lifetimes. Producer evidence remains missing. |
| P15–94 | Append grows storage first then copies n bytes; JSON escape alphabet bounded; source text termination premise. Temporary decimal and copied grant strings separately owned. |
| P104–180 | ref checks nonnull; completed checks cell nonempty, ticket index, live block. Producer site and child positions rely on lawful generated/paid event; contributions assumes already paid live operands. |
| P190–223 | Pending walks lexical/caller chains; relies on finite valid links/extents (R1327 strictly increasing parent index). |
| P225–302 | Operand headers/name reads from checked event; digit witness source comes from nat routine. Wrong-kind sum guarded at R947. |
| P305–336 | Staged compound slots <arity; valid borrowed child; natural print i/32 within normalized limb buffer. |
| P348–433,446–565 | Reads prior paid argument records and context from approved frame/image. Ordered operands bounded by arity; formals/vector extent due producer. Only successful stage accesses new object publication. |
| P567–647 | Buffered line alive through synchronous send; bounded chunk reads. Every finish_line frees; pre-entry missing index saved from validated scan. |
| P681–790 | Result root nonnull/live before projection; slot checked before access, cursor≤arity and depth≤capacity on ordinary traversal. Shared values expanded per slot. Reader natural-only premise of its installed route. |
| L27–112 | Static counters and one serial child/offer premise L7–9; m1_run ledger declaration/extent unlisted. |
| L114–219 | Fixed cursor, escaped valid C strings, enum labels checked/valid by source transitions; channel parsing depends on platform API and inherited pipe. Evidence write is not itself full-capture qualification. |

## 4. Table C: lifetime/free and alias obligations

| SOURCE | INFERENCE |
|---|---|
| R78–150 | allocate_block zeroed PRIVATE owns its digit allocation but not borrowed slots. Expire clears digits and frees; development quarantine delays host release. Last live count transitions DYING before child drops; ordinary checked/cleared owners ensure still-held aliases prevent zero. |
| R151–160,539 | Natural key copies digits and owns them independently of physical block. Keys survive until close; borrowed label text still needs valid run lifetime. Failed key copy frees header (nat copy rollback separately verified). |
| R197–220,530–532 | Compound key contains only names. Rehash moves chain links before freeing old bucket array, not nodes. Private index entry can free without touching blocks; installed entries destroyed at close. Failed rehash allocation harmless fallback. |
| R224–256 | A1 seed temporary parsed value cleared if unrooted/failure; block assignment moves digit struct ownership. Key copy independent. Width failure after root registered leaves root for close. |
| R273–398,370–373 | Catalogue partial arrays free individually; c.made/literal entries merely indexing metadata, not new holders. Run pool/literal/index arrays separately close. |
| R318–342 | Private parse/width/child/content failure discards without decrementing borrowed child. Only completed reserved block gets pool ref + child refs and appended registered. |
| R415–425 | Numeral temp cleared after copy attempt; previous inserted keys remain for close. |
| R428–459 | Reused rooted empty tuple no additional pool holder. New none owns its sole empty payload slot; if a later allocation fails, earlier installed roots still close. Reverse registration order drops none before empty tuple pool ref. Borrowed runtime root/literals/none alive through pool lifetime. |
| R475–540 | Walk then close: drain dying chain, clear tickets before drop, root pools last, free literals/index/fallback/pool/names, quarantine last. No ordinary execution after close may reuse those borrowed references. Generated outer frame lifecycle OPEN. |
| R626–799 | Move, bind, receive, return/jump update holder identity without block retain/release; requires safe ordinary no-overwrite sequence and live frame storage. |
| R897–912,990–1040 | Fallback record buffer retained for later event or close. Failed arithmetic allocation under hold leaves private block/key for cancel; prior paid operand holders unchanged. |
| R1043–1082,1207–1272 | Private tuple borrows children; content key private until Commit; Commit takes child refs and transfers key, target ticket, and record ownership. HOST/cancel discards private block/key, doesn't drop fields. |
| P15–94,R841–842,1243–1272 | Each line owns buffer; temporary digit/grant text freed after append. Commit moves record pointer to pending and resets source; pending freed after transport, private record/e.reads freed on cancellation; fallback R537. |
| P691–790,591–600 | Cursor stack only borrows root-graph values; frees on exit, text buffer and decimal reader separately freed. finish_line frees output line after attempt. |
| L114–219 | Static fixed receipt buffer, no allocation; inherited pipe closed after permitted operation. |

## 5. Table D: holder/count control

| SOURCE | INFERENCE |
|---|---|
| H25,R78–99 | PRIVATE zero; installed positive live count; dying refs used as release cursor only. |
| R250–251,339–341,434–437 | One pool owner per installed block and one owner per installed compound slot, bounded at admission. |
| R852,1224 | One ticket owner per paid acquisition, checked count headroom. |
| R877–878,1077–1081 | Every slot contributes once; repeated same child conservative all-slots headroom check. Width distinct from arity. |
| R626–799 | Release retires/clears before drop; moves pass existing ticket, no increment. Generation and producer proof remain as above. |
| R118–149,504–536 | On last live count, release each child slot in order. Close counts backstop/pool teardown separately. Correct count needed to preserve C pointer lifetimes. |
| R481–503,L53–112 | S1 walk and separately tracked acquired−released compare aggregate; saturated/negative evidence not success. Does not prove individual block counts merely by totals. |
| R843,1251,P596,L39–43,L50,L163–195 | Published record count, stdout byte count, transfer fault, and actual captured completion are distinct. |

## 6. Other host concerns and later scope

SOURCE R11/H6 establish width, but no general cross-platform ABI proof. C unsigned wrap of hash is deliberate; generation wrap uniqueness not proved. Products checked before block allocation; zero slots still fixed header; catalogue allocations use explicit +1 or fallback. Record and stage structs initialized with zero/designated fields, fields filled before publication (R318–342,428–459,1013–1035,1063–1074); generated image/cell initialization still unproved. Borrowed string and pointer lifetime, calloc zeroing assumptions, valid signed conversions, Windows handle/API return semantics and external offer/ledger declarations require platform/producer contracts. Ordinary access order does not rely on competing unsequenced writes to one scalar. Plant modes not replayed, no arbitrary-code UB claim.

SOURCE H74–88 and R1093: GET/LENGTH/CASE tags recognized but event_step currently rejects >TUPLE; R1409–1413 profile-dependent missing-operation scan. Reference PROGRAM-INPUT.md:91–110 describes A2 profiles, constants, get/length and B11; :112–128 describes E3 later forms. Image edition metadata R1288–1346 is not evidence of actual E3 runtime support. LATER: actual native GET/LENGTH, case, analysis/compare/rules or use-once correspondence unestablished by these pages. Scope the audit to implemented ordinary routes, not the entirety of later specification.

## 7. Failed allocation / refusal flow

| SOURCE | INFERENCE |
|---|---|
| R226–256,1378–1383 | A1 seed failed catalog/key/nat/block/width alloc or parse leads resource/invalid; previously registered keys/roots closed R1447–1461 and511–541. |
| R273–398,1375–1376 | Catalogue partial arrays freed via free_catalogue; run arrays separate close. Invalid names/cycles before installs make no blocks. |
| R318–342,415–471,1435–1438 | Install failed private stage discarded. Earlier successful root/keys remain registered. Catalogue arrays freed then close. Rehash allocation failure keeps chains, not a fatal stop. |
| P15–94,R897–912,1182–1205 | Failed line growth retains owned old buffer; decimal/grant temporary allocation failure flagged. Fallback record must be available for qualifying host stop after hold. Otherwise resource cancellation, not Commit. |
| R990–1040,1243–1248,1265–1271 | Nat stage failure HOST/private block/key released. Earlier paid operands still held; nat helper's detailed partial-alloc guarantee separately owed. |
| R1063–1081,1207–1272 | Tuple stage/content reserve failure private cancelled; count or preflight refusal also cancels before publication; field counts unchanged until Commit. |
| R923–928,952–989,1054–1062,1148–1157 | Work/construction refusal no settled debit; preceding paid operands survive until normal structured cleanup/teardown. Status/holds logical record is not actual physical cleanup proof. |
| P567–600,R1250–1272,1447–1461 | Short or failed output stops, no retry/rollback of paid prefix. Pending/terminal line freed. Resource/transport failure incomplete; fault invalid; explicit development injection distinguished. |
| P691–790 | Failed projection cursor/line/conversion frees temporary buffers; no qualified projected result. Correct propagation through unlisted root remains owed. |
| L114–123,198–219 | Fixed output overflow not sent. Short/failed evidence write final, pipe closed; actual consumer must require complete qualified evidence. |

## 8. Prioritised remaining proof/remediation obligations (PROPOSED)

1. Bind actual generated image array extents and frame layout to immutable source/record and prove local indexing contract before any runtime access. Node shape validation isn't storage construction.
2. Independently prove one-owner transfer, matched set pop, no-overwrites and frame lifetime for regular and tail entries even when development-only guards absent.
3. Couple each header read to lawful allocation/holder provenance. Ensure no borrowed alias consulted after final owning holder disappears; quarantine is only diagnostic.
4. Prove generation reuse/retirement cannot confuse live and stale identities, or choose a checked epoch policy. No stale-pointer demonstration here.
5. Bind decoded slot segments/counts, valid text and choice-fault counts to actual ingress storage; require producer bounds before narrowing and table products.
6. Ensure all prospective record balance arithmetic is conditional on the checked quote route (including unquoted stop handling), and clarify distinction between logical refusal and evidence resource stop.
7. Guard projection capacity growth/product independently of override configuration; document valid ceiling range.
8. Check and qualify actual full send separately from published counters; maintain aggregate/account checks and independent per-run provenance.
9. Verify physical cleanup separately from logical equality, including temporary allocations, earlier pool roots, and frame retirement in unlisted root.
10. Scope every accepted operation/profile to implemented code. No later edition qualification by metadata alone.

No smallest unsafe starts or fault-trigger sequences; actual memory behavior and reviewer acceptance NOT RUN. Ordinary healthy examples for future independent review include admitted empty tuple/none, shared immutable references and ordinary successful/refused holds. These are not constructed faults. Every bound above assumes its explicitly stated lawful-domain premises.
