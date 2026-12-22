# PARTIAL — Loom design/evaluator correspondence (0214)

**Verdict (INFERENCE).** No demonstrated incompatible ordinary return on a common admitted input emerged from this bounded desk audit. One particularly actionable standing discrepancy is the fixed slice-1 allowance for inserted guard/check failures: DESIGN explicitly calls it open whereas GUARDS explicitly reports an owner decision. A second, qualified record-level difference concerns the all-variable rule criterion in DESIGN versus E3. Several other apparent differences are scoped trial settlements of general open choices, not contradictions. The current design distinguishes exact semantic obligation from an implementation's evidence, and the pages distinguish historical/frozen and proposed trials. They should not be collapsed into one execution spec.

**SOURCE boundary:** public commit `1ed640407fbb42eec97961bb06c82008104670e8`, the 21 named files in INPUT_BINDINGS.json, and no other project source. All supplied public hashes reproduced. No implementation, test execution, native build, or git history comparison. A page's attribution of an owner decision is evidence of what the page says, not independent access to the owner's decision. All chronology not explicit in those documents is UNKNOWN.

## Deliverable and coverage

- [MAP.tsv](MAP.tsv): 175 line-addressed operational clusters. Each identifies the design section, applicable page(s) and their line(s), standing/scope, disposition: 64 SAME, 75 NARROWER, 29 NOT COVERED YET, 7 DIFFERENT. A cluster may collect a number of related claims; these counts are not individual sentences. SAME means agreement on the identified clause and common scope; NARROWER means a page covers only a trial/projection or one subcase; NOT COVERED YET means no corresponding rule located in the supplied pages; DIFFERENT means a documented change in criterion, standing or chosen report, not necessarily a logical incompatibility.
- [REVERSE.tsv](REVERSE.tsv): 51 page-to-design entries, including exact scoped trial ground names, witness fields, identities, prices, framing/projections, refusal records and typed-vs-untyped limits. This is a separate pass, not an exhaustive count of page sentences.
- [QUOTES.tsv](QUOTES.tsv): 37 short verbatim snippets, all independently checked as substrings of the specified source lines. Locations in MAP/REVERSE abbreviate the evaluator basename (STORE=STORE-IDENTITY, PI=PROGRAM-INPUT, E3=compiler/m2/editions/E3/EDITION.md, HOW=HOW-WE-SPECIFY, D=DESIGN).
- [CENSUS.tsv](CENSUS.tsv): mechanical inventory over all 3,021 design lines; 1,727 text units (paragraph, table/bullet line, or code fence). 1,203 overlap at least one map row (not proof that every sentence is mapped); 209 units not separately adjudicated; 189 open-index units; 119 test-index bullet items plus five other units in that index; 2 individually isolated pure plan/test units excluded. The test-index items and isolated units are distinct, so 121 counted plan/test units excluded on this classification; mixed-purpose paragraphs and aims not separately isolated are not counted as exclusions. The 189 open-index entries are not an aim/test count. See CENSUS.log and inventory.py. In particular, broad research, effects, dependent sorts, trails, optimizer/representations and later-slice chapters are not exhaustively decomposed.
- **PARTIAL because this is not the complete statement-by-statement census required for a universal coverage finding.** The 209 unmatched units plus unseparated mixed paragraphs in the 1,203 overlapping units remain. No test claims or code conformance claims are licensed.

## Ranked differences and how to distinguish them

### 1. Admission / possible run failure: inserted guards (R023; strongest standing discrepancy)

**SOURCE.** DESIGN §1.46 L310: “It admits the unmatched-call failure of §1.51; the guard-failure question there stays open.” §1.51 L336: “Open: does the bound also admit the failure of a guard a build put in (§7.6)?” GUARDS L5: “The project owner decided that the fixed slice-1 bound admits the possible failure of a guard or check inserted by a build.”

**INFERENCE.** Use one admitted positive-arity call, `top(x)=f(x)`, with supplied membership or condition test on x=0 returning the admitted false truth case. Assume separate configuration, declaration, handle and test-call premises pass and balances suffice. The page orders the test before the target call quote (GUARDS L9–18); it admits the prospective failure to the slice bound and has an exact failing-test route. DESIGN gives the guard-failure form (§10.3 L1459) but explicitly leaves slice admission for this failure open. Thus the design alone does not establish the page's start is allowed under the fixed bound; it does not establish refusal either. The separating obligation is whether to admit the possible effect, before any claim that the test executes. The page may use a settled trial convention; the differing status is explicit. UNKNOWN when the rule was adopted relative to the prose.

### 2. Result check outcome, distinction from fuel/host stops (R056)

**SOURCE.** DESIGN §7.7 L1050: “Open: what a refused result and an exhausted check each are in the reference run, and which manifest entry each has, is not specified and is owed.” OUTCOME L63: “Rejected makes the run's end failed((f, result, ⟨r⟩), held).” And: “Exhausted makes the run's end checkstop(c, call locus) with the pair after the body's last event.”

**INFERENCE.** One ordinary identity body `f(x)=x` returning the natural 0 under adequate W/C; supply result check c with map verdict rejected, then change only the verdict to exhausted. O6 emits the reached check witness, rejects with value 0 and held set in the first, or ends with checkstop naming c at the unchanged post-body pair in the second. Absent a reached result there is no check verdict on a bypass (OUTCOME L64). DESIGN requires the result check but does not settle these two run/manifest dispositions. This is explicitly an RC0 revisable trial; O6 even says the broader open question stays open. It is a scoped solution to a design gap, not a contrary universal answer. UNKNOWN when its trial was adopted.

### 3. Head coverage / manifest effect (R085; conditional record criterion difference)

**SOURCE.** DESIGN §10.2 L1452: “Outside this shape and the last all-variable rule, coverage is unestablished in slice 1.” E3 L126: “head_coverage mapping ruled definitions to "all-variable-head" if any head consists solely of variables, else "coverage-unestablished".”

**INFERENCE.** Consider the ordered conceptual two-rule table `f(x)=0; f(a.0(y))=0`, with a declared two-case carrier (with a natural payload in case a.0) and unique resolved binder identities, both bodies returning the natural sort, and a well-formed input. The second head is unreachable; the first all-variable head always matches. The table is neither one rule per constructor nor last-all-variable. D's conservative proposed criterion records coverage unestablished and includes possible unmatched-call; E3's a3b-pair unguarded manifest criterion records all-variable-head and no such effect for this sole ruled definition. Both return via the first head. These are conditional records on matched head-table shape; the design's typed source profile and E3's evaluator descriptor are not established as identical admitted domains by these files. It is a potential documentation mismatch with materially different effect metadata, not a proven semantic failure or evidence of a wrong executable. The all-variable-first variant and its reversed-order control are a cheap test of the intended scope. UNKNOWN whether the narrower wording was intentionally strengthened in E3 or merely editorial.

### 4. Theory identity / reordered declarations (R031)

**SOURCE.** DESIGN §2.5 L510: “Open, for the project owner: what makes a theory the same theory, that is, which of its content its id is made from, and with it whether reordering the same declarations changes the id.” STORE L38: “A reorder is a different theory; equal content in equal order is one theory.”

**INFERENCE.** Compare two theory descriptions containing independent distinct declarations A then B and B then A. In the paper ordered-identity trial they have different theory identity even after matching declaration references correctly. DESIGN leaves general theory identity open. No execution or hash collision is needed. STORE L7 scopes the choice as a paper trial; the general question (including recursive/canonical identity) remains separate. Date UNKNOWN.

### 5. Pre-entry refusal shape, multiple causes (R073)

**SOURCE.** DESIGN §8.8 L1226: “whether each admission refusal is carried in a record or only in a diagnostic, and the forms of these reports, remain open.” E3 L108: “Several grounds use the existing exact-count diagnostic with exit 2 and no records. One ground ends the purchase with its report.” OUTCOME L32: “a start with both faults reports both causes in the fixed order configuration, admission, and marks the order unresolved.”

**INFERENCE.** A logical offered start with both missing required meter configuration and an independently invalid offered admission mapping, excluding unrelated faults, provokes both ground categories in the comparison. E3's multiple grounds convention gives an exact-count diagnostic and no records; OUTCOME's D1 convention exposes both pre-entry causes, in presentation order but leaves priority unresolved. Neither implies a semantic execution started. This is a comparison of separately defined offer/report descriptors, not proof that the same encoded start is in both descriptors' accepted syntax. The design leaves the form open; a scoped settlement should be labeled by descriptor. Chronology UNKNOWN except that the E3 text explicitly preserves prior frozen conventions.

### 6. Ordinary positive-arity call fee / supply assignment (R129)

**SOURCE.** DESIGN §15.12 L1979: “These prices are for a new reference profile.” Its L1983 table includes “ordinary call after its argument, or completed eligible memo hit” at one W, zero C, and says body entry is not charged a second time; pricing table is proposed. CALL L17: “The owner chose t(k) = 1 work unit for ordinary calls with k ≥ 2 and required the prepayment check below.” CALL L27: “The final refused call, if any, participates because its arguments were already obtained.”

**INFERENCE.** `top(x)=f(x,x)`, `f(u,v)=u`, with initial (4,0) allowance under the indicated price row. Entry, both read occurrences and call cost 4 W; body local read is not yet afforded. At (3,0), after both reads the call quote refuses; both distinct read witnesses still participate in the prepayment assignment. The design table predicts the same numerical price, not that specific origin assignment as a complete record rule. CALL adds provenance/coverage to the positive-arity candidate. No numerical disagreement or nullary implication. The page attributes its positive-arity decision to a dated November owner decision; the design continues labeling the whole pricing table proposed. UNKNOWN why no narrower standing is visible there.

### 7. Let tariff and language layer (R160)

**SOURCE.** DESIGN §21.4 L2518: “The written form and charge of a let are open.” LET L11: “Extension, forwarding, discharge and propagation are structural and introduce no separate event.” DESIGN §15.3 L1881 already gives the decided P-Let rule with the second evaluation beginning at the first result's remainder. E3 L38: “Evaluate initializer once, extend the same activation, evaluate the body, discharge and forward.”

**INFERENCE.** In the ordinary evaluator trial, `top(x)=let y=x; y` with (3,0) pays entry, initializer read and body read and returns x. A hypothetical separate let charge of one would stop at an event, but it is not another rule actually prescribed by D. D's decided evaluator equation is consistent with LET; the open statement concerns broader written form/charge, including continuation translation. This is a standing/layer clarification, not a tariff conflict. Exact dates UNKNOWN.

## Important non-conflicts and one comparison caution

1. SOURCE D1979 decided case contribution one; CASE L15 “It supplied no amount for other cases.” CASE explicitly retains the historical frozen descriptor, then states the new case rule (L77–79). E3 L27 implements the newer contribution in its scope. INFERENCE: ordinary nested case formation can acquire a price in the new profile without retroactively changing the frozen case row; do not use the old profile's unresolved amount as a contradictory answer. In the new table, two unary case constructions from natural zero cost 3 W, 2 C each (entry/local together 2 W), giving (8,4), not a claim about an older descriptor.
2. SOURCE DESIGN §16.2 L2033 Q-CaseNone runs no branch. ANALYSIS L107: “Where the required assignment cannot be verified, the offer at that quote stays outside this trial.” E3 L65: “For an outside subject keep its supplying payment. A chosen body supplies its own last producer instead.” INFERENCE: in an ordinary call argument consisting of analysis on an outside-kind natural, the subject read has already paid. The structural no-branch case contributes no separate event; that existing producer is the eligible assignment in E3. Absence of a separately charged result-making event does not mean no eligible origin. Where the assignment cannot be established, the narrower trial refuses instead of pretending it has a payment.
3. SOURCE DESIGN L1245 asks for corresponding request arguments to be equal observations; OBSERVATION L37 compares “the port, occurrence and argument bytes at corresponding positions.” INFERENCE/UNSURE: equality of semantic arguments alone does not require equality of unrelated raw implementation sites. If the occurrence field is a normalized corresponding reference site, the two statements can coexist. If it is a raw machine-site identifier, replay could over-refuse an otherwise corresponding run; this is a question for a matched correspondence fixture, not an observed discrepancy. No request executions were made here.
4. SOURCE DESIGN L1292 compares held names and raising activations; OWNERSHIP L78 says the Account holder remains the last recipient. INFERENCE: a root-held duty with an interruption inside a callee can have root as holder and callee as raising activation. These are different fields and both are needed.
5. SOURCE DESIGN L2526 starts a logical fresh name count at 0; E3 L59 starts a canonical ordinary-data interning miss counter at 1. INFERENCE: the counters identify different objects. Likewise depth and activation identifier differ. Do not change their origins to make diagrams look alike.
6. SOURCE DESIGN L2025 checks each case against its own name, count and number; CHOICE L46 limits offered descriptor membership to declarations or built-ins in its trial. INFERENCE: this narrows admissible offers; it is not equivalent to claiming that the full typed source accepts an undeclared descriptor.
7. SOURCE D §16.6 A3 directly analyzed primitive operand restriction and E3 L69/L112 B14 cover live sites and leading-let peeling. INFERENCE: not a restriction transplanted through arbitrary a function body, and no claim that all later full-language primitives use the same trial.
8. SOURCE HOW L50: “Rule and text can disagree, and neither wins silently.” The standing tags are local to the indicated statements (D L15). INFERENCE: preserve the open, proposed, decided, and historical status instead of using a new descriptor to rewrite old evidence.

## Terminology crosswalk (INFERENCE; source roots)

| Word | Distinction that matters | Source anchors |
|---|---|---|
| evaluator | Untyped/limited direct value-language descriptor vs complete Loom typed-source reference semantics | D §0.4, §15; PI L30–68; E3 L7–15 |
| literal | Source literals/types vs offered pooled composite value name and literal read | D L1008, L1865; PI (input/value declarations); E3 L15–23 |
| name/identity | Canonical node content vs logical fresh duty vs resolved binder occurrence vs declaration/theory position | D §2.5, §13.2, §21.1–2; STORE L17–38; OWNERSHIP L11–15; E3 L59 |
| site/visit | Written static occurrence vs reached event and its visit; no new written occurrence just because invocation recurs | D §1.24, §8.2; ENTRY L7–18; E3 L122–128 |
| consume | Use occurrence count vs actually consuming a held obligation | D §1.32, §21; OWNERSHIP |
| held | Duty holder, exceptional held set, or private meter reservation are not interchangeable | D L1292, §15; OWNERSHIP L78; OUTCOME L42; E3 L124 |
| fuel | Historical scalar reference vs paired W/C vs allowance of an independent check | D §0.4, §15.12; ENTRY L15–18; OUTCOME L42,63 |
| failure | Semantic failure, check refusal, pre-entry refusal, transport/host stop: separate | D §7.7, §8.8; OUTCOME L32–65; E3 L108 |
| record | Reference logical end, witness/capture, partial bought projection, or whole offer diagnostic | D §8.8–8.9; ENTRY L26–36; OBSERVATION L9–49; E3 L124–126 |
| admission | Theory/sort membership, structural document admission, or pre-entry offered scope | D §7, §10; GUARDS L5; PI L58–68 |
| guard | Named supplied membership/condition check vs physical build/storage guard | D §7.6, §10.3; GUARDS L5–18 |
| choice | Constructor discriminant/name vs a general nondeterministic/effect choice | D §1, §16; CHOICE L46; E3 L15–23 |
| comparison | Primitive arithmetic compare vs tracked request equality vs published observer comparison | D §8.9, §16; OBSERVATION L37; E3 L30–31 |
| activation | Logical invocation identity distinct from depth, and from physical continuation holder | D §8, §21; OWNERSHIP L78; E3 L124 |
| commit | Paid joint event publication, not transport completion or final result | D §18.1; E3 L124; OUTCOME |

## Owner-decision repairs (PROPOSED; none applied)

Ordered by admission/result, then price/record, then words. These are proposed document edits, not new settlements.

1. DESIGN §1.46 L310 and §1.51 L336: identify the reported owner settlement permitting inserted guard/check failure under the slice-1 bound, explicitly preserving distinct pre-entry premises. Confirm the owner record before changing the standing.
2. DESIGN §7.7 L1050 / §8.8: cross-link the O6/RC0 supplied-map trial with separate rejection and checker-exhaustion ends, leaving the general result-check/manifest choice open.
3. DESIGN §10.2 L1452 / E3 L126: decide whether coverage at the typed source boundary stays conservative or includes any all-variable head, and say whether the E3 field denotes the same property. Add first-all-variable plus dead-last-rule as a controlled distinguishing head table.
4. DESIGN §2.5 L510: distinguish the explicit ordered declaration identity of the paper STORE trial from the still-open full theory identity.
5. DESIGN §8.8 L1226: distinguish descriptor-specific multiple-ground diagnostics (E3) from D1 pre-entry cause presentation and state that ordering a cause list does not settle refusal priority.
6. DESIGN §15.12 L1979–1983: label the adopted positive-arity one-work ordinary call row and its prepayment-origin requirement separately from the proposed table, without assigning a nullary price.
7. DESIGN §21.4 L2518: distinguish the full-language written let and continuation-lowering question from the decided P-Let evaluator rule and its scoped no-added-event accounting.
8. DESIGN §16.2 L2033 / §15.12: clarify that a structural no-branch result may use an eligible previously paid producer in the scoped analysis trial, without claiming a new payment or admitting an unverified assignment.
9. DESIGN §8.9 L1245 / OBSERVATION L37: define whether corresponding occurrence/byte fields refer to normalized reference identities and compared observation bytes, explicitly separate from physical implementation sites.
10. DESIGN §21 / §13.2 / E3 implementation records: link the separate logical obligation-name, canonical data-miss, activation and written-binder namespaces rather than calling them one fresh-name counter.

**Overall (INFERENCE).** Start with the guard-bound standing and head-coverage criterion, then label the scoped result/pre-entry/call settlements. The remaining work is a finer statement-level adjudication, including full-language domains absent from the evaluator pages, and a second independently prepared crosswalk. The supplied files support neither a blanket consistency certificate nor a blanket design fault.
