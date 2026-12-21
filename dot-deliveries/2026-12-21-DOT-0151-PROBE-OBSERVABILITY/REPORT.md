# Verdict: PARTIAL evidence for checker-probe observability

**INFERENCE.** The bounded desk model matched all **80 ordinary descriptors** and both **conditional compressed projections**. Internal validation and expected-text comparison catch different mistakes in a synthetic checked record. Neither authenticates a reader's raw tree against its source bytes. The two deep rows establish conditional predictions only: the supplied descriptors do not bind the generated file, and those files and all native runs are **NOT RUN**. This is author evidence, not independent review, installation, a compiler defect, or a release verdict.

## Source and premise

**SOURCE.** The six public blobs match their SHA-256 values at LoomLang commit 928720a550f0a51cc93b88a417163b16562f5a94. compiler/CHECKER.md:7–16 and checker.ml:112–149,170–244 give the order: globals, all declaration arities, binders, bodies in written order (head/arity before children, children left to right), then entry. compiler/CHECKER.md:18–43 gives locations, roles, and resolved forms. The descriptors are compiler/fixtures/checker/cases.jsonl:1–82. Lines 18–30 give 13 ordinary admissions, lines 1–17 and 31–80 give 67 ordinary refusals, and lines 81–82 describe the chain and deep refusal.

**INFERENCE.** The model parser is limited to the observed ASCII spelling subset, including adjacent declarations after a natural and LF/CR/CRLF. It models raw byte starts, CRLF as one break and tab as one column. Those choices reproduce the location predictions. reader.mli:1–21,44–56 gives positions, span fields, raw forms and retained bytes, not the actual grammar or endpoint algorithm; half-open endpoints in ADMISSION-TREES.json are a model convention, not verified Reader output. Span sensitivity depends only on equality with the fixed raw span. Literal checks use canonical decimal contents in the model; physical Value identity, opaque carriers and the actual behavior of Value.equal are **NOT RUN**. This card adds no Loom sort or fuel rule.

## Which layer checks what?

| Boundary | SOURCE (compiler/src unless noted) | What is and is not established |
|---|---|---|
| Source and bounds | checker_probe.ml:4–7,24–28; checker.ml:47–58 | Exact source string content against the raw source, table length against raw declarations, and absence at -1 and count. Existing-index lookup must succeed on demand. Not source-to-tree correspondence or an entry-range check. |
| Definition metadata | checker_probe.ml:50–54; reader.mli:1–3,11–21 | At each written index compare the whole name word, singleton parameter word, and declaration span: spelling and word spans included. No independent check that the body has resolved in that scope. |
| Paired expression walk | checker_probe.ml:29–48 | Every paired expression span must match. Raw literals must remain a literal with Value.equal and canonical printed digits equal to the raw digits. Apply supplies its argument list, but the head word is ignored. A reference supplies no children and its word is ignored. Resolved forms supply only child lists for pairing. List.fold_left2 rejects unequal lengths; it pairs corresponding positions, consing onto work, so same-level pairs are checked rightmost first. That differs from left-to-right resolution and does not reverse the resulting shape. |
| Ordinary admission output | checker_probe.ml:9–22,56–64 | Entry, indices, names and parameter spellings, natural digits, slots, tuple order and length, primitive tag and call index appear as text. No direct slot/call/entry range gate; a non-natural value presented as a literal makes natural formatting fail. Source bytes and spans are not printed. |
| Chain output | checker_probe.ml:65–73 | Tests one definition and successive Call(0,child) ending at Local_slot 0. Prints entry, depth and fixed leaf. The ordinary internal verifier precedes this view; the view by itself prints neither names, binder spelling, spans nor source. |
| Refusal output | checker_probe.ml:75–112; checker.ml:60–96; checker.mli:22–45,52–53 | No admitted-program validation on this branch. The cause is described as a code and ordered facts; location is entry or an index, optional path, and byte/line/column. For deep-error, a nonzero index in a present path fails; otherwise the projection gives the zero-run length. None differs from a present empty path. Formatting does not rederive the cause or reconcile duplicated facts against the location. |
| Request/output and exception scope | checker_probe.ml:103–142; checker.ml:224–249 | Fresh store per row. Reader failure or checker tool error becomes a probe failure, not a formatted semantic refusal. The probe catches Invalid_argument, Sys_error and Failure and returns exit 2; the paired unequal-length check is an Invalid_argument. Checker separately distinguishes Reject from its host memory, host stack and internal faults. Do not generalize the probe's catch list to all exceptions. No output-transaction, flushing, host fault or scheduler behavior was tested. |

**SOURCE.** checker_probe.ml:114–133 reads TAB-separated id/view/filename/entry requests and writes id plus answer. It has no expect parameter and never compares against cases.jsonl. The descriptor annotation invocation_fuel on line 17 is not a probe input. Low-fuel invocation behavior is **NOT RUN**.

**INFERENCE.** A separate full-string expectation comparison is modeled only when verification passes (or is bypassed on refusal) and the projector returns. A *shadow projection* is the hypothetical formatter result even if an upstream guard prevents that row. It establishes visibility, not a completed probe output. No unlisted harness behavior is assumed.

## Ordinary admission observations

**INFERENCE.** ADMISSION-TREES.json gives a raw and resolved tree for each of the 13 starts, derived from its source and entry, not decoded from expect. The table has 22 definitions and 51 expression nodes: 11 literals, 19 local references, 7 tuples, 5 arithmetic nodes, 9 calls. All 13 shapes match the descriptor texts and the separate hand derivation in PREDICTIONS.md. The biggest ordinary source, including refusing rows, has 14 modeled expression nodes.

| Edit family | Attempts | Result |
|---|---:|---|
| One altered byte at each string offset | 460 | 460 internal-only; equal bytes in 13 copy controls are unchanged |
| Definition order, table size, and modeled accessor cases | 78 | 72 internal catches, 6 infeasible order swaps in single-definition rows |
| Name and parameter spellings | 44 | 44 internal catches; would also change the shadow shape |
| Word, declaration, and expression span coordinates, both endpoints | 702 | 702 internal-only |
| Changed literal or a marked non-natural carrier placeholder | 22 | 22 internal catches; 11 non-natural placeholders also fail shadow formatting, conditionally under the natural-content model |
| Slot/call index, primitive tag, entry | 111 | All reach comparison and differ, including modeled out-of-range integers |
| Whole child swaps and position-preserving child payload swaps | 80 | 23 internal, 1 comparison-only, 3 unchanged, 53 infeasible |
| Tuple insert/delete counts, fixed-variant count premise and alternate typed tuple | 115 | 71 internal, 44 infeasible |
| Alternate same-arity forms and pair swaps preserving node metadata | 123 | 56 internal, 67 comparison-only |
| Extra raw-only spelling, raw word spans and EOF | 293 | Synthetically different yet unchanged at both observations |

**INFERENCE. Small separating cases.**

- **Internal only:** in accept.identity, change only the checked root span's end byte from 13 to 14. Paired span equality fails. The hypothetical shape is still ok|entry=0|0:main[x]=$0; full comparison alone cannot detect it. Changing one checked source byte is a second example.
- **Expected text only:** keep source and root span and change checked local slot 0 to 1. Raw Reference contributes zero children, so verification passes. The shape ends in $1 rather than $0. Negative entry is another example: the ordinary projection prints it rather than validating it.
- **Arity is weaker than form:** at the identity root, a zero-child tuple in place of a local slot passes span and child count but prints differently. The alternate-form controls also swap unary calls for unary tuples at fixed spans. The pair-swap family exchanges headers of differing same-arity nodes while preserving both sites' children and spans. A raw literal rejects a different resolved tag before traversing children. Direct length edits to fixed variants are infeasible; re-tagging as a wrongly sized tuple is retained as a typed synthetic counterexample.
- **Order vs equality:** in accept.ordered, swapping the two identical printed n3 children as whole nodes moves their spans. Validation rejects although the shadow text is unchanged. Swapping only equal payloads at fixed spans is unchanged. Position-preserving payload swaps require aligned ordered arity skeletons; otherwise the metadata-fixed variant is infeasible and the whole swap is still checked.
- **Smallest surviving omission:** for accept.identity increment only raw EOF offset 13 to 14, leaving the tree and checked object fixed. Both checks match. Changing only raw Reference word x to x_changed at its fixed span also survives. These extra raw-side objects are inconsistent abstractions, not realizable Reader outputs established by the source. All 293 survivors are raw-side. No changed checked-side field covered here survived both layers. This is bounded sensitivity, not proof against arbitrary coupled changes or opaque identity changes.

## Ordinary refusal observations

**INFERENCE.** The separate descriptor count and source-based model agree on 59 in-definition locations and 8 entry locations. In-definition has 26 absent paths, 13 present empty paths and 20 nonempty paths with 25 total components. The 12 codes occur in their implemented fact order with 137 fact values. All 67 complete source-derived strings equal their descriptor expectations.

| Edit independently | Applicable | Effect |
|---|---:|---|
| Definition index, source byte, line or column | 59 each = 236 | All change rendered at field |
| Present path component | 25 | All differ; None has no vector and empty has no components |
| Present fact value | 137 | All differ; ordinary projection prints all describe facts |
| Rendered code | 67 | All differ; post-describe code is not a field on a typed cause |
| Extra whole path option/vector | 59 | All differ; particularly None = "-" vs Some [] = "[]" |

The 465 present-field edits plus 59 whole-path edits reach the modeled comparison and differ. They edit formatter inputs, not cause derivation at the same source start. The checker builds location from a word and declaration/index/path. For example, a reserved-global declaration_index fact is linked to the location's definition index, the primitive-arity expected fact is fixed at 2, and the entry variant has no source coordinates (checker.ml:64–96,112–141,170–203,237–242). Changing a typed variant changes the code through describe and may change the fact schema. An unrelated post-describe code value is synthetic only.

**SOURCE / INFERENCE. Wrong-cause control.** checker_probe.ml:88–101 substitutes Unknown_call name with Unbound_variable name *before* describe, with location fixed. For the named row (cases.jsonl:80), payload ghost and at=1:[1]@36/3/2 survive. Only resolve.unknown_call becomes resolve.unbound_variable, so exact text detects it. Turning the same control on an already Unbound_variable row fails the control guard before comparison. The source applies the control to any Unknown_call diagnostic in that mode, not just the named fixture. Actual request selection is **NOT RUN**.

## Compressed observations

**Premise (INFERENCE).** Read only descriptor scalars. For the chain suppose depth 30,000 describes one definition at index 0 with a unary call to a at each link, ending at parameter x. For the deep diagnostic suppose the single ASCII declaration prefix has length 9 (schematically "def a[x]=") and each open call contributes the two bytes "a[" before the leaf missing. Then 9 + 2×12,000 = 24,009 bytes precede the word, at line 1 column 24,010 in the desk convention. All child steps are 0. This premise is consistent with the expected texts, but the generator, actual bytes, selected request, Reader coordinates, resource/stack behavior and whole-pair execution are **NOT RUN**. No repeated deep source string or tree was constructed.

| Compressed control | First detector |
|---|---|
| Depth 30,000 ± 1 with raw depth fixed; hold span fixed at first divergent pair | Pairing detects different child count at depth 29,999 (short) or 30,000 (long), before comparison |
| Change both symbolic depths and keep metadata paired | Chain projector returns; only expectation rejects either length |
| Chain target 0→1 at depth 15,000 | Verifier pairs unary arity; chain projector rejects nonzero target |
| Leaf slot 0→1 or replaced by empty tuple | Verifier pairs zero children (raw Reference); chain projector rejects both |
| Wrong checked definition count, entry index or one node span | Internal gate rejects count or span at fixed raw material; wrong entry reaches comparison |
| Deep path length 12,000 ± 1, all-zero | Length appears in text; only expectation rejects |
| Deep path component 0→1 at index 6,000 | All-zero predicate rejects before comparison |
| Deep leaf fact or offset changed alone | Full text differs; projector does not reconstruct source provenance |

The 15 bounded controls gave 4 internal rejections, 4 projector rejections and 7 output disagreements. Successful chain compression retains the restricted shape (exact number of Call(0) links and a Local_slot 0), not source bytes, intermediate spans, word metadata or how the reader obtained them. A successful zeros(n) uniquely determines the all-zero path, so it is not a lossy path encoding within that view, but it does not show intermediate source nodes/spans or validate the source selection. The diagnostic's own coordinates and facts are still printed.

## Completion, counts and reproduction

**INFERENCE.** 2,565 ordinary attempts: 103 infeasible (not instantiated), 1,450 internal rejections, 703 changed outputs, 16 unchanged, 293 surviving raw-only differences. Expectation was reached on 1,012 ordinary attempts (309 matches and 703 mismatches). The 703 include 179 admission outputs after verification and 524 refusal outputs without it. With 15 compressed and 2 wrong-cause controls there are 2,582 attempts or controls. No cap was reached. Per-field addresses, deltas, stage outcomes and exact baseline strings are in OBSERVATIONS.json; its witness row order is specified by ordinary_witness_columns. The declarative observable-field map agreed with the separately implemented projectors on all 2,565 ordinary rows; compact predictions matched on all 15. A separate paper census and 13-shape derivation checked the baselines, not native behavior.

**PROPOSED.** Keep an internal-only span control, expected-only slot and typed wrong-cause controls, and a raw provenance distinction in a future reviewed evidence plan. Do not treat matching shapes or the synthetic provenance omission as evidence of a Reader defect. For actual deep evidence, first bind the generator or authoritative input layout and selected request in a separate approved measurement, then independently check generated byte/location correspondence. Do not close an open item from this packet.

COMMANDS.md gives the serial standard-library run with a 1 GiB address-space limit, tool versions and the pinned extraction recipe. A cached public clone was used without full checkout. The public verification and model logs include command-derived UTC times. No compiler, fixture file, unlisted harness, solver or native execution occurred.
