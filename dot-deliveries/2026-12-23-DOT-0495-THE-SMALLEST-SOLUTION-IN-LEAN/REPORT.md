# Verdict: SEALED for the primary theorem; general existence PAPER ONLY

INFERENCE: The natural-number conditional first-hit minimality theorem **smallest** is kernel-checked with no new axioms or sorry. The recurrence invariant and all arithmetic guards are proved as well. Existence of a positive solution for every nonsquare d remains independently reviewed paper mathematics; it is NOT RUN as a universal Lean theorem, an optional second point. No Loom runtime, acceptance, native build, or claim of sufficient arbitrary fuel.

## Input and method

SOURCE: All 243 public file bindings were fetched by the coordinator from pinned public LoomLang commits/earlier Dot branches and rechecked locally by SHA-256 and byte count. INPUT_BINDINGS.json records the paths, commits, hashes and lengths. The central source is 0488 generate.py (Pell loop), its pell/program.json, 0491 MATHEMATICIAN.md, model.py and Pell.lean. The base example README is a different period checker; it is not substituted for 0488's direct +1 loop. No other source files used.

INFERENCE: Pell.lean proves the program's recurrence over Nat, with signed Int identities and exact Nat subtraction/division. The complete statements are in that file. smallest needs only the square-root floor bound, the given hit and absence of earlier hits, and a positive-denominator solution. It has no assumption about coprimality, periodicity, or existence. solutionIndex proves the stronger completeness direction that every positive solution is a convergent. hitOfSolution obtains a hit from any positive solution, but does not itself prove unconditional existence.

SOURCE: reference/lean/E3/LoomE3/Programs/Loop.lean gives the Passes, turns and loop framework for semantic turn composition. INFERENCE: our pure recurrence loopInvariant, advanceGuards, and smallest supply mathematical premises for a later proof of each program turn; no such Passes proof is claimed here.

## The proof and the turn around

PROPOSED (frozen): skeleton first; hardest first; try a different route if the ordered-pair argument is burdensome. The original skeleton checked only under sorry, and an independent reader identified that its tail invariant had the wrong complete quotient (d=2, n=0). The exact false snapshot is Skeleton-R1-INVALID.lean. The repaired Skeleton.lean uses the *next* complete quotient and is still scaffolding only. Neither file is part of the proof dependency graph of Pell.lean.

INFERENCE: Rather than formalize a total order on quadratic pairs, we proved the core no-intervening lemma by two exact rational comparisons. When p/q is below the root, the identity (Xp)^2 ≤ (dY²+1)(dq²−1) < (dYq)^2 forces the norm of the sum negative; the basis signs force it positive. When p/q is above, squaring alone gives X/Y≤p/q and excludes the opposite coefficient. betweenBelow, betweenAbove and between close these cases without rationals or roots as data. scalarPell deals with B=0. This is a different Lean-friendly proof of the same paper conclusion, not a novel theorem.

The proof of the actual recurrence lifts floor arithmetic temporarily into Int to reuse the prior floorNext, then proves the Nat quotient agrees and remains positive; floorLift, floorExact, floorAtNext and floorInvariant. Positivity and determinant use posInvariant; the corrected tail identity follows by exact multiplication from tailStep in the prior input. normSign turns these into signs required by the no-intervening proof. Each theorem declaration and proof segment in the final file is at most 40 lines (excluding surrounding comments).

## Evidence and limits

SOURCE: SKELETON.log shows the first syntax error; SKELETON-R1.log is the historical scaffold run; SKELETON-CORRECTED.log is corrected scaffold only. R1–R8 logs preserve intermediate failed/sorry experiments (R3 and R4 closed the alternative algebraic lemmas, R7 left only loopInvariant in scaffold). R9 then closed it. R10 is the split full proof and explicit advance guards. FINAL.log checks the final delivered file; all substantive claims depend on it, not on earlier partial runs.

SOURCE: Lean 4.34.0, bundled Std only, Linux x86_64, one thread, 8 GiB virtual-memory limit, each run 120-second timeout, shared exclusive build lock. No source adaptation needed. See VERSION.log and COMMANDS.md.

SOURCE: STATEMENT-REVIEW.md records independent reader's four recurrence tests, d=2,3,7,61, and initial invariant RETURN. This was a real defect and is corrected in the proved version. STATEMENT-REVIEW-R10.md records PASS of corrected statements with all 30 independently checked states. EXISTENCE-REVIEW.md independently checks the 0491 pigeonhole paper proof for existence. It is not a Lean check. Universal existence, Lean-to-Loom correspondence and exact Loom resource use remain open/NOT RUN.

INFERENCE: Standard Lean axioms printed by the actual final check: propext, Classical.choice, Quot.sound. No sorryAx. They are the bundled logical axioms, not new hypotheses added for Pell.
