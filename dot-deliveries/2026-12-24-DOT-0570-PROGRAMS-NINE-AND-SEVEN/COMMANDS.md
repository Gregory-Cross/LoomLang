# Reproduction

Stage only the named public base and patches in card order. Build E3 core with
Lean 4.34.0, then Shelf.Meaning and Shelf.Reading from prime-proof 01, and
Shelf.Walk.{ShortestShelf,WalkMath,Join} from the bound stages. In Dot's run
the 12 matching cached core modules are explicitly bound in CACHE-BINDINGS.tsv,
then the five shelf modules just named built anew. No custom axioms or Mathlib.

Copy nine/Shelf/Walk/Value*.lean (except standalone ValueAdmission,
ValueHeaders, ValueAudit and ValueSource if integrating the shorter proof)
into E3-shelf/Shelf/Walk/. Use the final exact dependency order:
ValueHelpers, ValueArrays, ValueLocal, ValueWalk, ValueOuter, ValueGuard,
ValueMath, ValueNoPath, ValueNoPathSound, ValueNegative, ValueNegativeSound,
ValueFinite, ValueFiniteSound, ValueCertificate, ValueEncoding, ValueGraphOther,
ValueTrichotomy; then ValueAdmission, ValueSource and ValueAudit.
Run ValueHeaders.lean as a separate one-line-header proof control.
The actual command per module in this scratch run was:
`bash q0570/walk/lean.sh -o q0570/olean/Shelf/Walk/MODULE.olean q0570/walk/delivery/MODULE.lean`
(absolute scratch parent intentionally omitted). The wrapper sets exact shared
cache roots and shared lock. For independent replay, change the paths to the
newly built staged root and put the resulting .olean roots on LEAN_PATH;
keep one build at a time, -j1 -s65536, 120s timeout and 8GiB virtual limit.
For binding, python -B nine/read-nine.py <bound program.json> source generates
ValueSource.lean; change argument source to faults for six unmetered controls.
No network or run of original code is required for those controls.

ValueAudit.lean and ValueHeaders.lean were checked without writing .olean.
For the 07 proof use the separate seven/SEVEN-REPORT.md dependency order and
its wrapper (4GiB). Source graph exactness, kernel proofs and limited model
controls do not substitute for native evaluator/compiler or installer tests.
