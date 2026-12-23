# 0275 · Corrected rules for proving an E3 program

**PARTIAL — corrected paper rule sheet complete under explicit premises; 18 priced rows, phase checks and two new total-correctness proofs delivered.** The previous report's line 75 wrongly prohibited private staging before Commit. ADD 11, SUB 26 and E3-b 55 require it. A stage reserves/prepares privately; Commit jointly publishes the exact effect, debit and mandatory record, not a later stage. Independent checking of 19 decisive source anchors, all 18 hand invoices, 104 phase/settlement controls, 18 adverse phase-order inversions, 72 width-set pairs (8,192 concrete natural ordered value pairs across the two operations), and 728 finite list inputs / 1,456 modeled max/reversal runs passed. **Missing:** actual M2 start-document admission/descriptor bytes, canonical wire/private mandatory record and native execution; start sketches specify exact logical boundaries and expected endings rather than certified installed offers. There is no actual compiler run, proof kernel or independent approval. The paper proof uses source-draft A1–A6 and does not claim reviewer/installation clearance.

## 1. Corrected phase order
**SOURCE:** ADD.md 11: “If both prices fit, reserve the full pair and stage privately.” SUB.md 26 says “stage the natural privately, and atomically commit the exact pair, result and mandatory record.” E3-b 53–55 says work funding buys exact read-only sizing for natural arithmetic, then full hold, private Stage (including paid record and sample), preflight and joint publication. Known-price rows check both deficits (work first) before hold; the result is not measured from the hidden digits on an unfunded natural Add/Sub.
**INFERENCE:** previous 0265 line 75, “do not stage a result before Commit”, is replaced by “stage privately under the full hold before Commit; never publish the result or debit before their joint Commit.” This repairs the shared funding explanation for Sub too, but changes neither the natural result nor exact tariff formulas. The funding lemma still follows by prefix nonnegativity and the corrected transition. The converse finite logical derivation decomposition includes private Stage and Commit in their proper order, and does not identify a staged reference with a published one. This separates equal-content/value proofs from evidence about reference order.

## 2. Full audit and rules
- RULES.md is the standalone corrected rule sheet: all old R0–R15 labels, phase law, tariffs, exact source locations, proof of conditional soundness and finite operational coverage, funding, recursion/termination and observer/terminal distinction. E3-d admissibility, A4 producer check (including refused ready quote), and A5 physical/record/interruptions are separate premises.
- PHASE-AUDIT.md is the per-rule comparison with the old report including unchanged rows, quotes and narrower conclusions; all 16 numbered rules, terminal/funding and observer scope audited, not solely Add/Sub. No other independent contradictory order found; several terse rows tightened to include their private stage or structural record-before-effect.
- PROGRAMS.md contains complete readable E3-style source sketches, induction proofs, per-step exact prices and sufficient bounds for maximum of a finite cons-list (including empty, returns option) and reversal. Representation choice differs from 0265's tuple-as-list; static tuple arities alone cannot directly construct an arbitrary-length tuple without source expansion. No changed E3 tariff or new primitive.

## 3. Exact control panel
All 18 priced rows are represented. Event-local F is the exactly affordable invoice (after earlier paid children), W removes one work, C removes one construction when the latter is positive; WC removes both where legal. The full-root grant and continuation are also listed; entry and a plain call's funded row require a subsequent paid body read, so exact local row allowance is not necessarily an exact whole-run grant. No negative C natural grant can be admitted.
| Row | Exact event (W,C) | Exact whole run (W,C) | One less C |
|---|---|---|---|
| top.entry | (1, 0) | (2, 0) | impossible C=-1 |
| literal.read | (1, 0) | (2, 0) | impossible C=-1 |
| local.read | (1, 0) | (2, 0) | impossible C=-1 |
| call.ordinary | (1, 0) | (4, 0) | impossible C=-1 |
| tuple.form | (1, 1) | (2, 1) | construction cut |
| case.form | (4, 2) | (6, 2) | construction cut |
| add.natural | (24, 2) | (27, 2) | construction cut |
| add.wrong-kind | (3, 0) | (6, 0) | impossible C=-1 |
| sub.natural | (28, 1) | (31, 1) | construction cut |
| sub.wrong-kind | (3, 0) | (6, 0) | impossible C=-1 |
| compare.different-width | (23, 2) | (26, 2) | construction cut |
| compare.same-width | (28, 2) | (31, 2) | construction cut |
| compare.wrong-kind | (3, 0) | (6, 0) | impossible C=-1 |
| get.inside | (3, 0) | (6, 0) | impossible C=-1 |
| get.outside | (3, 0) | (6, 0) | impossible C=-1 |
| get.wrong-kind | (3, 0) | (6, 0) | impossible C=-1 |
| length.tuple | (2, 1) | (4, 1) | construction cut |
| length.wrong-kind | (2, 0) | (4, 0) | impossible C=-1 |

**INFERENCE actual finite paper model counts:** 18 F, 18 W, 7 C, 7 WC, 18 each of the three scheduled boundaries (before-Quote, after full hold, after Commit): 104 event state checks, plus 11 impossible C reductions explicitly marked. Every W/C/WC refusal retains zero attempted debit, and a natural C shortage releases the work hold once after exact funded size measurement. W shortages for natural Add/Sub have no measured c and retain only width-set deficit information; wrong-kind known-size path returns N when paid. The independent model checks 18 hand-derived invoices and every ledger balance. The stage/Commit inversion control rejects the false phase ordering in all 18 paid event cases. No host interruption is simulated by harming a process; the named hooks are synthetic E3 paper schedules only. No actual resource depletion or stress test.

The 72 exact width sets compare computed image sets against source formulas for all ordered widths 1–6, including zero (one bit) among 8,192 operation/value-pair comparisons. All sets matched, not merely contained. This is finite coverage, not a general proof of the width formulas; those are the specified admissible quotation sets. The natural value c in the mathematical oracle is never treated as observed on a W-cut. 
For the two new programs, all 728 lists each get two evaluations, with 728 each of maximum and reversal. Independent plain Python max/slicing agree with the modeled results; separate grouped price recurrences equal the enumerated paid event sums (aggregate max W149285,C6564; reversal W88059,C16410). All sufficient bound comparisons pass. Two empty/singleton price hand checks pass separately. Examples and exact pairs in PROGRAM-SAMPLES.json. Induction in PROGRAMS.md rather than the finite panel proves the mathematical claim on all proper finite lists under A1–A6.

CONTROL-README.md describes the normalized resolved-start and answer record format and the phase semantics. CONTROLS.json contains every start and expected value/terminal, exact root/local grant, prefix and debit, available pair, deficits, holds/releases and semantic phase milestones as appropriate. It does not claim exact installed record spellings. For example a hypothetical inside/outside get in this paper test has a known logical input but no established paid range check on a work refusal. E3-e's actual PairCheck/FullHold and sample representation must be checked independently.

## 4. Acquisition, reproduction and limitations
**SOURCE:** the 17 named public files were acquired by the parent from LoomLang at full base 7bae139e15a710fc57c1136afbb8a795c8b267cc plus the prior report's public commit c4e08b7a18ccc9d20063e126e0cc2d0748b28e1d, using git fetch at those exact commits and git cat-file blob COMMIT:PATH. Each byte sequence was compared to its card SHA-256 before being staged as a named input. audit.py independently rehashes all 17 and copies exact public bindings. INPUT_BINDINGS.json identifies every public path and commit. No linked/unlisted files, installed compiler, external publications, or private evidence were used. Source locations in RULES and PHASE-AUDIT use the sealed files' physical lines, not inferred new sources cited by old report. Model checks are new desk-only programs, not repository source execution.

The actual serial runs are recorded in CHECK.log and SECOND.log; freeze preceded model execution. Reproduce in separate scratch with the sealed inputs and sibling public-inputs.json, delivery directory copied unchanged; equivalent run commands are below. Python standard library only; no native or Lean compilation, no solver. Limit 1,024 MiB virtual memory, finite stated panels, shared lock (no concurrent checks). The check scripts' semantic milestone names are intentional normalizations; no exact E3 descriptor, offer, program-reader or record bytes are provided by this card. The one-line prior report error does not imply an installed bug. Actual evaluator/native/reference, mandatory witness/transport, physical cleanup, author independent-review outcome: NOT RUN. Review should recreate starts, inspect the per-page phase order, challenge private stage and unmatched controls, verify A1–A6 or carry them as premises.

Commands (in a dedicated scratch copy, with the supplied public-inputs.json and inputs next to delivery):
    flock queue-check.lock bash -c 'ulimit -v 1048576; cd delivery; python -B audit.py && python -B check.py'
    flock queue-check.lock bash -c 'ulimit -v 1048576; cd delivery; python -B second.py'

The actual runs used a single workspace-wide lock instead of a separate per-delivery lock. All artifacts are author evidence. No repository source is changed in this delivery and no main/installed acceptance is claimed.
