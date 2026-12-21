# SEALED for documentary scope: Loom 0143 clause audit

**INFERENCE.** The pinned public inventory is internally consistent under the visible structural predicates. Its 90 case IDs carry 373 clause edges. Of 84 edges on the twelve available expected fixture payloads, 69 have field-level support, 15 lack evidence for part of their sentence, and none contradict the checked payload. This is **not** a conformance run. No executed evidence, normative rule standing, installation, or disposition of an open item was established.

Three results matter most:

1. **The catalog has one sole rule witness** (`paper.P-primitive-arity` for EV-120) and **eight distinct minimal two-case deletion sets**. One of those sets empties the entire record-binding claim.
2. **Same clause is not same control witness.** Removing the designated wrong-sum case leaves an EV-114 witness inside its own roster, but the remaining case expects no returned value and cannot stand in for `decimal.value`.
3. **Clause meaning is stronger than loader membership.** Two byte-length-preserving pairs of sentence exchanges preserve the visible loader predicates and whole coverage inventory, but contradict the local event or invoice fields. Eleven of 23 corruptions slipped past the visible predicates; another depends on an unavailable object hook. The independent audit logic detected all 23.

## Source and evidence boundary

**SOURCE.** Pin `928720a550f0a51cc93b88a417163b16562f5a94`. Only the three paths in `INPUT_BINDINGS.json` were used. The full commit ID and all three SHA-256 digests were verified from the separate public fetch. The literal catalog digest in [conformance_data.py](https://github.com/Gregory-Cross/LoomLang/blob/928720a550f0a51cc93b88a417163b16562f5a94/compiler/conformance_data.py#L11-L16) at lines 12–14 and 99 matches the exact catalog bytes. [claims.json](https://github.com/Gregory-Cross/LoomLang/blob/928720a550f0a51cc93b88a417163b16562f5a94/compiler/fixtures/conformance/claims.json#L2-L16) line 11 and conformance_data.py:130 bind the exact twelve [cases.jsonl](https://github.com/Gregory-Cross/LoomLang/blob/928720a550f0a51cc93b88a417163b16562f5a94/compiler/fixtures/conformance/cases.jsonl) bytes. Hash equality authenticates bytes to these public bindings, not the historical premises named inside them.

**SOURCE.** Claims.json:17–345 is the 41-entry rule metadata table, 347–494 the eight primary claim rosters, 495–506 the ten existing case labels, 507–566 the control rosters, 567–1347 the decimal/finite-trace/diagnostic companion data, 1348–1354 the documentary entries, 1355–2239 the case clauses, and 2241–2334 the targets. `MATRIX.json` gives exact per-edge lines and preserves every sentence in both directions. The two clause namespaces are `form` and `rule`; matching a text key does not substitute one namespace for the other. The exported EV-135 standing metadata omits its trailing opaque decision reference (claims.json:95); all case-clause sentences are reproduced unchanged.

**UNKNOWN / NOT RUN.** The full chosen fixture set, original paper rows and historical line adaptations involving those rows, imported duplicate-object hook, execution/capture artifacts, independent decimal process, and external rule/contract/revision bindings are not available here. The code was only read as text. In particular, conformance_data.py:7–8 imports the unlisted helpers; :25–44 and :57–68 delegate to some of their methods; :97–129 cross-check unlisted contract, rules, build, fixture and paper data; :141–158 reconstructs part of the population from those files. The reconstructed `chosen` equality at :172–173 cannot be proved by the catalog alone. Neither the SHA check nor these documentary tests promote a working or draft rule, prove arbitrary Loom behavior, or test an omitted case. Printed historical base/standing labels are not a substitute for their underlying evidence.

## Inventory and gaps

**INFERENCE.** The eight rosters assign each listed case exactly once: pre-run 34, value-order 17, decimal 8, wrong-kind 3, calls-order 7, atomic-debit 11, resources 8, record-binding 2. The same 90 keys appear in the clause map. At the catalog layer they split as 74 `paper.*` labels, ten existing labels, and six local supplemental labels. Six of the 74 paper labels also have local expected rows; the other 78 payloads (289 edges) are unlisted. All twelve local IDs occur once, join to the matrix, and have an unambiguous primary owner. The six local paper-line labels are distinct in 1–74; correspondence to the original paper lines is **NOT RUN**.

There are 14 form IDs (176 edges) and 36 credited rule IDs (197 edges). Every case has a form edge; no entered baseline sentence is blank or whitespace-only, no credited rule is unknown or documentary, and the observable/documentary rule union is exactly the 41 listed rules. The five documentary rows are zero-edge on purpose:

| Rule | SOURCE, claims.json:1348–1354 |
| --- | --- |
| EV-018 | No positive billable temporary witness in B-C09. |
| EV-021 | No genuine unavailable-bound witness in B-C09. |
| EV-033 | Scope of finite evidence only. |
| EV-034 | Separate soundness argument required. |
| EV-088 | Nonempty set search excluded for the B profile under B-C11. |

**INFERENCE, not contradiction.** The primary claim's `forms` synopsis and its linked form edges are not equal sets for any of the eight claims. Ten form labels appear in primary synopses and nowhere as direct case-form edges: B-C02, B-C03, B-C09, B-C10, B-C11, B-F02, B-F06, B-F07, B-O07 and B-O08. The smallest example is the record-binding synopsis at claims.json:486: it lists B-O07, but the two rows at :2213–2238 link only B-F04, B-O03 and B-O05. There is no supplied rule that the synopsis must equal the exact edge set, or independent authoritative form registry in the three inputs. Treat synopsis-only labels as unlinked, not silently fed into coverage. In the corruption checks the original observed form vocabulary is frozen to distinguish drift; this is not a claim about all legitimate future form IDs.

### Local payload matrix

`SUPPORT` means the pinned **expected data** corroborate the clause's projected observation, not that an executable produced it. `MISSING_EVIDENCE` preserves a trace-only, provenance, tariff-authority, or actual-operand obligation even where its numeric projection agrees. All field paths and individual sentences are in `MATRIX.json`; `GAPS.tsv` lists the missing parts.

| cases.jsonl line | Case | Supported | Missing clauses |
| ---: | --- | ---: | --- |
| 1 | trace.argument-order | 11 | EV-043, EV-086 |
| 2 | trace.carry-one-short | 11 | EV-019, EV-086 |
| 3 | trace.borrow-one-short | 11 | EV-019, EV-086 |
| 4 | trace.renamed-offset | 3 | none |
| 5 | trace.renamed-cap-exact | 2 | none |
| 6 | trace.renamed-cap-short | 1 | none |
| 7 | paper.R-mul | 3 | EV-135 |
| 8 | paper.R-demo | 2 | B-C07, EV-095 |
| 9 | paper.R-demo-spare | 2 | B-C07, EV-095 |
| 10 | paper.F-mul-one-less | 11 | EV-086 |
| 11 | paper.F-left-to-right | 6 | EV-043 |
| 12 | paper.F-demo-one-less | 6 | EV-086, EV-095 |

- **INFERENCE, positions and caps.** Claims.json:1621–1628, 2199–2211 and cases.jsonl:4–6 agree with the UTF-8 bytes. Renaming `row[` to `tuple[` moves `#` from byte 18 to 20. In the renamed source `expected.at[2]="20"`, `expected.facts.code_point="35"`, and the status is a pre-start reader refusal. The adapted empty tuple is 19 bytes. The exact-cap row projects a returned empty tuple; shortening just the supplied cap from 19 to 18 projects `tool.source_limit`, `expected.facts={limit:"18", observed_at_least:"19"}`, not started, not bound and not debited. The source/byte relationship is checked; the execution and selector are not.
- **INFERENCE, arithmetic and tuple boundary.** The multiplication pair has expected 24/24/0 with decimal 49, versus 23/3/20 with 21 due and zero failed debit (cases.jsonl:7,10; claims.json:1787–1795,2057–2073). Integer multiplication corroborates the numeral, not the separate oracle/native claim EV-135. The two paid tuple rows expect graph fields [8,0,49] and balances 68/68/0 and 69/68/1. The short row at line 12 expects 67/53/14 and invoice A/R/T/W = 11/4/0/0, total 15. Typed output carrier/projection and expected balances do not expose paid event identities or components. The finite-trace table (claims.json:1132–1307) is intended evidence, not an independently captured trace. The checker uses a finite candidate width model for these selected natural and tuple carrier projections. It does not define their sorts or establish a tariff law in the Loom theory. For example, the borrow result's width is 64 while the prospective R is 65.
- **INFERENCE, smallest order separation.** The path target for `trace.argument-order` is `expected.at[1]=["0"]`, with an unpaid add at definition 0 byte 16. In `paper.F-left-to-right` it is the literal at definition 0, path `["1","1"]`, byte 24. Claims.json:730–758,1308–1338,1951–1981 supplies the intended prefixes and both terminal paths. In the first case, the two inner operands `x` and `1` each contribute one unit in the catalog's intended trace. Holding that premise fixed, swapping just those two paid steps does not change the three-unit prefix total, terminal add path, commutative invoice numerals, or zero failed debit. This is a documentary observation collision, not a reproduced evaluator fault. It separates a tested path field from proof of the whole paid order.

## Controls: containment, targets and alternatives

**SOURCE / INFERENCE.** All 19 roster key sets line up with their target keys; 16 contain a named target and three are roster-only exceptions. All named targets occur in their selected roster and have exactly one matching namespace inside their case. There are 15 one-case rosters, three two-case rosters, and the intentionally empty `zero` roster. No roster contains duplicates or stale catalog labels. Only the two local named targets permit checking the selected expected field. Fourteen named target payloads and all control executions are **NOT RUN**. `GAPS.tsv` notes the underlying evidence gaps.

| Control | Designated case or roster | Namespace and clause | Field | Other catalog clause witnesses |
| --- | --- | --- | --- | ---: |
| wrong-sum | paper.R-wide-add-carry | rule EV-114 | decimal.value | 5 (one co-selected) |
| wrong-product | paper.R-wide-product | rule EV-116 | decimal.value | 4 |
| tuple-order | paper.R-order-a | rule EV-005 | value | 9 |
| argument-order | trace.argument-order | rule EV-043 | trace.path → expected.at[1] | 1 |
| wrong-debit | paper.F-none-one-less | rule EV-092 | trace.invoice | 3 |
| wrong-call-debit | paper.F-call | rule EV-016 | trace.event | 2 |
| wrong-read-debit | paper.F-variable | rule EV-122 | trace.event | 7 |
| wrong-cause | paper.P-unknown-flag | form B-O01 | code | 8 |
| wrong-offset | trace.renamed-offset | form B-F04 | diagnostic.byte_offset → expected.at[2] | 7 |
| wrong-sharing | paper.R-reuse-full-row | rule EV-003 | value | 1 |
| wrong-resource | paper.T-value-limit | rule EV-030 | execution | 1 |
| stale-source | source.refusal-a | rule EV-027 | source_sha256 | 1 |
| stale-build | source.refusal-a | rule EV-031 | build_snapshot_sha256 | 1 |
| stale-profile | source.refusal-a | form B-O03 | profile | 2 |
| stale-meter | source.refusal-a | form B-O03 | meter | 2 |
| stale-input | source.refusal-a | rule EV-028 | input | 1 |
| missing-id | source.refusal-a, source.refusal-b | roster only | missing | n/a |
| duplicate-id | source.refusal-a, source.refusal-b | roster only | duplicate | n/a |
| zero | empty | roster only | zero compared count | n/a |

A field's presence in an expected payload does not attest the actual comparator. For wrong-sum the co-selected `trace.carry-one-short` has the same EV-114 key, but its sentence is about an **unpaid invoice and no returned value** (claims.json:2133; cases.jsonl:2, `expected.value=null`); it cannot support the designated returned-decimal field. Deleting only the target loses that designation with roster-clause support still present. Deleting both cases empties that roster but still leaves four catalog witnesses for the clause. These are three separate predicates: designated target, same-clause witness in the selected roster, and any catalog witness. For the two missing/duplicate roster controls, dropping one member changes the original roster and dropping both empties it; this is not a rerun result or the loss of a designated case field. `zero` is already empty.

## Exhaustive deletion result

**INFERENCE.** `LOSSES.json` includes exactly 90 singles and 4,005 unordered pairs, with named columns and no duplicate scenarios. It compares inverse-set subtraction, decrements on forward memberships, and minimal support-set lookups. The second author script read the returned bytes afresh and checked all rows using 90-bit masks. The 4,095 scenario limit is fully consumed by the exact domain; no scenario was truncated.

| Effect | Single scenarios | Pair scenarios |
| --- | ---: | ---: |
| Any rule lost | 1 | 96 |
| Any form lost | 0 | 1 |
| Any primary claim emptied | 0 | 1 |
| Named target lost | 12 | 1,002 |
| Named target lost with no remaining witness to its clause anywhere | 0 | 5 |
| Named target lost with no remaining witness to its clause in its roster | 11 | 925 |
| Any roster changed | 14 | 1,155 |
| A previously nonempty roster emptied | 11 | 925 |
| Any roster-only control changed | 2 | 177 |

**All sole witnesses.** `paper.P-primitive-arity` alone supports EV-120 (claims.json:1548–1556). There is no sole form witness and no singleton primary claim. Each of the sixteen named targets has only its designated case by definition (all are named in the preceding table), grouped into twelve distinct case deletions. Their different-case alternatives are listed in `LOSSES.json:named_target_alternatives` and do not replace the designated field. The roster-only rows are not singleton targets.

**All minimal two-case losses.** Neither single deletion already loses any clause or claim in the row. Neither of the two listed witnesses remains after both are removed; where a designated control is also affected, remaining clause alternatives are noted separately.

| Delete both cases | Entire coverage or claim lost | Control distinction |
| --- | --- | --- |
| graph.shared-ordered + paper.R-reuse-full-row | EV-003, EV-036 | wrong-sharing loses its designation and all EV-003 witnesses. |
| paper.F-add-one-less + paper.T-value-limit | EV-030 | wrong-resource loses its designation and all EV-030 witnesses. |
| paper.F-left-to-right + trace.argument-order | EV-043 | argument-order loses its designation and all EV-043 witnesses. Either removal alone leaves the other clause witness, not necessarily a control replacement. |
| paper.F-mutual-call + paper.F-self-call | EV-014, EV-015 | No named target lost. |
| paper.F-variable + paper.R-order-a | EV-029 | wrong-read-debit and tuple-order lose their designations; EV-122 and EV-005 still have catalog witnesses. |
| paper.P-syntax + source.trailing-definition-at-zero | form B-F03 | No named target lost. |
| paper.R-wide-input + source.refusal-a | EV-028 | stale-input loses both witnesses; stale-build/source and stale-profile/meter lose designations but their clauses survive (including source.refusal-b). |
| source.refusal-a + source.refusal-b | EV-027, EV-031, EV-032; record-binding claim emptied | Five stale targets lost. EV-028 survives on paper.R-wide-input; B-O03 survives elsewhere. Both nonempty roster-only controls are emptied. |

In total, 11 rules, one form and one claim have two-member support sets, grouped into these eight distinct pairs. Pairs containing a sole witness are not additional minimal losses for that witness.

## Synthetic checks and reproducibility

**SOURCE.** Conformance_data.py:136–140 checks unique nonempty claim membership; :172–173 checks fixture/case coverage; :174–182 checks truthy clause wording and rule accounting; :183–193 checks target key equality, skips `boundary=roster`, accepts a matching clause in either map, and enforces roster membership and uniqueness. It does not look up a target's `field` there. The local adaptation checks at :159–170 are visible; the expected returned decimal is not examined there. `graph_projection` at :71–94 is defined but not invoked by the visible `load_suite` body.

**INFERENCE.** `PREDICTIONS.md` and `SYNTHETIC-FIXTURES.json` were recorded before the check. All 23 predictions matched. The comparison is between visible **necessary** post-binding loader predicates and a stronger standalone audit, not an executed loader result. A real changed serialized input would fail the original approved SHA-256 first. Edits were in memory only; `CORRUPTIONS.json` records failures and the unlisted gates. The observed split is:

| Visible predicate result | Count | Control families |
| --- | ---: | --- |
| Detected | 11 | Duplicate claim ownership (within/across), documentary credit, stale case, empty wording, target outside roster or case clause, duplicate roster member, erased rule coverage, duplicate fixture ID, adapted lexical-offset change. |
| Not detected | 11 | Whitespace wording, two equal-byte-length incompatible exchanges, wrong target field, invented form, unsupported roster label, empty missing-ID roster, wrong expected decimal, wrong invoice, wrong fuel request, cross-namespace alias. |
| Unknown | 1 | Duplicate JSON key: the visible source delegates to the imported object hook. |

Both exchanges preserve key sets, wording truthiness, sentence byte lengths and ownership. In the first exchange, B-O02 says `sub` in the add row and `add` in the sub row, contradicting `expected.facts.event` at cases.jsonl:2–3. In the second, the B-C05 operation and A/R/T/W remain full sentences but belong to the other invoice; `expected.invoice` separates them. The stronger audit reports both sides of each exchange. The 23 successes establish only these detection tests, not exhaustiveness over arbitrary language or catalog changes.

Run in the delivery directory after extracting the three pinned blobs by path to `../inputs` (see `ACQUIRE.log`):

```sh
(ulimit -v 1048576; time env LC_ALL=C TZ=UTC python3 -B audit.py --public-bytes ../inputs --delivery .)
(ulimit -v 1048576; time env LC_ALL=C TZ=UTC python3 -B check_outputs.py --public-bytes ../inputs --delivery .)
```

The checks used Python 3.12.16, Git 2.56.1 and standard library only. They ran serially at a 1 GiB address-space ceiling, with at most 5,000 edges, 32 corruptions, and 4,095 deletion scenarios; actual counts were 373, 23, and 4,095. Clocked logs record versions, commands, exact digests, elapsed time and peak RSS. The optional external timing wrapper was unavailable and **NOT RUN**; the shell timed the checks. The raw inventories and bit-mask check are author cross-checks; independent review has not been routed or claimed.

**PROPOSED, not adopted.** Keep catalog credit and observed evidence as separate fields. Where a negative control is supposed to establish a field, declare the namespace, exact projected field path, minimum evidence kind (terminal record, ordered paid trace, external provenance, or roster), and what counts as replacement. First test whether a prefix-order control with the same expected terminal projection but one reordered paid operand is rejected by the actual evidence comparator once such a capture is supplied. Require it to distinguish the paid order separately from the terminal path before counting EV-043 as fully observed.
