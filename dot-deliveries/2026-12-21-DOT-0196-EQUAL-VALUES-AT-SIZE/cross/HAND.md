# Independent source-derived interning controls

**Standing.** SOURCE below means one of the 19 named input pages; INFERENCE is my independent logical derivation; PROPOSED is a hand start or model instrumentation, not a native claim. E3 = compiler/m2/editions/E3/EDITION.md; PI = reference/ocaml/PROGRAM-INPUT.md; SI = docs/spec/evaluator/STORE-IDENTITY.md. This hand sheet is frozen before comparing a store, another lane's measurements, or an evaluator result.

## Identity and boundary

| Question | Binding and distinction |
|---|---|
| Natural equality | SOURCE E3:13 gives exact low-bit-first digits for the tagged representation; PI:15 gives canonical unsigned decimal input. E3:59 gives exact digits in the durable natural key, not just its width or a summarized label. Bool, signed numbers, fractional values and redundant high zeroes are not naturals in this offer grammar. |
| Tuples | SOURCE E3:47,59; TUPLE.md:9–21. Keep the complete ordered vector of immutable field identities, with one slot occurrence per written position even when two positions hold one value. Different arity, order or final field separates contents. Empty tuple is the tuple with zero slots, never a natural or a case. |
| Cases | SOURCE E3:13,27,59; CASE.md:23–27,75–90. Use resolved declaration plus alternative plus complete payload. Within a single admitted offer, a name denotes only one declaration/count; one cannot distinguish two counts for one re-used name in a valid start. An empty payload still occupies one case slot. Both ordinary and builtin cases have contribution one, which therefore is not evidence of identity. |
| Durable name versus backing | SOURCE E3:55 says fresh backing even on hits; E3:59 says durable keys are disjoint, a hit keeps its name and records interned=true, and the counter advances only at committed misses. PI:212–218 separates live uses, private successor, committed ledger and deliveries. INFERENCE Losing the last runtime lease does not by itself license changing a later name in this E3 model; whether/how a physical slot is reclaimed, retained or recycled without violating the durable guarantee is open from these files. A correct reformation need not return the same old storage address. |
| Seed and constants | SOURCE E3:11–13,59,126. Every catalogue natural is seeded, even if unused at runtime; check catalogue uniqueness independently of roots. Install the rooted compound closure (offer, literals, reserved roots), preferentially reuse rooted equal empty tuple and option.0(empty), otherwise install their separate builtin names. A catalogue zero uses only ["canonical","natural-zero"] even in child keys. With no seed, the first computed zero is a normal numbered miss. |
| Hit/tariff/control | SOURCE E3:25,27,36,38–40,46–55,59,118,120–124 and LINKED-EXACT.md:3–7. Re-obtain and charge each operand in order; the formation pays the full quote on a hit. Before a successful Commit, a hold/Stage cannot promise a new name or consume the miss ordinal. Selected-Commit sampling reports the actual debit and immediate remaining allowances; a cut/unreached selection buys (0,0) and final available. A linked observer's unchanged sample does not by itself witness private hit identity. |
| Separate hash-addressed store | SOURCE SI:17,22–35 concerns a named content-record profile, not E3 allocator buckets; it explicitly forbids merging unequal known contents solely because a digest agrees. RULES-STORE.md:9,19,23–34 also leaves bytes/physical layout open. INFERENCE Toy routing below is a functional table test using deliberately supplied bucket placements (including constant or spread), never a search against a real hash/digest or a source-targeted test. A collision-handling implementation of the toy table continues to compare disjoint structural contents; it does not claim to adopt the SI collision-refusal protocol for a different store. |
| Record exactness | SOURCE E3:110,116–128, BYTE-CASES.md:3 and the named Stop11/12 byte examples constrain lexical form and selected complete projection/stop subsets. REFERENCE.md:3,10,13–16 points to missing implementation and probe details. INFERENCE The records below are exact logical values, debits, bindings and fields for a source-subset model, not complete native private bytes, allocator traces, storage addresses, bucket counts, or successful flush evidence. |

## H1 · Miss then same logical name after all holders leave

**PROPOSED.** Pool u=1; offered u; no reserved compound roots; unary d.p. Define a non-priced outer let k whose initializer is the inner let j. The initializer of j is t1=tuple(literal(u)); the body of j is literal(u), not the tuple. The body of k is t2=tuple(literal(u)); link to d.t2 visit 1. Both field reads are different written sites; no shared source node. Give grant [10,4].

**INFERENCE.** All paid rows and after-pairs, in order:

| Commit | Site | Request and debit | Available | Reference/formation |
|---:|---|---|---|---|
| 1 | d.entry | [1,0] | [9,4] | ["pool","u"] bound to d.p |
| 2 | d.a | [1,0] | [8,4] | ["pool","u"] |
| 3 | d.t1 | [3,2] | [5,2] | formed 1, interned false, slots [u] |
| 4 | d.v | [1,0] | [4,2] | ["pool","u"]; result of j |
| 5 | d.b | [1,0] | [3,2] | ["pool","u"] |
| 6 | d.t2 | [3,2] | [0,0] | formed 1, interned true, slots [u] |

Between 4 and 5, j's scope has closed and k holds u only. The earlier tuple has no registered program holder and is not a child of an admitted constant. The later formation therefore checks the durable-name rule independently of the real heap policy. Both formation requests use one field of width one, not a second pay-free lookup. Logical result is tuple(Nat 1); linked selected_debit=[3,2], available=[0,0]. Lexical/reachable-value peak including pinned u, empty and none is 4 unique logical values; initial three names plus one committed miss are also four, but **zero live references to the tuple** at second lookup. The identical node name does not license shared physical backing.

## H2 · Identical alternative and payload do not erase declaration, or empty-vs-nonempty payload

**PROPOSED.** Seed u=1, e=empty tuple, z=option.0(e), with e and z explicitly rooted; offer u. Declare a with one case. Return a tuple with three independently reached fields, option.0(literal e), option.0(literal u), a.0(literal e); link to the outer tuple. Grant [20,10].

**INFERENCE.** Entry spends [1,0]. Each field uses one [1,0] literal read and then a [3,2] case. Their three Commit results in order are ["pool","z"] (hit), ["formed",1] (miss), ["formed",2] (miss). The two latter differ in more than one field, but the first compared with option.0(u) isolates payload, and first compared with a.0(e) isolates just the declaration. Each case has a staged payload slot even where empty. Commit pairs after the six field events are [18,10], [15,8], [14,8], [11,6], [10,6], [7,4]. Each obtained case contributes one to the outer request [7,4]; Commit 8 names ["formed",3], interned false, slots [["pool","z"],["formed",1],["formed",2]], then [0,0]. Selected [7,4]/[0,0]. Distinct contents before the final projection are u, e, z, the two no-alias cases, and their outer tuple (peak 6 with report/result lease). Complete immutable child contents denote three ordered fields, not an unordered set or one reference repeated three times.

## H3a/H3b · Catalogue zero has its special name, a computed zero without a seed does not

**PROPOSED.** Offer u=1 and include rooted pooled e=empty. In H3a add unused catalogue z=0; in H3b omit z. Use unary d whose body is let k=length(literal e) in tuple(literal u), link to the length visit. Grant [8,3].

**INFERENCE.** Entry, literal e, length, literal u, tuple pay [1,0], [1,0], [2,1], [1,0], [3,2]. Pairs after each Commit: [7,3], [6,3], [4,2], [3,2], [0,0]. Length of empty constructs zero, with bits(0)=1 (E3:19,36). In H3a it debits the whole [2,1] but returns ["canonical","natural-zero"] with interned=true; final tuple is formed 1. In H3b length is the first miss ["formed",1], interned=false; final tuple is formed 2. Both ordinary results are tuple(Nat 1), both linked selections have [2,1] and [4,2]. Seeded and unseeded counters differ without a final result, balance or selected-debit difference. Empty tuple is the installed rooted e; none (not rooted explicitly here) uses ["builtin","none"]. At the final Commit the lexical liveness convention counts 5 distinct logical values in either offer (u, e, none, the retained zero and result tuple), not a claim about physical backing.

## H4/H5 · A miss at Hold is not a miss at Commit

**PROPOSED.** Both start exactly like the source-derived shape of named Stop11/12: offer rooted e; reserved e/none; body tuple(literal e), grant [5,2]; selection is the tuple. Hook phase differs only: after hold versus after commit. Use cause "timer".

**INFERENCE.** Entry and literal each pay [1,0], leaving [3,2]. Quote [3,2] is affordable, exactly. Hold route: committed count 2, pair [2,0], snapshot reserve [3,2], release [3,2] once, no Stage, no Commit, no advancement, linked sample [0,0]/[3,2]. Commit route: count 3, pair [5,2], no outstanding reserve; first new tuple name ["formed",1], interned=false; commit survives the scheduled stop as sibling, selected [3,2]/[0,0]. Neither scheduled stop traverses a returned value. The original published Stop11 and Stop12 complete linked projection lines and stop subobjects can be compared independently; there is insufficient input to claim a complete private byte trace.

## What a future installed experiment still owes

**PROPOSED.** Compare the complete private trace and source-bound probe with an independently observed grow/resize, full candidate comparison, durable-key lifetime, holder handoff and fresh backing. Roots and slots need separate accounting. Emitting the known name/hit Boolean without actually checking full contents or doing required storage work is not proof of execution. Choose explicit all-equal routing as a positive test adapter for an abstract injectable table only; separate non-colliding routes as a paired absence test. None of these offers instructs an installed tool how to route or reach a physical capacity.
