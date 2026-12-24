# 0661 — The certificate from the reading

**PARTIAL, checked author evidence.** The actual unchanged total E4 expression reader has its reverse theorem for ordinary definitions: every successful finite-fuel traversal gives the exact source-derived Tree witness at that fuel, under the explicit definition-wide exclusion of analysis (case_of). The ordered child forest, plain definitions and ordered plain definition list, and ordered patterns have reverse proofs. See below for higher definition/file phases and the exact shelf certificates. Full document certificate production and universal nonparser bounds are not established. No E3 change, adoption or installation.

**SOURCE** 641 individually bound paths checked before use, SHA and byte length. In isolated scratch staged exact base 9100b7f13a1c826e3015a754669834c2f6ff6947 reference tree, applied E4-only portion of last-lines-four series/7-lean.patch and then bound 0652 total-reader-e4.patch; actual E4 Decode SHA-256 491fd696de598beaf8a6d7254cbb4511ba8e542735ae394df07e366f3b2ec355, identical to 0656 bound postimage. Verified actual source members from named 0652 and 0656 delivery manifests before reuse. New proof modules are outside production reader. Prior proof modules rebuilt in scratch from exact bound bytes. One shared heavy lock, 180 sec acquisition, AS cap 8 GiB per Lean build/run (helper initial 4 GiB IR-load failure separately documented), one thread, -j1 -s65536, 80–150 sec/module. Lean 4.34.0 core only, no sorry/native_decide, only permitted axioms for the verified modules. Independent external replay NOT RUN.

## 1. Functions and successful-read certificate conditions

SOURCE: actual staged LoomE4/Decode.lean and its explicit borrowed E3 definitions, in call-dependency order with mutual recursion indicated.

| Function/dependency | Certificate of actual successful call | Standing |
|---|---|---|
| skip/readString | exact consumed/remainder string and syntax | 0656 successful remainder checked; full syntax witness OPEN |
| readValueFuel ↔ readItemsFuel/readMembersFuel; read | parsed source tree, exact remainder; prescribed recursion bound | prior full all-result bound invariance/positive recovery CHECKED; syntax-tree certificate OPEN |
| entry/declarations/defDoc | parsed fields, ordering, declared name/shape checks | actual functions used in concrete examples; universal field-tree converse OPEN |
| buildFuel/build | finite label-path and memo-state witness, exact value, budget | OPEN |
| resolve/tag/ground/rootGroundsFuel/rootGrounds | selected choice/label and exact ground/visit state; root path | see root lemma below; full root certificate OPEN |
| reservedGroundsFuel/reservedGrounds | exact capped memo/list traversal and label state | OPEN |
| patternStep/patternFuel/pattern | source PatternTree with actual bound, tag and variable list | prior 0652 single-pattern converse and 0656 exact depth stability CHECKED |
| list of patterns | ordered ActualPatterns with exact intermediate states | NEW CHECKED |
| exprStep/exprFuel/expr | source site lookup, fresh occurrence, scope, ordered children, graph and state | NEW CHECKED ordinary only; case_of OPEN |
| rule | exact fields, ordered patterns, actual ground/head prelude, deduplicated scope and body Tree | see higher definition proof below |
| definition/list | reset seen; plain root or indexed ordered rules; full site coverage and list order | NEW CHECKED plain; see higher definition proof below |
| closureFuel/closure/catalogue | exact distinct-label rooted closure/emitted catalogue | OPEN |
| document/documentOfBytes | whole prelude, source definition certificates, entry/offer/admission/grounds/schedule and resulting program | full converse OPEN; prior conditional FileRuns theorem retained |

Successfully decoding a document can give grounds or an error-valued Start. Neither parser success nor certificate production for an individual reader call establishes admission or execution. No failure-oriented probes or admission changes.

## 2. Direct inversion versus proof-producing reader

**INFERENCE.** Inversion constructs an independently stated relational source witness from the unchanged reader's successful equation. For a local leaf, split actual lookup and recover unique resolved index; for let, invert sequential binds into left/right with the exact intermediate state and extended lexical scope. For a repeated equal primitive source child there is exactly one traversal; the existing primTwice constructor expresses it. These are source-derived witnesses, not graph-only claims.

**PROPOSED.** A proof-producing reader returning a dependent result carrying a Tree makes certificate existence immediate for the new implementation via projection. However, exact erasure correspondence to the actual old reader still needs each same source branch, lookup, child order, scopes, state update and repeated-primitive rule. For local/let the proof obligation moves from inversion to projection transport; execution source would also change and require independent review. Such a reader could ease later composition and especially the complex analysis branch, but wider data handling is a proposal, no cost measurement. Choose direct inversion for this card: no execution change, concrete unchanged reader remains the subject. No adoption.

## 3. Kernel proofs

**INFERENCE / KERNEL CHECKED** TreeComplete661.lean. NoAnalysis(d) explicitly means for every o/name/subject/else/arms, d.sites.lookup o is not the exact source case_of node of that form. It excludes even an unreachable such site and covers nested possible child sites, not just the root. Other source shapes are not licensed as well formed by that hypothesis; successful actual reading remains the premise.

    Tree.complete661 cx d f scope st sf j e hna h :
      Tree cx d f scope st j e sf

where hna : NoAnalysis d and h : (exprFuel f cx d scope j).run st = .ok (e,sf). Every finite f and scope/state/source child/result, no root correspondence or hand-built graph premise. 0652 Tree.sound supplies the forward direction. The proof inverts successful actual source branches with fuel induction: local lookup/binding index, literal actual ground transition, let lexical extension and state, call target index/arity, tuple ordered children, choice tag and child, length/get, and primitive distinct or equal operands (single traversal when equal). Child list reverse theorem forest_complete661 inverts actual mapM and exact state order. Ten Tree constructors covered; analysis excluded. Both axiom audits [propext, Quot.sound]. These literal/tag transition premises are derived actual equations, not independent subcertificates for root walk.

**INFERENCE / KERNEL CHECKED** Patterns661.lean ActualPatterns.complete661 and actual_patterns_iff661: actual successful ordered mapM of Decode.pattern yields exact source-pattern certificates and intermediate states at each prescribed patternDepth+1. Uses prior actual pattern converse and prior forward theorem. Holds for all successful ordered pattern lists, independently of ordinary-expression limitation.

**INFERENCE / KERNEL CHECKED** Plain661.lean PlainCertificate.complete: successful actual definition with d.body=inl root and NoAnalysis yields source Tree at actual bound from exact reset state, and exact all-site coverage. DefForest.complete661 and plain_definitions_iff661: successful actual ordered definition list of ordinary plain definitions has exact DefForest witness, and converse soundness. Not a claim about ruled definitions or whole document.

## 4. Bounds outside parser

**INFERENCE.** Prior full parser bound invariance and positive recovery and pattern bound stability were rebuilt. New Tree.complete661 + old Tree.pad give that any actual successful ordinary expression invocation at f keeps exactly the result/state at all larger f. This does not yet show prescribed d.sites.length+2 suffices at every input or give all-result stability for expressions.

Paper route: each fresh ordinary root adds one seen key from the finite site table. Literal ground walks and tags leave seen unchanged. A successful derivation threads states in order; each reached child path consumes a fresh site. Induct on Tree/Forest, reduce requested height to maximum child height plus one, padding siblings to that height, bound it by distinct newly reached sites. To connect this to prescribed fuel, prove exact monotonicity/freshness/membership and produce smaller-height certificate, not merely count nodes in an output graph. For pool builds, prove finite fresh label paths and memo invariant; reserved roots, exact per-unique-label accounting across siblings; closure, finite distinct-root walk. Analysis needs its own prefix/branch witness first. No smallest failing successful document established; no malformed-input probing. Full nonparser adequacy OPEN.


## 5. Independent statement review and remaining obligations

**SOURCE** reader/READER.md (SHA-256 3da47a3dcb6ad9478f7cdf6f8620a0d2e36f6e9c236e723bd8b48ccfb5e41e84) read only frozen STATEMENT.md (SHA f9e5b435f1dbb01671705b906e28f279ec4c92e993a4322e60fe6d856c3a5202), PASS WITH SCOPE CAVEAT. It did not inspect source, tests, author outcomes or kernel; not independent code acceptance. Corrections: state definition-wide exact analysis exclusion, ordinary success iff distinct from prescribed-bound adequacy; warn explicit literal/root-ground and tag subcertificates are absent; include rule arity/dedup/order/coverage; separate decoded document with grounds from admitted Start; byte identity, result equality and source witness are distinct. Source-list statements reviewed are targets, not executed theorem statements; per-function status table here overrides the initial targets.

**PROPOSED** estimates in Lean source lines, excluding further build/debug time; not deadlines:
- Independent parser syntax tree and string/digit/field closure converse: 150–240 lines beyond proven bound lemmas.
- Actual pool build/memo certificate and adequate budget: 180–300 lines; need distinct label/path invariant and actual mapM state.
- Actual root-ground certificate and budget: 100–180 lines initially, reduce by any successful helper lemmas reported below; reserved-ground certificate and bound: 150–250.
- Choice/tag/ground structural subcertificates: 40–80; prove exact selection and state, not only a success equation.
- Expression analysis (case_of) prefix/numbers, ordered branch child scope, else and exact ground-state certificate: 140–240. Then full ordinary+analysis recursive Tree/Forest soundness and converse join: 80–160 more.
- General expression prescribed sufficient fuel incl actual path/site freshness and all-result invariance: 100–220. Existing positive ordinary larger-fuel persistence is only one component.
- Rule/definition reverse (remaining portions below): 70–160 if ordinary proof completed; analysis extension depends on new Tree.
- Closure/catalogue: 100–200.
- Top-level document witness, actual admission/start transport, byte parser/graph equality: 250–450 plus fixed example kernel reductions; source representation equality may need smaller lemma boundaries.

No full certificate for any document is licensed until all relevant phases (including pool, roots, catalogue and fields) are connected. Native evaluator agreement, canonical record serialization, digest validity and installation remain separate. All claims are author evidence only.

## 6. Additional rule and root-ground results

**INFERENCE / KERNEL CHECKED** Rules661.lean: rule_equation661 equates the actual rule with a sequence that exposes its existing head prelude as rulePrep661. The equation is a proof-only reassociation, production reader unchanged. It preserves exact head-arity ground and duplicate-variable loop rather than assuming arity correct or no duplicate names; the actual lexical scope is the deduplicated exact ordered written pattern variables. RuleCertificate661.sound and RuleCertificate661.complete then prove both directions for a successful actual single rule under NoAnalysis d: exact source closed field list, patterns field and its list, body field, pattern-list certificate with state, actual head prelude state and body certificate with exact deduplicated scope, and actual resulting Rule. No assumption that grounds are empty. Audits only permitted axioms. This closes a ruled branch, not automatically the indexed list of ruled branches or ruled-definition reset/coverage.

**INFERENCE / KERNEL CHECKED** GroundInvariant661.lean declares forM_seen661, tag_seen661 and roots_seen661: actual successful ground-list/choice-tag/rootGroundsFuel transitions preserve seen exactly. RootBudget661.lean additionally proves roots_walk661: any successful actual rootGroundsFuel invocation strictly increases walked and leaves it at most actual walkBound; actual sibling walk is nondecreasing and ground-only loops preserve walked. This establishes useful sublemmas for ordinary expression seen/bounds. Not a separate source tree certificate for every value walk. Helper 4 GiB attempt failed loading Lean IR; the subsequently permitted 8 GiB checked attempts completed. No cap failure counted as pass.

## 7. Shelf input selection and exact actual read/run evidence

**SOURCE** The previous 0656 shelf examples 02-larger-number and 03-recursive-sum contain actual case_of nodes; our ordinary proof excludes them. Select instead 01-add-and-budget, 05-first-rule, 07-exact-difference, all from the current card's bound shelf. The latter two are ruled; an ordinary rule theorem applies to their individual rules, but complete ruled-definition list correspondence is a separate obligation. Freeze chosen prior reported answers and prices before reading. The exact bound examples/run.py adapter generated all three full start byte sequences; no hand-written resolved graph used. examples/generate.py also renders exact JSON source syntax as Lean J terms (not resolved graph), preserving written ordered fields.

**RUN ON LINUX BY DOT** ShelfPart661 computes an independent source-field decomposition using actual defDoc, entry, build, rootGrounds and true Decode.definition via mapM for this restricted fragment (no declared extra choices, no reserved labels, a3b-pair). It then checks actual outer byte-document reader, empty grounds and successful Start. For each it checks parsed J against generated source (BEq), exact resolved program representation against separate fragment read, input/grant/schedule representation, and grounds; scans source definition sites for the ordinary restriction and performs actual logical runFor. This is finite real executable evidence (not external native evaluator, not representation injectivity proof, not kernel proof of bytes/source equality). All three result summaries:

| File | Exact bytes | Actual source/graph comparisons | Ordinary sites | Result | Paid W,C |
|---|---:|---|---|---:|---|
| 01 input-1 | 758 | true, true | true | 5 | 32,3 |
| 05 input-1 | 994 | true, true | true | 7 | 4,0 |
| 07 input-1 | 1439 | true, true | true | 2 | 75,4 |

Exact hashes and expected values in examples/STARTS.json. The R0 actual #eval results were emitted despite one separate auxiliary ordinaryNoAnalysis proof error; the R1 check fixes its boolean lookup proof; final verified status is given below. Unlike 0656, no hand-transcribed resolved program is required by this executable comparison: the resolved program originates from actual reading the generated written source fields. The finite comparator booleans do not establish propositional equality of bytes, source, graphs or Start; not a full file→certificate theorem. In particular the source fragment proof has not established its own full equality to top-level actual document decompositions for every file.

**OPEN** Universal full file theorem: prior FileJoin656 admits exact conditional FileGraph witness and gives FileRuns iff Runs for matching program/input/schedule/grant. The new successful ordinary expression/plain definition/pattern and single rule converse replace manual certificate construction at those boundaries. A certificate for full byte document also owes the prelude/pool/catalogue, exact join to actual admitted Start and, for ruled cases, complete rule/definition list witness. Without those, do not assert the three full byte files possess complete certified trees. 

## 8. Final bounded outcome

**NEW KERNEL CHECKED** RootRecovery661.lean: roots_recover661, with premise an arbitrary original successful run of actual rootGroundsFuel fuel cx root at st giving exact sf, shows an identical success at any f' at least sf.walked−st.walked. By roots_walk661, that delta is bounded by actual walkBound, so the existing wrapper walkBound+2 reproduces every such successful result, with exact final state including grounds and seen. This is positive bound recovery (not universal all-error stability or proof that every syntactically intended input succeeds). The helper sources and compact report ROOT-HELPER.md are coauthor work, not independent reviewer work.

**RULED DEFINITION JOIN NOT CLOSED.** One final bounded build of Definition661 rejected at the reassociation equation ruled_def_eq661 for exact reset/prelude/rules/coverage in actual definition. The earlier RuleForest661.sound and .complete declarations in that file emitted only permitted axiom audits, but the whole module does not compile; no olean or accepted join. Their source is preserved as an explicitly unclosed draft, not as a passed proof module. The downstream ruled-definition and all-definitions statements depend on the unresolved equation; no claim for those statements. Plain definition/list equivalence and individual ordinary rule equivalence are checked in separate complete modules. No further attempts after that single bounded join as agreed.

**SHELF FINAL:** ShelfPart661 R1 whole module passed: the finite ordinary-source lookup predicate implies NoAnalysis (ordinary_noanalysis661, only permitted axioms). All three exact actual executable byte/graph/source results repeated as listed. No fixed-byte propositional equality or full source certificate existence kernel reduction for these examples was run; not a completed whole-file theorem. The full conditional source certificate join attempted on paper would need the ruled-definition equation and then validated source-fragment/actual document bridge. This is the concrete first remaining dependency. The new source-based executable checks still improve on hand-transcribed resolved graphs, and do not depend on those graphs.

**Next step:** finish ruled_def_eq661 by proving exact nested conditional-bind reassociation after reset, then rerun the ordinary indexed rule and definition forest join. Connect the actual successful source prelude to those witnesses, before addressing analysis and full bytes. As scoped, every plain ordinary definition/list and individual ordinary rule success already has its certificate, actual root walk success has provably enough prescribed fuel, and the ordered actual patterns are complete. Do not call the whole document certified yet.
