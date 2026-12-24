# 0648 · From the document to the program

**PARTIAL — actual local/call lookup proved; finite compositional tree certificates (without case analysis) and ordered rule-pattern binders conditionally proved. All 20 source documents matched independently constructed resolved graphs; all 40 fresh native offers matched results and total debit. The arbitrary-text-to-program theorem remains open.** Explicit equations for opaque partial reader functions are hypotheses, not axioms. The established resolved run renaming theorems do not by themselves prove the source-graph bridge. No claim about installation, full records or edition freeze.

## 1. Exact standing and inputs

SOURCE: main base 8ba9ad8342462a56fa6176ba742d27f7528db4ee and card-listed sources at the commit of each, staged public bytes by coordinator. Every listed/bound prior-manifest file SHA-256 and byte length recomputed: 663/663 match, no mismatch. INPUT_BINDINGS.json indexes seven plain JSON shards. Earlier six proof files used are verified against exact previous sealed output manifests (PRIOR-BINDINGS.log). E3 Decode/Run/Admission and dependencies freshly built from bound base. E4 core reader uses final series 7-lean.patch; its Borrow command reads the exact E3 files. For native evaluator relevant reference/ocaml hunks of final 1-evaluator.patch applied in a fresh scratch copy; supplied Linux quickstart verified raw and staged regular-profile source locks before build. Way A and proofs-joined affect shelf proofs/pages; the contribution imports the core reader and resolved language, not shelf proofs. Full eight/eleven patch series, joined shelf/proof install and shelf rebuild NOT RUN. No other source used to establish this result.

SOURCE: reference/lean/E3/LoomE3/Decode.lean and E4 counterpart: reader takes strict UTF-8 text/bytes, parses intermediate JSON J, constructs context/pool/declarations/definitions, resolves references, offers/schedule/selection. Output Except String Document contains name, selection, grounds, linkedGrounds and start : Except String Start. Start has Program, Value, Pair, Schedule and Names.Catalogue. An ok Document alone does not promise entry. Grounds plus separate admission/screen decide. E4 borrows shared E3 parts and adds final E4 operation/profile selection and catalogue zero rule.

## 2. Rule map

| Reader part | Page | Standing |
|---|---|---|
| UTF-8, whitespace, closed objects, numbers, strings, depth and member order | E3-a, PROGRAM-INPUT The document; E4-a What the reader takes | SOURCE: actual readValue/readItems/readMembers and documentOfBytes; existing byte-preservation theorem on success, not full parser correctness. |
| Pool references, acyclic content, interning, rooted compounds and constants | E3-a,c; E4-a,c | SOURCE: entry/build/repeated/closure/catalogue, separate root grounds and walk limits. Recursive pool theorem NOT proved. |
| Definition/site names, arity, complete written-tree walk, lexical binder positions | E3-a definitions paragraph; E4-a Names/Trees; PROGRAM-INPUT Words and What is a start | SOURCE: defDoc/expr/definition; parameters in written order, let/branch prepends, local unique match, calls find index, prim same child traversed once but represented twice. Conditional proof below. |
| Rules, patterns and head choice | E3-a,c; E4-a Trees | SOURCE: pattern collects names in order; rule scope excludes formal parameters; definition checks all written sites. Pattern/rule scope result below. Head evaluation already formulated on resolved patterns. |
| Choice declarations and descriptors | E3-a declarations; E4-a | SOURCE: Ctx.resolve filters names, unique/missing/multiple; tag obtains descriptor and caseGrounds collects grounds. Prior 0640 local proof. Logical descriptors represented by (name,count), not inverse sorted-slot record evidence. |
| Analysis | E3-a,c; E4-a Trees | SOURCE: subject and else old scope; arm at written index i prepends definition.site.bi. Panel includes analysis; full recursive analysis proof NOT proved. |
| Pre-entry grounds, profile and screen | E3-d; E4-d | SOURCE: separate grounds/linkedGrounds, P.screened, P.enters, row check. Count/cause representation omits rich categories and locus. General admission equivalence NOT proved. |
| Exact names, bytes, records, delivery and host limits | E3-c/e/f/h; E4-c/e/f/MEMBERS | SOURCE: reader/runner omits rich record, delivery/storage, descriptor/receipt, activations/origins and exact diagnostics. E3 README What is only compared/What is left out; CHOICES 4–6,16–17. E4 absolute text-size limit outside this theorem. |

SOURCE: frozen STATEMENT.md. Numeric positions are zero-based (reader clarification). Distinct written names are not necessarily distinct binder identities: a rule variable name can coincide with a branch name; admitted spelling identifies exactly one binder in its actual scope. INFERENCE: the statement pertains to successful syntax/pool/context construction and admission, with certificate of freshness of sites, actual written lookups and correct scope. It does not certify arbitrary opaque parser output.

## 3. Proof boundary

SOURCE: Lookup3/4.lean kernel mem_localIndices proves i in map snd (filter (= binder text) (zipIdx scope)) iff scope[i]? = some binder text. unique_local concludes singleton index names the unique binder. call_index proves first actual findIdx? selects matching definition; call_unique under unique definition names and arity proves only such definition. local_head and local_cons show exact shift of scope positions. indices_rename preserves complete index list under injective binder map, and call_rename preserves call index under injective definition map retaining list order. These are unconditional kernel facts about actual decoder lookup operations.

SOURCE: Step3/4.lean: exprStep is verbatim actual partial Decode.expr body except function header and recursive calls factored through one callback. ExprEquation hypothesizes that an actual expr invocation obeys that step for its context/scope/site/state. Lean does not expose a kernel equation for this opaque partial def; premise itself unproved, not a new axiom. Checked state transition lemmas: local, let initializer/body, literal (actual rootGrounds state), tuple, call (arity/first lookup/ordered children), case formation (actual tag state), length, get, prim shared or separate child, actual definition plain root. The premise is about one named function, not the desired end-to-end equality.

SOURCE: Tree3/4.lean provide inductive finite syntax/lookup/state certificate excluding case_of. Constructors require actual written site membership, freshness, exact binder environment and operation lookup; ordered forest threads state. A shared prim child is traversed once and identical Expr represented twice. Mutual structural recursor proves Tree.sound and Forest.sound with ExprEquation, and plain_document_tree proves actual definition reader agrees with certificate plus final site coverage. Sufficient certificate theorem, not proof every admitted document yields one. Literal root/tag state explicitly includes actual callback outcomes, not universally discharged.

SOURCE: Patterns648_3/4.lean factors actual pattern through one callback, named PatternEquation premise. PatternTree/PatternForest preserve ordered extraction from variables and unary nested constructors including nullary constructor patterns. Actual rule_scope in Step3/4 uses pattern-name flattening in written order, matching arity, distinct variables, body scope prefixed d.r<i>., no formal parameters. Exact successful Decode.rule transition given child result premises. RuleTree3/4 prove ruled_body_tree by composing the checked PatternForest and Tree certificates through actual rule_scope, and DefForest.sound composes all plain definitions in ordered state-threaded traversal; arbitrary analysis and full ruled-program admission remain open.

SOURCE: Join3/4 prove actual local renaming at coherent scope given two written sites and fresh states. document_run_rename/back combine 0635 resolved definition/occurrence/schedule transport and 0640 choice transport to prove exact logical Runs both ways given mapped resolved Program, input, grant and schedule. This remains a conditional join. Full document rename theorem open: coherent generated binder spelling must be proved per site. List orders, positions and tag ordinals retained. Logical run price/return transport is not bytewise named/wire equivalence.

INFERENCE: next step is total fuel-indexed recursive reader or finite certified reifier in place of opaque partial definition, prove successful admitted trees produce certificates and discharge actual recursive equation. Prove analysis branches with written-index scope extension and pattern forest; parser/pool separately. More examples or merely comparing two implementations cannot establish the universal bridges.

## 4. Independent reading and normal panel

SOURCE: reader/READER.md independent PASS, saw only frozen statement and three normal documents. Predicted all three binder indexes and returns 7,9,9, including later definition, nested let and constructor pattern. Actual graph comparisons agree.

SOURCE: 20 well-formed distinct starts, ten forms each E3/E4. EXPECTED.json, EXPECTED-LOOKUPS.json, independent Python written-name AST oracle and generated Lean expected constructors frozen before tests. Panel3/4.lean execute actual Decode.document, compare returned Program repr with independently constructed full graph and run actual logical runFor (1000-step bound). 20/20 graph and result checks. No shared decoder used to construct expected AST. Finite printed graph equality not a universal representation theorem.

| Source form (both editions) | Position check | Return | W,C |
|---|---|---:|---:|
| forward call | later index1 | 7 | 4,0 |
| earlier call, entry second | entry1/callee0 | 7 | 4,0 |
| nested lets | parameter shifts to2 | 9 | 38,4 |
| definition and parameter same short name | distinct namespaces | 7 | 4,0 |
| let initializer and body | old scope then new binder0 | 5 | 36,3 |
| two callee parameters | written order | 5 | 38,3 |
| shared primitive child positions | one written site, two evaluations | 14 | 41,4 |
| analysis branch | arm payload0, outer input1 | 9 | 41,6 |
| constructor rule | payload variable0, second variable1 | 9 | 39,4 |
| rule + analysis | arm before rule variable | 9 | 43,6 |

SOURCE: NATIVE-PANEL.jsonl: freshly built regular OCaml 4.14.1 Linux reference evaluator from locked source, two fresh offers per start, ordinary and linked-exact. 40/40 complete exit0, result and aggregate W/C match hand result and actual logical debit. Only result, digest/length and aggregate counts public; no full wire or selected-sample comparison. Native cap 1 GiB/12 seconds per offer and 90 seconds panel; one shared lock. Lean 4.34.0 core only; one thread, 8 GiB virtual address ceiling, 150 s per unit (90/120 later units); allowed axioms audited. Build quickstart 1 GiB/64 MB; 180 s wrapper. Failed development attempts not counted as passes.

NOT RUN: intentionally unknown-name error, ambiguous/malformed documents, arbitrary reader fault tests, native raw-record correspondence, full arbitrary case analysis theorem, installed/Windows compiler, independent execution. Page and source say unknown local/definition is document error (E3-a/E4-a and expr match), not ordinary run; not measured here. All 20 panel documents are legitimate ordinary starts, deliberately not invalid-name probes. Missing unknown-name test explicitly open.

## 5. What the theorem does not see

- SOURCE: Whitespace changes bytes, may change receipts; page permits four whitespace scalars between tokens, logical Program stores none. General parser-invariance proof NOT done.
- SOURCE: Descriptor digest, context labels, exact input byte binding and record delivery matter to evidence; Program/Runs cannot establish them. E3-a/e and E4-a/e require external binding.
- SOURCE: definitions keep member order; entry/calls use indexes. Reorder with coherent re-resolution can preserve meaning, raw graph equality need not. Rules and ordered branches can change meaning. General reorder theorem NOT done.
- SOURCE: choice name/count, pool and name identity, diagnostic position, physical tail-call/host limits and rich records are additional obligations.

## 6. Paragraph for proof page

PROPOSED: The theorems speak of the resolved program: a local is a binder position and a call a position in ordered definitions. The actual reader's local and call lookup now have kernel lemmas; for a finite written-tree certificate the reader's plain expression graph agrees, conditional on the named recursion equation of the partial reader; pattern variables and rule-body scope have analogous checked lemmas. Coherent renaming preserves those positions, and established resolved-program theorems transport the run once whole-graph correspondence is known. We still compare each shelf's written document with its proof program, and the general reader, parser, admission, bytes, digest and full execution records are not established by this certificate theorem.

## 7. Evidence standing

SOURCE: logs retain final checked proofs, 20 graph and 40 aggregate native comparisons. The statement and initial lookup proof draft were frozen before elaboration; the document forecasts and independent expected AST constructors were frozen before their panel runs. Final proof code changed during checking; no claim that all source was fixed on the first attempt. Development failures excluded from final evidence; DEVELOPMENT-ATTEMPTS.json binds retained private development logs by SHA/length. Earlier proof build logs omit only scratch path prefixes; originals bound by digest/length. See COMMANDS.md. INFERENCE: remaining gap is not numeric-name lookup mathematics but total reader/certificate production and branch recursion completeness. Nothing installed, adopted or frozen.
