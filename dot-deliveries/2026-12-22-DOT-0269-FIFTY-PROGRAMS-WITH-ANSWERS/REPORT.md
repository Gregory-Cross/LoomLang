# PARTIAL — 50 E3 candidate starts with worked answers

**Verdict.** All 50 frozen linked-exact candidate starts have paper answers, with a separate ordinary-observer reading for every start. We reached all 14 forms and all 91 unordered pairs of forms, and every priced E3 row in at least five documents. Ten 65-bit inputs execute genuine self-tail recursion with overlapping heads. The independent finite audit agreed on all 50 primary linked answers and all 110 feasible derived grant replays (3,567 paid steps compared); it also checked 50 ordinary answers and six further grant checks for the ordinary-only returns. No installed E3 image, exact descriptor file, independent wire decoder, byte capture or native execution was available among the bound inputs. **PARTIAL, author evidence only**, not an installed test bank or gate result. A requirement for five examples of each end under *each* observer separately is not met: ordinary has three single-ground pre-entry and four tool-error examples; the frozen linked-exact panel meets the nine-way target. The different observer behaviour is a finding, preserved rather than changing starts after inspection.

## Reproduce and read

SOURCE: all 18 inputs and their commit and SHA-256 bindings appear in INPUT_BINDINGS.json. Each was checked in the staged public input store. Governing E3 edition pin: 7bae139e15a710fc57c1136afbb8a795c8b267cc. E3/EDITION.md §E3-a calls for a separate descriptor digest; we have the prose's digest e72c0d21614c333e4a4f9c92c7f45d6eea9b1cce69246ea524d5b57d4b45e72e but not the descriptor bytes. K0/H0 are candidate labels, not authenticated descriptor or installed-build identities. The E3 edition itself is labelled proposed draft.

* FREEZE.md fixes the 50 cases before evaluation. STARTS.jsonl is the single document bank; line i is the exact candidate document Sii, including its LF. Extract a line as a separate file; do not feed the whole JSONL bank as one E3 start. DOCUMENT-INDEX.json binds each line's SHA-256 and size.
* ANSWER-INDEX.json identifies one JSONL answer row in ANSWERS-01 through ANSWERS-04 per start. The row's `actual` is the linked-exact prediction for the document; `ordinary_override` is null when the ordinary prediction equals the same ledger/projection minus the linked sample, or contains the fresh ordinary prediction where it differs. `actual.ordinary` is the normalized ordinary value/stop/failure of the admitted linked run; add `actual.linked_exact_sample` for its linked projection. Do not use that ordinary field in lieu of an explicit ordinary override. The private ledger is a readable author normalization, not expected wire bytes. Each paid row carries site, run-wide visit, activation, 1-based local event ID, invoice, pre-pair and post-pair, previous paid count, and content or transfer; call rows also give ordered distinct earlier payment IDs. Return and interruption propagate; no structural fee or invented receipt. The record for cuts holds pre-pair, original unpaid site and both applicable deficits. Runtime records include ordered matched-head attempts.
* The `minimum_sufficient` pair is for the program's healthy full trajectory under the fixed schedule and admission, not the reduced actual grant of a fuel cut. The answer contains full pair, work-minus-one and construction-minus-one replays. For scheduled stop before quote, enough for preceding events suffices; for after hold it also has to fund the live pair, although no debit follows; for after commit it has to pay that event. A failed call's target is that failure, not a fabricated successful return. For refused documents no applicable linked execution bound is given. Three selection-only refusals can execute ordinarily; their ordinary minimum and replays are given separately. A zero minimum axis has no legal one-less natural grant. Minimum claims are conditional on this finite paper trajectory and fixed price rules.
* generate.py constructs the frozen candidate documents and analytic bounds. model.py computes semantic paid prefixes and both observer readings. independent.py uses direct per-family arithmetic and independently written site-tape templates, not the interpreter or generator, to check answers, event order, settlement, sample, and minimum pair. It checks the negative document conditions directly. This is a second computational method, **not** a second author or verified external implementation. The code covers this finite bank, not all E3 inputs. Reproduce with `python -B generate.py && python -B model.py && python -B independent.py` in a scratch copy of the packet; author runs were serialized and capped at 1 GiB. See MODEL-LOG.txt, INDEPENDENT-LOG.txt and COVERAGE.json. 
* The paper model does not reproduce complete E3 private fragments, origin-ticket identities, interned formation names, physical holders, header/slot access probes, cleanup or native stdout/stderr; a content result is not evidence of these. In particular arithmetic work-cut records expose header-derived width sets, not actual digit-access behavior. The Python calculation can know the counterfactual result; E3 evidence may not claim its exact measured width when funding failed. No host crash or actual memory interruption was induced; scheduled causes in S26–40 are synthetic labels under the described E3 hooks only.

## Frozen coverage and results

INFERENCE from the ledger and independent audit, linked-exact primary panel (40 admitted trajectories, 10 negative starts):

| End | Linked-exact documents | Ordinary documents |
|---|---:|---:|
| returned | 10 | 13 |
| work cut | 5 | 5 |
| construction cut | 5 | 5 |
| committed unmatched failure | 5 | 5 |
| scheduled before quote | 5 | 5 |
| scheduled after full hold | 5 | 5 |
| scheduled after Commit | 5 | 5 |
| single-ground pre-entry | 5 | 3 |
| document/static tool error | 5 | 4 |
| **total** | **50** | **50** |

All syntax counts below are numbers of distinct documents, not occurrence multiplicity. The reached column counts entered expression form (entry or matcher for the structural labels), which is distinct from a fully obtained quote or payment. S01–10 reach every form together; thus every one of the 91 possible unordered pairs of 14 forms occurs in a single reached trajectory, not merely across the aggregate. Quote-row counts properly exclude a before-quote hook at the very site.

| Form | Written | Reached (linked) |
|---|---:|---:|
| entry | 50 | 40 |
| literal | 45 | 35 |
| local | 42 | 40 |
| call | 16 | 15 |
| let | 11 | 10 |
| tuple | 25 | 25 |
| case | 26 | 25 |
| case_of | 11 | 10 |
| add | 21 | 20 |
| sub | 10 | 10 |
| compare | 10 | 10 |
| length | 10 | 10 |
| get | 10 | 10 |
| rule-selection | 15 | 15 |

All 18 priced rows in E3-b (including natural vs wrong-kind and the three Get routes) have at least five linked documents reaching a quote. These form and row measures differ: outer tuple syntax in scheduled runs is entered but never reaches its quote. 918 actual linked payments. Of 120 nominal grant variations for 40 admitted linked cases, 110 are legal natural grants and 10 would use negative construction. Every legal W-minus-one gives a work cut; all 30 legal C-minus-one give a construction cut. See exact coverage and per-start tapes in the data. All 10 broad starts use inputs of bit width 65 and loop 2, 3 or 4 times. The selected head order is fallback repeated k times followed by the first equal-order constructor head; the latter overlaps the variable fallback and must win. Logical replacement is distinguished from merely re-entering: one initial ordinary transfer followed by k self-jumps in whole-result position. This does not qualify physical stack depth.

The paper domain excludes asked, guard failure, result-map exhaustion, stopped build, and uncontrolled resource/tool incompleteness as admitted execution ends; these belong to other profiles or host-delivery evidence. SOURCE: E3-a excludes guards, result_maps, loops, statement and other modes; RESULT.md RC0 concerns a supplied result map, OUTCOME.md O1–O8 is a wider classification, OBSERVATION.md §Rules covers separate evidence and qualification. We neither invent E3 starts for those domains nor claim controlled scheduled stops are actual failure/recovery tests.

## Five hand-price examples: independent algebraic derivation

SOURCE: E3-b tariff table; ADD.md §Price and transition; SUB.md §§Domain and price, First unpaid event or return; COMPARE.md §Work row; CASE.md §Case contribution one; GET.md, LENGTH.md §§Transition; CALL.md §Price and evidence. INFERENCE: the analytic total (used by the generator before evaluation, expanded by component here) is derived from the frozen family algebra with x=2^64+i, n=k=2,3,4 and every accumulator between x and x+k. Every such natural has width 65. Let b=bits(k).

The subtotal before loop body (both entry and call included) is:

| Component | Work | Construction |
|---|---:|---:|
| entry | 1 | 0 |
| A Add(x,1), two reads | 298 | 65 |
| B Sub(x+1,1), two reads | 297 | 65 |
| C Compare(x,x), two reads | 302 | 2 |
| D Tuple(x, order.equal(empty), k), three reads | 73+b | 4 |
| E Length, one read | 4 | 2 |
| F Get index 2, two reads | 6 | 0 |
| G option.1(k), one read | b+3 | 2 |
| H analysis subject and selected payload reads | 2 | 0 |
| wrong-kind Add, Sub, Compare, each two reads and edge | 15 | 0 |
| wrong-kind Get | 5 | 0 |
| wrong-kind Length | 3 | 0 |
| outside Get index 3 | 6 | 0 |
| initial Compare, other two reads, three-argument call | b+26 | 2 |
| subtotal | 1041+3b | 142 |

For the large arithmetic a=65, b'=1, p=bits(2(65+1+2))=8. Work add=296, sub=295, construction 65 both. Compare equal width 65 has p=9 and work=300, construction=2. The structural let and case analysis add no charge. Ordinary cases contribute one. The Get lengths are from operand headers, not resulting width. A fallback loop iteration has:
- Sub(n,1), including two reads, work 4bits(n)+21 (p=4, so 4bits(n)+5+16); construction bits(n−1).
- Add(acc,1), including two reads, work 298 and construction 65.
- Compare(n−1,0), including two reads, work 26 if n=1,2, or 25 for n=3,4; construction 2. Two following local reads and the self call add three work and zero construction.
- Thus iteration n=1 costs (352,68), n=2 (356,68), n=3 (355,69), n=4 (359,69). Stop head's local costs (1,0), no call-entry charge. Sum in descending n, not equal-value shortcuts.

| Start | k | Direct result (x+k) | Hand total (W,C) | Final pair |
|---|---:|---:|---:|---:|
| S01 | 2 | 18446744073709551619 | (1756,278) | (0,0) |
| S02 | 3 | 18446744073709551621 | (2111,347) | (0,0) |
| S03 | 4 | 18446744073709551623 | (2473,416) | (0,0) |
| S04 | 2 | 18446744073709551622 | (1756,278) | (0,0) |
| S05 | 3 | 18446744073709551624 | (2111,347) | (0,0) |

All five match the computed tapes; equal tariffs for S01 and S04 do not identify their distinct returned content. Every funding minimum follows because debits on the healthy trajectory are nonnegative, all paid events preserve the prefix and a full reservation at the scheduled stop must fit. Removing one total unit makes some priced event unaffordable or prevents reaching the scheduled boundary. This is not a claim about resources outside these two allowances.

## Compact worked end controls

- S11 Add(2,1), work grant 30 and C=2. Entry and two reads spend (3,0), Add requires W=28, so the available 27 refuses and no debit occurs. Width set `{2,3}` from headers gives deficit image `{0,1}` and not an exact construction size. Ordinary stop work, linked sample zero with (27,2). Full alternative (31,2) returns 3; (31,1) cuts on measured construction.
- S16 uses that full work and one less construction, spends (3,0), releases the sizing reservation and stops on construction. This differs from S11 even though neither paid Add.
- S21 call f(2,2) executes both local reads plus entry and pays the ready call. Natural 2 cannot match order.1(empty), so nearest failure keeps both arguments in order and held=[]; (4,0) total, zero extra price for failure.
- S26 (before-quote) has grant (3,0) and stops at main.some with three commits, zero reservation; S31 (hold) grants (6,2), same three commits and final availability (3,2) after canceling (3,2); S36 (commit) grants (6,2), four commits, final availability (0,0), purchased sample (3,2) at the stopped event. The outer tuple never quotes. Source E3-e distinguishes these phases; they are scheduled predictions, not physical memory tests.

## Source boundaries, competing readings and corrections

SOURCE excerpts below are from the hash-bound files, and preserve their standing. Where sources govern earlier profiles or a wider scope, not silently imported:

* E3-a says “Reject admission_mode, rule_mode, guard_mode, reading, loop, divmod, guards, nullary calls and answer adapters.” PROGRAM-INPUT.md §The document describes earlier B4 rule_mode and B8 sharing. Its §E3 case formation and comparison specializes both, also saying “Omit all three modes”. Our documents intentionally omit them, enforce the written-site tree and use no implicit guards or loop opcode. The tail loop is ordinary self recursion, per E3-c.
* CASE.md §Argument forms with no contribution describes ordinary-case absence in b4-pair; §Case contribution one says “an ordinary case contributes one work unit, just as a tuple does.” E3-b explicitly says h is natural width or one on every tuple and every case. Thus S01–10 ordinary-case wrong-kind operands are admitted by the E3 candidate, not given the older contribution fault. No G28 rule is transferred.
* ANALYSIS.md §Using a structural return says a bare structural return “supply[ies] no new paid event”; E3-c says “Accept bare none in fields, payloads, subjects and written call arguments. Preserve structural origin.” Also requires distinct position suppliers, preserving outside subject payment. Our call positions use individually paid compare/local events; no bare-none call-argument ambiguity used. Do not conclude a new proof of all structural-origin assignments.
* ANALYSIS.md §Governing clauses leaves whether else takes outside-choice subjects open. E3-c and PROGRAM-INPUT.md §Case analysis and rules specify Reading A and structural none on other kind/choice. The broad analysis hits a selected own-choice arm; no alternative else-scope ruling. S50 is a static B14 example, not a run that takes an outside arm.
* E3-a requires selection shape for both observers; E3-d expressly says “Ordinary ignores selection faults after syntax.” The historical general PI rules also only establish selection identity/visit faults for linked-exact. This is the material qualification to FREEZE's initial shorthand about five pre-entry and five tool-error starts. In the unaltered bank, S42 (visit zero), S43 (unknown selected site), S44 (structural selected site) execute ordinarily and return respectively 0, 0, 1. Their minimum work pairs are (2,0),(2,0),(3,0); one-less work cuts. S49 has both missing W and visit-zero: linked has two grounds/void prefix (predicted exit 2); ordinary only missing required grant/one report (predicted exit 0). Selection *syntax* is still checked both. No grant repair of a linked selection fault is suggested. This is an observer-specific distinction, not a source contradiction.
* E3-d says “Several grounds use the existing exact-count diagnostic with exit 2 and no records.” E3-d also says a live analysis directly under a primitive after peeling let bodies gives exit 2; no look through calls. S46–50 are safe document/static contrasts. We predict classes and counts, not exact installed diagnostic prose, stderr bytes or probe offsets.
* RESULT.md RC0 requires a supplied result map and check resources. E3-a forbids result_maps here: no such operation is charged or executed. OUTCOME.md includes broader possible ends beyond this trial. OBSERVATION.md §Observers stresses purchased fields; private ordered payments do not follow from an ordinary result alone. E3-e further specifies byte, sample and host-interruption rules; REFERENCE.md says its remedies require fresh capture. No complete byte evidence exists here.
* E3-a requires descriptor bytes bound independently and E3-g says “No freeze, execution, qualification or advancement here.” Our use of a candidate profile assumes the written tariff table and admitted source clauses. Since the literal descriptor and installed image are not supplied, neither an exact installed admission nor byte-compatible replay is asserted. This unresolved premise applies to every answer. E3/REFERENCE.md lists specific remaining reference/frontier work; that list is not installation evidence.

## Integration

PROPOSED: use the bank as candidate independently reviewed expected answers after sealing the actual descriptor/grammar, checking source-to-document correspondence and collecting fresh ordinary/linked reference captures. A reviewer should next check S42–44 and S49 separately, compare the scheduled phase controls and independently derive private origin/identity witnesses for the wide recursion. If a form/price discrepancy emerges, report and fix the source-bound candidate rather than retrospectively changing the frozen selection. No conclusion about speed, native correctness, physical bounds, governance, or milestone advancement.
