# Replay steps
Use Lean 4.34.0 core only, one heavy job at a time. Each module in author run had 180s blocking slot acquisition, 150s compiler timeout and 8,388,608 KiB virtual address cap, -j1 -s65536. Recheck all exact pinned card inputs and nested manifest bytes. Source-bind prior 0682 modules and prior 0685 Source and Math modules in dependency order as given in the bound prior COMMANDS.md. Current frozen base and prior base are identical. Prior exact cache is used here; fresh installation and full from-empty rebuild NOT RUN. No native executable invocation.

With an owned scratch source directory and LEAN_PATH set to previously checked exact source .olean directories (not arbitrary host libraries), compile:

  lean -j1 -s65536 -o olean/Centered689.olean Centered689.lean
  lean -j1 -s65536 -o olean/Join689.olean Join689.lean
  lean -j1 -s65536 -o olean/Evaluation689.olean Evaluation689.lean
  lean -j1 -s65536 -o olean/SourceEval689.olean SourceEval689.lean
  lean -j1 -s65536 -o olean/Packing689.olean Packing689.lean

Math helper order: Degree689, Group689, Algebra689, Bezout689, FieldLift689, Disjoint689, Division689; see helper report. No helper module named Join689 should be used in the final path; the author has Join689.lean and helper renamed its same-name module FieldLift689.lean. Then:

  lean -j1 -s65536 -o olean/SubsetPacking689.olean SubsetPacking689.lean
  lean -j1 -s65536 -o olean/Validation689.olean Validation689.lean
  lean -j1 -s65536 -o olean/Final689.olean Final689.lean

The actual final successful audits are center-r0, join-r1, eval-r3, sourceeval-r1, packing-r2, subpacking-r0, validation-r1, final-r1. Failed logs retained distinctly; they are not accepted proofs. Audit each final theorem by #print axioms; only core permitted axioms. No source theorem is claimed from a failed log.
