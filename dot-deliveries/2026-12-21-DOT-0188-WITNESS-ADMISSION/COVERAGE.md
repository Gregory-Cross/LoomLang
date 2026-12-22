# 0188 | Mutation coverage, first separating observations

**INFERENCE/test evidence:** Each mutant replaces exactly one uniquely anchored fragment of the frozen paper model. It sees every baseline offer; the additional targeted cases were not in the blind freeze. ‘Public’ means a different paper admission outcome, gate allowance, exact ground count or canonical record, not a replay on Loom. ‘Model’ means only a local diagnostic or internal bookkeeping changed. First detector is the first by frozen case order, then the targeted list, not a precedence claim about the compiler. Exact substitutions: `mutation.py`. Full first observations and all affected cases: `logs/mutation.jsonl`. Case bytes: `logs/corpus.jsonl`. A form shown unchanged below with canonical changed means a field/byte change inside the same cause.

| Requirement | Mutant and first detector | First observation or excluded premise |
|---|---|---|

| D01 | m01: D01-wrong-key | public: `document-error/bare-purchase-key` → `accept-to-entry` (entry_allowed, admission_exit) |
| D02 | m02: D02-missing-lf | public: `document-error/frame` → `accept-to-entry` (entry_allowed, admission_exit) |
| D03 | m03: H25-exact-spelling-no-unicode-fold | public: `accept-to-entry` → `document-error/duplicate-object-member` (entry_allowed, admission_exit) |
| D03 · limit | — | Preservation is tested. Invalid UTF-8 input and byte-offset diagnostics are not a production or near-boundary test. |
| D04 | m04: D04-raw-control | public: `document-error/json-syntax` → `accept-to-entry` (entry_allowed, admission_exit) |
| D05 | m05: D05-escaped-text | public: `document-error/escaped-input` → `accept-to-entry` (entry_allowed, admission_exit) |
| D06 | m06a: D06-negative-zero | public: `document-error/natural-token` → `accept-to-entry` (entry_allowed, admission_exit) |
| D06 | m06b: D06-small-exponent | public: `document-error/natural-token` → `accept-to-entry` (entry_allowed, admission_exit) |
| D06 | m06c: D06-boolean | model: `document-error/boolean-token` → `document-error/pool-entry-form` (model_diagnostic, model_pointer) |
| D06 · limit | — | Model distinguishes small rejected numerals; its boolean token discrimination is not separately observable from shape rejection on these offers. |
| D07 | m07: D07-lexical-repeat | public: `document-error/duplicate-object-member` → `accept-to-entry` (entry_allowed, admission_exit) |
| D08 | m08: D08-context-domain | public: `document-error/context-domain` → `accept-to-entry` (entry_allowed, admission_exit) |
| D08 · limit | — | Export/scope representative; exact external context identity binding is not certified. |
| D09 | m09: D09-forbid-admission_mode | public: `document-error/forbidden-field` → `accept-to-entry` (entry_allowed, admission_exit) |
| D09 · limit | — | Named forbidden members all have controls. Layered illegal syntax witnesses include W07 and W12, not automatic coverage of every vector position. |
| D10 | m10: D10-one-handle | public: `document-error/one-offered-handle` → `accept-to-entry` (entry_allowed, admission_exit) |
| D11 | m11: D11-third-grant-axis | public: `document-error/grant-shape` → `pre-entry-report/missing-required-grant` (admission_exit, canonical) |
| D12 | m12: D12-shape-still-ordinary | public: `document-error/selection-shape` → `accept-to-entry` (entry_allowed, admission_exit) |
| D13 | m13: H03-doc-before-ground | public: `document-error/dangling-admission` → `pre-entry-report/missing-required-grant` (admission_exit, canonical) |
| D14 | m14: D14-dangling-reserve | public: `document-error/dangling-builtin` → `accept-to-entry` (entry_allowed, admission_exit) |
| D15 | m15: D15-undesignated-pool-tag | public: `document-error/pool-entry-form` → `accept-to-entry` (entry_allowed, admission_exit) |
| D16 | m16a: D16-wrong-digit-count | public: `document-error/binary-width` → `accept-to-entry` (entry_allowed, admission_exit) |
| D16 | m16b: D16-noncanonical-high | public: `document-error/binary-high-digit` → `accept-to-entry` (entry_allowed, admission_exit) |
| D16 · limit | — | Width and high-bit comparisons separately mutated. Digit alphabet remains exercised as a baseline shape check. |
| D17 | m17: D17-dangling-offroot-pool | public: `document-error/dangling-pool` → `accept-to-entry` (entry_allowed, admission_exit) |
| D18 | m18: D18-pool-cycle | public: `document-error/pool-cycle` → `accept-to-entry` (entry_allowed, admission_exit) |
| D19 | m19: H24-low-bit-first-and-global-interning | public: `document-error/duplicate-pool-content` → `accept-to-entry` (entry_allowed, admission_exit) |
| D20 | m20: D20-count-not-string | public: `document-error/declaration-shape` → `accept-to-entry` (entry_allowed, admission_exit) |
| D21 | m21: D21-document-before-profile | public: `document-error/disconnected-site` → `pre-entry-report/missing-operation-row` (admission_exit, canonical) |
| D21 · limit | — | Canonical refusal-vs-document priority is exercised with unused site; no exact stderr ordering asserted. |
| D22 | m22a: D22-schedule-only-listed-keys | public: `document-error/schedule-shape` → `accept-to-entry` (entry_allowed, admission_exit) |
| D22 | m22b: D22-unknown-phase | public: `document-error/schedule-shape` → `accept-to-entry` (entry_allowed, admission_exit) |
| D23 | m23a: H26-schedule-not-observer-selection | public: `document-error/schedule-visit` → `accept-to-entry` (entry_allowed, admission_exit) |
| D23 | m23b: D23-structural-schedule | public: `document-error/schedule-target` → `accept-to-entry` (entry_allowed, admission_exit) |
| D24 | m24: none | External descriptor digest, prerequisite/row mutation and legacy routing not observable in the E3 bounded corpus (genuine untested premise). |
| D24 · limit | — | External descriptor digest, prerequisite/row mutation and legacy routing not observable in the E3 bounded corpus (genuine untested premise). |
| D25 | No bounded mutant for whole premise | Small framing/lexical discriminator only in D02–07. Production cap, empty-opener/65th-opener decision, physical transport/storage, exact byte offset and JSON Pointer are not modelled/replayed. |
| D26 | No bounded mutant for whole premise | Exact disjoint count below caps exercised in G10. 100,000/100,001 thresholds, fresh-label accounting and transport/storage failure remain documentary. |
| W01 | m27a: W01-root-target-is-not-first-site | public: `document-error/unknown-root` → `accept-to-entry` (entry_allowed, admission_exit) |
| W01 | m27b: W01-ruled-entry | public: `document-error/plain-unary-entry` → `accept-to-entry` (entry_allowed, admission_exit) |
| W02 | m28a: W02-dot-occurrence | public: `document-error/occurrence-name` → `accept-to-entry` (entry_allowed, admission_exit) |
| W02 | m28b: W02-parameter-site-collision-even-unused | public: `document-error/parameter-site-collision` → `accept-to-entry` (entry_allowed, admission_exit) |
| W03 | m29a: H13-lexical-binding-before-bind | public: `document-error/local-resolution` → `accept-to-entry` (entry_allowed, admission_exit) |
| W03 | m29b: H15-cross-kind-display-collision | public: `document-error/local-resolution` → `accept-to-entry` (entry_allowed, admission_exit) |
| W04 | m30a: H13-lexical-binding-before-bind | public: `document-error/local-resolution` → `accept-to-entry` (entry_allowed, admission_exit) |
| W04 | m30b: H16-cross-kind-collision-outside-branch | public: `accept-to-entry` → `document-error/local-resolution` (entry_allowed, admission_exit) |
| W05 | m31: H15-cross-kind-display-collision | public: `document-error/local-resolution` → `accept-to-entry` (entry_allowed, admission_exit) |
| W06 | m32a: W06-ruled-body-hides-parameter | public: `document-error/local-resolution` → `accept-to-entry` (entry_allowed, admission_exit) |
| W06 | m32b: W06-rule-positions-and-reset | public: `accept-to-entry` → `document-error/local-resolution` (entry_allowed, admission_exit) |
| W07 | m33a: W07-unused-call-target-still-resolves | public: `document-error/unknown-call-target` → `accept-to-entry` (entry_allowed, admission_exit) |
| W07 | m33b: W07-positive-but-wrong-arity | public: `document-error/call-arity-mismatch` → `accept-to-entry` (entry_allowed, admission_exit) |
| W07 | m33c: W07-nullary-matching-target | public: `document-error/positive-call-arity` → `accept-to-entry` (entry_allowed, admission_exit) |
| W08 | m34a: W08-unknown-child | public: `document-error/dangling-child` → `accept-to-entry` (entry_allowed, admission_exit) |
| W08 | m34b: W08-unknown-literal | public: `document-error/dangling-literal` → `accept-to-entry` (entry_allowed, admission_exit) |
| W09 | m35a: W09-cycle | model: `document-error/site-cycle` → `document-error/shared-site` (model_diagnostic) |
| W09 | m35b: H27-no-general-sharing | public: `document-error/shared-site` → `accept-to-entry` (entry_allowed, admission_exit) |
| W09 | m35c: D21-document-before-profile | public: `document-error/disconnected-site` → `pre-entry-report/missing-operation-row` (admission_exit, canonical) |
| W09 · limit | — | The explicit cycles guard is redundant with reachable no-sharing plus no-disconnection checks for the exit/row boundary. |
| W10 | m36: H19-repeat-prim-written-once | public: `pre-entry-report/missing-operation-row` → `document-error/shared-site` (admission_exit, canonical) |
| W10 · limit | — | One admission traversal (H19); two actual evaluations, debit and trace are out of scope. |
| W11 | m37: W11-reserved-entry-occurrence | public: `document-error/reserved-entry-occurrence` → `accept-to-entry` (entry_allowed, admission_exit) |
| W12 | m38a: W12-prim-out-of-edition | public: `document-error/primitive-name` → `accept-to-entry` (entry_allowed, admission_exit) |
| W12 | m38b: W12-prim-has-exactly-two-positions | public: `document-error/primitive-positions` → `accept-to-entry` (entry_allowed, admission_exit) |
| W12 | m38c: W12-pattern-child-count | public: `document-error/pattern-payload-arity` → `accept-to-entry` (entry_allowed, admission_exit) |
| W13 | m39: W13-shadowed-invalid-body | public: `document-error/dangling-literal` → `accept-to-entry` (entry_allowed, admission_exit) |
| W14 | m40: D19-text-and-tuple-ordered | public: `accept-to-entry` → `document-error/duplicate-pool-content` (entry_allowed, admission_exit) |
| W14 | e01: R04-map-order-no-ground-precedence | model: `multiple-grounds/2` → `multiple-grounds/2` (model_grounds) |
| W14 · limit | — | Order of tuple contents, branch and rule vectors can matter. A definitions-object reorder has no required winner when several grounds exist. |
| G01 | m41a: G01-one-axis-missing-W | public: `pre-entry-report/missing-required-grant` → `accept-to-entry` (entry_allowed, admission_exit, canonical) |
| G01 | m41b: H01-zero-grant | public: `accept-to-entry` → `pre-entry-report/missing-required-grant` (entry_allowed, admission_exit, canonical) |
| G02 | m42: H06-offer-unadmitted | public: `pre-entry-report/unadmitted-handle` → `accept-to-entry` (entry_allowed, admission_exit, canonical) |
| G03 | m43a: H05-linked-two-selection-grounds | public: `multiple-grounds/2` → `pre-entry-report/unknown-occurrence` (admission_exit, canonical, exact_ground_count) |
| G03 | m43b: H04-ordinary-ignores-selection | public: `accept-to-entry` → `multiple-grounds/2` (entry_allowed, admission_exit, exact_ground_count) |
| G04 | m44: H05-linked-two-selection-grounds | public: `multiple-grounds/2` → `pre-entry-report/visit-zero` (admission_exit, canonical, exact_ground_count) |
| G05 | m45: H28-nonentry-entry-is-structural | public: `pre-entry-report/structural-selection` → `accept-to-entry` (entry_allowed, admission_exit, canonical) |
| G06 | m46a: G06-repeated-builtin | public: `multiple-grounds/3` → `pre-entry-report/duplicate-choice-declaration` (admission_exit, canonical, exact_ground_count) |
| G06 | m46b: H11-ambiguous-count-but-independent-grounds | public: `multiple-grounds/3` → `multiple-grounds/2` (exact_ground_count) |
| G07 | m47: H11-ambiguous-count-but-independent-grounds | public: `multiple-grounds/3` → `multiple-grounds/4` (exact_ground_count) |
| G07 · limit | — | Model treats unavailable declared count as ambiguous, not missing (see H11); no tested full legacy route. |
| G08 | m48: H07-equal-paths-and-independent-faults | public: `multiple-grounds/6` → `multiple-grounds/3` (exact_ground_count) |
| G09 | m49a: H07-equal-paths-and-independent-faults | public: `multiple-grounds/6` → `multiple-grounds/3` (exact_ground_count) |
| G09 | m49b: G09-continue-below-bad-outer | public: `multiple-grounds/2` → `pre-entry-report/choice-descriptor-outside-program` (admission_exit, canonical, exact_ground_count) |
| G10 | m50a: H07-equal-paths-and-independent-faults | public: `multiple-grounds/6` → `multiple-grounds/2` (exact_ground_count) |
| G10 | m50b: H07-equal-paths-and-independent-faults | public: `multiple-grounds/6` → `multiple-grounds/4` (exact_ground_count) |
| G10 | m50c: H08-dead-literal-root | public: `pre-entry-report/root-case-number-out-of-range` → `accept-to-entry` (entry_allowed, admission_exit, canonical) |
| G11 | m51a: G11-constructor-undeclared | public: `pre-entry-report/undeclared-choice` → `accept-to-entry` (entry_allowed, admission_exit, canonical) |
| G11 | m51b: G11-constructor-range | public: `pre-entry-report/case-number-out-of-range` → `accept-to-entry` (entry_allowed, admission_exit, canonical) |
| G12 | m52: G12-analysis-choice-missing | public: `pre-entry-report/undeclared-analysis-choice` → `accept-to-entry` (entry_allowed, admission_exit, canonical) |
| G13 | m53a: H11-ambiguous-count-but-independent-grounds | public: `multiple-grounds/3` → `multiple-grounds/2` (exact_ground_count) |
| G13 | m53b: H12-duplicate-range-coverage | public: `multiple-grounds/4` → `multiple-grounds/2` (exact_ground_count) |
| G13 | e03: H11-ambiguous-count-but-independent-grounds | model: `multiple-grounds/3` → `multiple-grounds/3` (model_grounds) |
| G13 · limit | — | Unknown-count duplicate report extras are not publicly purchasable in any well-shaped E3 offer: an independent missing/ambiguous ground already coexists. |
| G14 | m54: H12-duplicate-range-coverage | public: `multiple-grounds/4` → `multiple-grounds/3` (exact_ground_count) |
| G15 | m55: G15-empty-definition | public: `pre-entry-report/empty-rule-definition` → `accept-to-entry` (entry_allowed, admission_exit, canonical) |
| G16 | m56a: G16-arity-short | public: `pre-entry-report/rule-head-arity` → `accept-to-entry` (entry_allowed, admission_exit, canonical) |
| G16 | m56b: G16-check-patterns-despite-arity | public: `multiple-grounds/3` → `pre-entry-report/rule-head-arity` (admission_exit, canonical, exact_ground_count) |
| G17 | m57: H22-nested-pattern-coordinate | public: `pre-entry-report/duplicate-pattern-variable` → `accept-to-entry` (entry_allowed, admission_exit, canonical) |
| G18 | m58a: G18-undeclared-nested-pattern | public: `pre-entry-report/undeclared-pattern-choice` → `accept-to-entry` (entry_allowed, admission_exit, canonical) |
| G18 | m58b: H21-dead-pattern-still-validated | public: `pre-entry-report/pattern-alternative-out-of-range` → `accept-to-entry` (entry_allowed, admission_exit, canonical) |
| G19 | m59a: G19-analysis-in-unreached-definition | public: `pre-entry-report/missing-operation-row` → `accept-to-entry` (entry_allowed, admission_exit, canonical) |
| G19 | m59b: G19-two-empty-def-grounds | public: `multiple-grounds/2` → `pre-entry-report/empty-rule-definition` (admission_exit, canonical, exact_ground_count) |
| G20 | m60: G20-nested-case-no-legacy-form-screen | public: `accept-to-entry` → `pre-entry-report/old-formation-screen` (entry_allowed, admission_exit, canonical) |
| G20 · limit | — | Nested ordinary case disproves a legacy formation guard; compatibility with external legacy descriptor and runtime behavior not claimed. |
| R01 | m61: R01-shape-before-single-ground | public: `document-error/schedule-visit` → `pre-entry-report/missing-required-grant` (admission_exit, canonical) |
| R02 | m62: H05-linked-two-selection-grounds | public: `multiple-grounds/2` → `pre-entry-report/visit-zero` (admission_exit, canonical, exact_ground_count) |
| R03 | m63: H02-one-grant-ground | public: `pre-entry-report/missing-required-grant` → `pre-entry-report/missing-required-grant` (canonical) |
| R03 | e03: H11-ambiguous-count-but-independent-grounds | model: `multiple-grounds/3` → `multiple-grounds/3` (model_grounds) |
| R03 · limit | — | All single-ground causes exercised; branch count omission on unresolved choice is structurally unobservable in singleton records. |
| R04 | m64: H08-dead-literal-root | public: `pre-entry-report/root-case-number-out-of-range` → `pre-entry-report/root-case-number-out-of-range` (canonical) |
| R05 | m65: H21-dead-pattern-still-validated | public: `pre-entry-report/pattern-alternative-out-of-range` → `pre-entry-report/pattern-alternative-out-of-range` (canonical) |
| R05 | e01: R04-map-order-no-ground-precedence | model: `multiple-grounds/2` → `multiple-grounds/2` (model_grounds) |
| R06 | m66: H02-one-grant-ground | public: `pre-entry-report/missing-required-grant` → `pre-entry-report/missing-required-grant` (canonical) |
| R06 | m66b: R06-canonical-utf8-no-escape | public: `pre-entry-report/unadmitted-handle` → `pre-entry-report/unadmitted-handle` (canonical) |
| R06 · limit | — | Literal Unicode and key sorting distinguished in output; raw input grammar does not supply quote/backslash string characters for testing their output escapes. |
| R07 | m67: H19-repeat-prim-written-once | public: `pre-entry-report/missing-operation-row` → `post-ground-screen` (admission_exit, canonical) |
| R07 | e02: none | Removing sifting of analysis operands only in a3a-pair is equivalent once all-written missing-row checks enforce the zero-ground precondition. |
| R07 · limit | — | Removing sifting of analysis operands only in a3a-pair is equivalent once all-written missing-row checks enforce the zero-ground precondition. |
| S01 | m68a: S01-uncalled-b14-inactive | public: `accept-to-entry` → `post-ground-screen` (entry_allowed, admission_exit) |
| S01 | m68b: S01-live-call-fixed-point | public: `post-ground-screen` → `accept-to-entry` (entry_allowed, admission_exit) |
| S02 | m69a: S02-dead-later-rule-body | public: `accept-to-entry` → `post-ground-screen` (entry_allowed, admission_exit) |
| S02 | m69b: S02-earlier-conditional-head-no-prediction | public: `post-ground-screen` → `accept-to-entry` (entry_allowed, admission_exit) |
| S03 | m70a: S03-second-operand-through-let | public: `post-ground-screen` → `accept-to-entry` (entry_allowed, admission_exit) |
| S03 | m70b: S03-second-operand-through-let | public: `post-ground-screen` → `accept-to-entry` (entry_allowed, admission_exit) |
| S03 | m70c: S03-do-not-look-through-call | public: `accept-to-entry` → `post-ground-screen` (entry_allowed, admission_exit) |
| S03 · limit | — | Core operands and counterexamples replayed. No claim about actual event order, value access, exact diagnostic string or production B14. |
| S04 | m71: S04-case-analysis-as-field | public: `accept-to-entry` → `post-ground-screen` (entry_allowed, admission_exit) |
| O01 | No bounded mutant for whole premise | Pin and read external descriptor, S3 clauses and exact offer/capture with explicit approval; otherwise no verification. |
| O02 | No bounded mutant for whole premise | Obtain a purchased exact probe/syntax trace with corresponding expectations to compare read order; no synthetic E3 aggregate-ground order. |
| O03 | No bounded mutant for whole premise | Bounded complete proposed offers in WITNESSES.json. Acceptance under literal model is marked inference, not settled spec. |
| O04 | No bounded mutant for whole premise | Post-reveal page is a different trial; see logs/reveal.json. |
| O05 | No bounded mutant for whole premise | Stop the model at admission-to-entry. Compiled/runtime behavior is not executable evidence in this card. |
| O06 | No bounded mutant for whole premise | No resource-abuse, near-limit, installed-image, or security test performed. |
