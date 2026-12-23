# Verdict: PARTIAL integration checks; refactored Pell theorem CHECKED

The proposed five-file patch compiles the complete natural first-hit minimality theorem in the requested module/namespace, warning-free and with no added axiom. All requested proof refactoring is done; neither its hypotheses nor conclusions were weakened. The independent statement reader passed with two editorial nits, both incorporated. The ordinary repository check suite cannot finish on the bound input set/tool configuration: missing cited pages, descriptor.json and shelf09, plus Lake's thread creation failure. The corresponding before/after failures are recorded, not counted as passes. No repository write was made.

## Source and exact patch

SOURCE: 187 files from the pinned public LoomLang base and pinned earlier Dot deliveries were fetched by the coordinator, then each was independently rehashed byte-for-byte before use. INPUT_BINDINGS.json records paths, bytes, commit and SHA-256. The prior theorem is the bound 0495 Pell.lean. PELL.patch applies to these exact base files; PATCH-FILES.json lists old/new byte lengths and SHA-256, including the new module. The dry-run passed all five paths. The separate delivered Pell.lean is byte-identical to the new file in the patch.

INFERENCE: The prior public definition and theorem statement comparison checked seven definitions (State, start, next, state, floorBound, hit, invariant) and five theorem statements (firstHit_minimal replacing smallest, plus loopInvariant, solutionIndex, advanceGuards and hitOfSolution). All match exactly, up to name/whitespace. The latter four remain useful standalone arithmetic results; their statements are not weakened. Only helpers that nothing used were removed. Public interface is natural arithmetic, with internal signed Int proof steps; no assumptions about E3 evaluator runs or shelf's period certificate.

PROPOSED change, implemented/tested: old proof 638 lines → 597. Removed the six named unused binders from floorNext, belowSum, ratioLt, aboveRatio and three further unused binders exposed by their removal. Removed six unused old helper theorems (tailInit, quotientFloor, detStep, normMul, floorAdvance, oppositeCoeffs); the remaining helper declarations are private and all occur in another source declaration. The two signs of the determinant now use one basis reconstruction with signed coefficients multiplied by D and D²=1. Both B>0 to A<0 deductions use the same negativeCoeff lemma. All five public theorems retain their original statements. No use of sorry/native_decide/added axiom in the proposed code.

The theorem doc states nonsquare natural d>1, strict square floor bound, zero-based convergence index, conditional first hit, positive Y, and the exact previous-divisor division versus new-divisor floor division. No universal existence claim. The new README bullet and one THEOREMS.md paragraph are arithmetic-only. LoomE3.lean imports the new module and checks/Audit.lean (invoked by build.py) names LoomE3.Pell.firstHit_minimal. No other library theorem, code or test changed.

## Before / after checks

SOURCE: exact commands and limits in COMMANDS.md, all actual logs included. Linux Lean 4.34.0, bundled Std, 8 GiB virtual-memory cap, one Lean thread, stated time bounds. Official tests were left unmodified. All results below are author evidence on Linux by Dot, not installed/accepted builds.

| Check | Before | After |
|---|---|---|
| stock quotes.py | exit1: 48 missing cited quotations (104 found in 19 pages) | same |
| stock pins.py | exit1: descriptor.json absent | same |
| stock build.py | exit1: Lake subprocess Lean thread creation failed, code134 | same |
| stock compare.py | exit1: no linked e3run due preceding build blocker | same |
| stock faults.py (3 selected types) | exit1 in unbound page copy | same |
| direct Lean module/import compilation (-j1) | pass all original library imports | pass new Pell and root import without warning |
| original Audit.lean on direct builds | 1352 standard-axiom theorems; 6 program documents match; missing shelf09 | 1367; same 6; same missing shelf09 |
| interpreted reference-program comparison (same compare.py, --lean wrapper) | 132 documents, 360 events, 0 differences; 34 byte forms/10 UTF-8, 0 wrong; 9 line cuts, 0 wrong; all 28 rows/ends/refusals | identical |
| separate axiom print of five public Pell statements | bound 0495 prior check | standard propext, Classical.choice, Quot.sound only |
| patch dry-run and normalized statement comparison | n/a | both PASS |

The direct build supplies a supplementary result rather than pretending the blocked stock build passed. Kernel replay of the postimage library passed (AFTER-DIRECT.log, exit0). Initial baseline direct kernel replay failed PATH; corrected rerun initially hit resource/thread error, then later source-artifact restoration issue. The final retry on the 33 unchanged baseline modules also failed with thread-creation code 134. No baseline kernel-replay pass is claimed. The interpreted comparison executes the exact bound Main.lean source with Lean --run, not a linked native e3run.

MISSING-INPUTS.md lists 19 exact unbound paths. These include examples/09-shortest-walk/program.json, compiler/m2/editions/E3/descriptor.json, compiler/m2/editions/E2/EDITION.md, reference/ocaml/PROGRAM-INPUT.md and citations in docs/spec/evaluator; exact missing quote paths are preserved in BEFORE/AFTER.log. The reference OCaml comparison and a new native executable are NOT RUN because the sealed inputs and working stock build are absent. Nothing was fetched outside the card to make those checks pass.

## Faults

The stock fault harness failed at copying unbound pages, so this is not scored as detection. The targeted scratch mutation script is based on its error types. It plants the missing-proof token, an added axiom, and rename of the theorem the audit requires. The first two were detected by the unmodified build scanner for exactly their tokens, before missing input could matter. Initial third run failed because failed stock Lake invalidated its direct Value.olean; this was a build blocker, not a counted detection. The source was immediately restored and the cache rebuilt. MUTATIONS-R1.log: **3/3 noticed** for their planted reasons. The renamed theorem still compiled; the actual audit reported “no theorem LoomE3.Pell.firstHit_minimal” before the separately reported missing shelf09 input. All restoration compilations succeeded. UNCHANGED.log checks 49 original unchanged source/check/doc files and all five patched postimage hashes.

## Standing

The theorem is ready for the repository's independent review, but full stock checks require the missing sealed inputs and functioning Lake environment. No other theorem changed, no accepted or installed build inferred.
