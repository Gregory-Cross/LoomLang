# Ten independent first tasks (draft for owner)

**PROPOSED** throughout: these are invitations to prepare small evidence packets, not assignments, adopted rules, permission to integrate, or a promise of acceptance. **SOURCE** anchors accompany each. A contributor needs only the files named in that packet at the exact public commit 7bae139e15a710fc57c1136afbb8a795c8b267cc; no cross-packet dependency. Each suggested folder is a new isolated directory in a contributor's own copy, not a change to Loom's existing sources. These tasks avoid unstable surface syntax, value names and wire formats. The semantic tables and rates cited as proposed must remain explicitly versioned; a later rule change can leave a proof, control or comparison useful, while invalidating that version's numerical predictions.

## E01 — Evening, no coding: map the open evidence gates

**Purpose (PROPOSED).** Make the remaining evidence work understandable to somebody who has never used Loom. Distinguish a request for evidence from evidence that actually exists. Provide a small map a human can verify without building anything.

**SOURCE:** QUESTIONS.md lines 3–13 supplies the five dependencies; REFERENCE.md lines 7–21 names discriminating evidence and 23 says no patch or run included. All five fit tests: own folder / existing files untouched / public only / five-row anchored check / useful even if names or layouts change.

**Paste into an assistant:**
```
Work only from public https://github.com/Gregory-Cross/LoomLang at commit 7bae139e15a710fc57c1136afbb8a795c8b267cc. Read in order:
1. compiler/m2/editions/E3/QUESTIONS.md
2. compiler/m2/editions/E3/REFERENCE.md
Do not follow other links, run code or change any existing file. In a new isolated folder contributions/first-tasks/e01-evidence-map/ create MAP.md. Use the five dependency rows in QUESTIONS as the row IDs, not five arbitrary REFERENCE rows. In each row explain the unresolved question in plain language, give one concretely discriminating observation demanded, say which evidence is actually supplied by these two documents, and separately state whether closure is established by these inputs. Cite source line numbers. A proposal or predicted trace is not a captured run; missing evidence here does not establish global absence. Label SOURCE, INFERENCE, PROPOSED, NOT RUN. Self-check: exactly five distinct row IDs, each with anchors in QUESTIONS and a relevant part of REFERENCE (or a clearly marked missing match); no closure assertion without supplied evidence. Finish with a one-paragraph explanation of why a ledger and receipt differ. Do not submit, contact anyone or run tools beyond reading these documents and writing your new folder.
```

**Deliver / review:** MAP.md one table, one paragraph. Greg can compare the five row identifiers and one quoted anchor each against the two documents; the gate disposition must not overstate the explicit no-closure sentence. Usual mistakes: treat a plan as receipt; infer a linked file is absent; confuse gate order with completion dates.

## E02 — Evening, no coding: interruption balance ledger

**Purpose (PROPOSED).** Explain the distinction between reserved resources and spent resources with small arithmetic. Produce a finite set of paper controls useful for a future trace checker. Avoid binding those controls to any JSON spelling.

**SOURCE:** BYTE-CASES.md lines 3, 52–67 and OBSERVATION.md lines 55–66. All five fit tests: own folder / no edits / public only / 12 pair equalities and four bad rows / independent of spelling and wire format.

**Paste:**
```
Read only these public files at https://github.com/Gregory-Cross/LoomLang commit 7bae139e15a710fc57c1136afbb8a795c8b267cc:
1. compiler/m2/editions/E3/BYTE-CASES.md (introduction and Interruptions)
2. docs/spec/evaluator/OBSERVATION.md (Rules, then Exported paid windows)
Create only contributions/first-tasks/e02-balance-ledger/BALANCES.md in your own isolated copy. No coding or build. Transcribe the twelve paper Stop rows in four event families. For each family infer the initial allowance once using the before-quote row's total committed amount plus settled available amount; hold that initial allowance fixed for the other two rows. Report the boundary, inferred start, committed pair, reservation before cleanup, selected debit, available after cleanup and whether the selected event paid. Check six facts per family: three conservation equalities, no selected debit before commit, the selected debit at commit equals the hold reservation and the increase in total spent, and the held row's reservation was not counted as expenditure. Plant one alteration per family: subtract the outstanding reservation from the reported available after hold, leaving all else fixed. Show each altered row violates conservation. Explain why the check is internal consistency of predictions and not independent evidence of an actual run. Cite the source lines, label SOURCE/INFERENCE/PROPOSED/NOT RUN, use componentwise ordinary arithmetic, and do not edit or submit existing files.
```

**Deliver / review:** one 12-row ledger and four one-change failures. Greg can add pairs and check that the original initial balance in each family is shared; verify at least one hold row and all four planted negatives. Usual mistakes: use pre-release balance for settled balance; infer a new start independently per row; confuse latest debit with cumulative amount.

## E03 — Evening, pure mathematics: width envelopes

**Purpose (PROPOSED).** Prove which natural-number result widths can occur using only known operand widths. Identify when a cheap refusal can certify a deficit without evaluating a product. Give an algebraic argument useful even if the work tariff changes.

**SOURCE:** MUL.md 3,7–13,21; optional close relation in DIVMOD.md 7–9,27; no external theorem is needed. All fit tests: own folder / no edits / public only / inequalities and tiny witnesses / arithmetic bound survives changes in tariffs.

**Paste:**
```
Use only public https://github.com/Gregory-Cross/LoomLang commit 7bae139e15a710fc57c1136afbb8a795c8b267cc. Read docs/spec/evaluator/MUL.md then docs/spec/evaluator/DIVMOD.md, without following their links. Write contributions/first-tasks/e03-width-proof/PROOF.md and no other existing-file changes. Pure mathematics, no code needed. For binary width beta(0)=1 and positive width a,b otherwise, prove the product-width enclosure for min(a,b)=1 and for both widths >=2, carefully allowing a zero operand. For all ordered width pairs a,b in 1..4 give explicit operand witnesses of each attainable width, or prove why an enclosure member cannot occur. Use symbolic inequalities and a small witness table; distinguish an enclosure from an assertion that every member is attained. Then prove the positive-divisor quotient and remainder widths given in DIVMOD, including a<b and d=1, and show why the construction debit in these two arms is a+4. Supply a separate counterexample to any claim that width evidence uniquely fixes the construction demand in general. Self-check the input widths, output widths and Euclidean equations by hand; do not claim a theorem about a compiler run. Label SOURCE/INFERENCE/PROPOSED/NOT RUN. Deliver only your new proof folder, without contact or submission.
```

**Deliver / review:** short proof plus at most 16 ordered width pairs, witnesses or impossibility. Reviewer substitutes extrema and checks examples (e.g. x=2,y=2 vs x=3,y=3) before executing anything. Usual mistakes: bits(0)=0; silently assume zero excluded; confuse demand with clipped deficit; assert attainability from a bound.

## E04 — Evening, no coding: what evidence buys agreement?

**Purpose (PROPOSED).** Explain why matching results need not establish matching resource-use behavior. Separate diagnostic physical stops from permission and tracking evidence. Produce small abstract counterexamples, not record-format fixtures.

**SOURCE:** OBSERVATION.md 9,17,29–49; README.md 54–59 on budget stops. All five fit tests: own folder / no edits / public only / one-clause comparisons / proof discipline independent of names.

**Paste:**
```
Read only README.md (Status and A taste), then docs/spec/evaluator/OBSERVATION.md (Rules V1,V3–V9) from public https://github.com/Gregory-Cross/LoomLang at commit 7bae139e15a710fc57c1136afbb8a795c8b267cc. Create contributions/first-tasks/e04-evidence-controls/CONTROLS.md. No code and no other file edits. Invent six tiny abstract pairs: equal result without checked use; same result with a checked per-value consumption difference; complete equal ordered requests; first unequal argument; physical resource stop lacking applicable permission evidence; physical stop with established denial. Each has (i) premise table, (ii) exact conclusion and what is unchecked, (iii) one change that reverses or removes the conclusion, (iv) source rule. Use plain values and lists, not Loom field names/encoding. Check that both observers and the compared starts match, and never promote an uncontrolled crash or a permitted resource stop to agreement. A separate reviewer should be able to evaluate every pair by hand. Label SOURCE, INFERENCE, PROPOSED, NOT RUN. No external source, integration, contact or submission.
```

**Deliver / review:** six rows and six contrasts. Independently check V3 coverage and V8 permissions for two rows, then the remaining list; absence of permission does not prove denial. Usual mistakes: assume identical names prove correspondence; treat equal outputs as all fields checked; confuse missing vs explicit empty.

## W05 — Weekend, independent toy evaluator, JavaScript

**Purpose (PROPOSED).** Try a second implementation of the abstract addition/subtraction meter without copying a host evaluator. Make work-first and atomic payment inspectable with hand cases. Keep the toy useful for comparing rules even if the production representation changes.

**SOURCE:** EDITION.md lines 19–25,44,49–55. All fit tests: own folder / no edits / public-only / small frozen vectors and one-cell mutations / independent model, tariff supplied from cited table.

**Paste:**
```
Read only compiler/m2/editions/E3/EDITION.md (E3-b, natural Add/Sub and timing) at public https://github.com/Gregory-Cross/LoomLang commit 7bae139e15a710fc57c1136afbb8a795c8b267cc. In contributions/first-tasks/w05-js-paired-arithmetic/ make a tiny independent JavaScript BigInt toy; no third-party package, repo import, network, native Loom build or existing-file change. Input is four already-obtained nonnegative integers x,y,W,C and one operation (+ or truncated subtraction); no acquisition events. Use an abstract function and neutral English outcomes, not a Loom wire decoder. Before running, write expected pairs/phase outcomes by hand for x,y in {0,1,2,3} and each op at W=w-1,C=0; W=w,C=c-1; and W=w,C=c, where w and c come from the source. Include settled balances and debit, and on work refusal represent possible construction demand using the source enclosure, not a secretly computed exact result. Test zero width, order asymmetry and work priority. Bound test execution to 100 cases, 60 seconds, 256 MiB, and report if capped. Supply readable model.js, VECTORS.md, commands, results and NOT RUN for anything not executed. Self-check independent hand cases against model outputs; deliberately weaken the initial work check and show a separating case. Label SOURCE/INFERENCE/PROPOSED and treat exact numerical rows as scoped to this edition. No submissions, contacts or other edits.
```

**Deliver / review:** read source and vectors as text before execution; calculate x=y=1, x=0,y=3 in both orders, and check whether a work refusal computes an unfunded payload. Reviewer writes a separate small arithmetic check rather than trusting helper-generated expected values. Usual mistakes: use JS Number; charge acquisition; debit on failed hold; conflate observed result with private access proof.

## W06 — Weekend, independent toy evaluator, Rust

**Purpose (PROPOSED).** Exercise the two positive-divisor division arms on a separate host. Check both the Euclidean result and paired-refusal conditions without a production evaluator. Expose distinctions a simple mathematical division function would hide.

**SOURCE:** DIVMOD.md lines 7–15,19–23,27–31. Each fit test: own folder / no edits / public only / tiny independent Euclidean and invoice table / transferable invariants.

**Paste:**
```
Read only docs/spec/evaluator/DIVMOD.md from public https://github.com/Gregory-Cross/LoomLang commit 7bae139e15a710fc57c1136afbb8a795c8b267cc. Create contributions/first-tasks/w06-rust-positive-division/ with Rust stdlib-only source, paper expected table, instructions and log. Do not modify existing files or import a Loom implementation. Model already-obtained naturals n≥0,d>0 and effective W,C; reject outside the finite host scope n<=31, 1<=d<=15 and grants <=10000 (not a Loom refusal). Define Euclidean division using an independent binary prefix algorithm; quote from validated widths, use exact u64 checked arithmetic in this bounded domain. For the narrow-width short arm do not invent a size pass; for funded division run a scratch measurement only after work is affordable. Model successful result, committed pair and remaining grant and no debit on refusal. Use neutral symbols, no Loom record encoding. Freeze hand vectors before running at (n,d)=(0,1),(1,2),(7,2),(8,3),(15,15),(31,1), with work-short, construction-short, exact-funded and surplus controls, and one illegal divisor. Bound test to 30 vectors, 60 seconds/256 MiB. Check q*d+r=n and 0<=r<d by hand independently; test weakened work-before-measure. Include sources and standing, and say NOT RUN for any unexecuted test. No actual Loom build, integration, other edits or contact.
```

**Deliver / review:** source listing, finite truth table, result log. Inspect Rust code for bounded inputs and phase order; verify (0,1) and (1,2) take different arms because width at zero is one. Check result width, debit and remainder on 31/1 using pencil before executing. Usual mistakes: divisor zero; same width implies n≥d; prematurely calculating quotient; tuple construction undercharged.

## W07 — Weekend, visualization: a run as credit and boundaries

**Purpose (PROPOSED).** Show a learner what a work hold and commit mean using a picture. Preserve the difference between a reserved pair and committed debit at three boundaries. Provide a portable visual explanation, not a trace parser.

**SOURCE:** BYTE-CASES.md 52–67; MUL.md 23–31. All fit tests: own folder / no edits / public only / numerical checks on diagram labels / conceptual time line independent of layout changes.

**Paste:**
```
Read only compiler/m2/editions/E3/BYTE-CASES.md (introduction, Interruptions) and then docs/spec/evaluator/MUL.md (common trial record and observers), public https://github.com/Gregory-Cross/LoomLang commit 7bae139e15a710fc57c1136afbb8a795c8b267cc. Make a new folder contributions/first-tasks/w07-credit-visual/ with a Markdown data table, a plain self-contained SVG (no script, remote refs, external fonts, event handlers or animation) and a readable caption. Draw the twelve abstract interruption cases as four rows of three panels, distinguishing cumulative debit, outstanding reservation before release, settled available pair and selected debit. Show the initial budget per group, computed once from its before-quote panel. Use neutral axis names work/construction and mark every panel as a desk prediction. No trace decoder, exact record field spelling, existing-file edits or actual Loom build. Before rendering, independently transcribe source pairs and write a legend; ensure all 12 panels conserve both settled balances and all four held cases show unchanged cumulative spend. Verify the legend works without color. Deliver the SVG text plus captions and a line-by-line numerical check; if no renderer, say NOT RUN. Keep the source file <=100 KB. Do not contact or submit.
```

**Deliver / review:** static diagram, caption, data. Inspect XML as text for remote content or scripts first, hand-check two panels and all four initial pairs; view only if safely sanitized. Usual mistakes: treat outstanding as already deducted; draw synthetic panel as measured; use only colors, hide a nonzero construction amount.

## W08 — Weekend, paper/model comparison: ordered children and aliasing

**Purpose (PROPOSED).** Test why sharing equal values is not the same as erasing an ordered argument position. Give small examples that expose an incorrect traversal or a duplicate-eliding price. Make a reusable list of controls with abstract references instead of stored names.

**SOURCE:** EDITION.md lines 25–27,38–49; PROGRAM-INPUT.md 79–85. All fit tests: own folder / no edits / public only / linear hand check / independent of reference identifiers.

**Paste:**
```
Read only compiler/m2/editions/E3/EDITION.md (E3-b through timing), then reference/ocaml/PROGRAM-INPUT.md (Prices and checks), from public https://github.com/Gregory-Cross/LoomLang commit 7bae139e15a710fc57c1136afbb8a795c8b267cc. Create contributions/first-tasks/w08-order-and-alias/ with CONTROLS.md and optionally a plain stdlib Python enumerator. Treat children as an ordered list of obtained width contributions and simple priced reads, with an explicit child stop. Use no actual evaluator, input encoding or existing-file changes. First derive a finite table with zero fields, one field, two fields which alias, two equal-content distinct references, and unequal-width fields in both orders; include stops in first and second child. Use the stated j and s quote for tuple formation and separate prior child debits. Explain that no enclosing quote occurs when a child stops. For a mutation, deduplicate equal value positions; for another, visit children in reverse, recording the first child stop and prior paid prefix. Give a smallest separator for each, and one case that does not distinguish each. If running a model freeze expected hand cases first and stay under 32 cases/60 seconds/256 MiB; report NOT RUN when not run. Include plain source anchors, no literal record names, and no integration or contact.
```

**Deliver / review:** 8–12 small cases, two separator pairs. Independently compute s,j for two identical one-bit positions and compare with a single-position tuple; manually trace one first-child stop and reversed order before executing optional code. Usual mistakes: count distinct children not positions; presume equal results imply equal traces; charge an enclosing event when its child failed.

## K09 — Week, pure mathematics and finite experiment: paid windows

**Purpose (PROPOSED).** Clarify when overlapping named extents can be combined as if they partitioned a paid execution. Prove an exact additive law and exhibit small obstructions. Keep the result as an abstract mathematical statement, independent of any new observer purchase.

**SOURCE:** OBSERVATION.md lines 53–68 explicitly gives the two readings and defer. All five fit tests: own folder / no edits / public-only / mathematical incidence check / independent of final window policy.

**Paste:**
```
Read only docs/spec/evaluator/OBSERVATION.md (Exported paid windows, including defer) from public https://github.com/Gregory-Cross/LoomLang commit 7bae139e15a710fc57c1136afbb8a795c8b267cc. In contributions/first-tasks/k09-window-incidence/ write PROOF.md, CASES.md, optionally an independent tiny stdlib checker. Abstract a finite sequence of paid events with positive work/nonnegative construction, and a collection of entered child extents inside a parent. Prove by incidence counts that disjoint child extents that cover all paid events give equality between summed child debit and parent debit; disjoint proper coverage gives a nonnegative residual; without disjointness a duplicate contribution may overcount, and equal sums alone do not prove a partition. Give minimal overlapping, uncovered, and accidental cancellation examples in both dimensions (use positive work). Add an interrupted event without a commit and an entered window with unreached close using the stated fallback; explain that unpaid events add zero. Explicitly distinguish the two PROPOSED readings and defer, and do not assume window observations are adopted. Optional finite enumeration: lengths 1..3, at most 2 child subsets, work in {1,2}, construction in {0,1}; cap 50000 assignments, 60 seconds and 256 MiB and report cap/NOT RUN. Independently check the incidence proof by hand. No record syntax, compiler, existing file edits, integration or contact.
```

**Deliver / review:** proof of the universally quantified identity, example tables and optional checked experiment. Reviewer multiplies each debit by its child incidence; verify accidental cancellation with two same-debit events, one counted twice and one omitted. Usual mistakes: equality of sum proves disjointness; assume named extents necessarily form a partition; assume unpaid events were paid at quote; convert proposed policy into adopted rule.

## K10 — Week, independent checker design: what a comparison cannot establish

**Purpose (PROPOSED).** Develop finite adversarial observation controls for a checker written independently of its producers. Separate comparison from provenance, liveness, and permission. Document a reusable neutral evidence contract and the smallest cases that break a shared assumption.

**SOURCE:** OBSERVATION.md 15–51; REFERENCE.md 11,14–16; QUESTIONS.md 3,10. All five fit tests: own folder / no edits / public only / independent comparison table and planted-fault controls / neutral semantic contract rather than record layout.

**Paste:**
```
Use only public https://github.com/Gregory-Cross/LoomLang commit 7bae139e15a710fc57c1136afbb8a795c8b267cc. Read docs/spec/evaluator/OBSERVATION.md (V1–V9), compiler/m2/editions/E3/REFERENCE.md, then compiler/m2/editions/E3/QUESTIONS.md. Create contributions/first-tasks/k10-independent-observation/ with CONTRACT.md, PANEL.md and a tiny stdlib Python checker (no project imports). Model abstract matched starts, observers, finite ordered requests, result or failure, per-value uses, permission evidence and independent checks—no Loom record encoding, names or native execution. State plainly which facts are premises versus observations. Freeze 12–24 cases by hand, including equal result but unchecked use, checked differing requests, observer mismatch, missing holdings versus explicit empty, absent vs denied resource permission, unfinished vs complete reference prefix, and missing independent origin. For each give the expected scoped disposition and source clause. Create five isolated weakenings (e.g. accept unchecked use, drop a request, treat absent holdings as empty, call missing permission permitted, compare two different starts), each with a case proving the failure. Outside inputs are artificial finite labels only; do not read unlisted files, use network or modify existing files. Bounds: at most 24 fixtures x 6 variants, 60 seconds/256 MiB, exact finite arithmetic. Include run command, results, not-run cases and explanation of shared-oracle danger; don't assert observed agreement about the actual compiler. Label SOURCE/INFERENCE/PROPOSED/NOT RUN. No submissions or real contact.
```

**Deliver / review:** finite contract and expected truth table, code plus log. Reviewer first reconstructs the six substantive comparisons from V1/V3/V5/V6/V8 independently, inspects code (especially permission-default and missing-vs-empty behavior) and approves execution separately only after static review. Usual mistakes: require evidence where the rule merely allows a diagnostic; treat own model as independent witness; equate observed values despite unmatched start; overgeneralize to untested facts.
