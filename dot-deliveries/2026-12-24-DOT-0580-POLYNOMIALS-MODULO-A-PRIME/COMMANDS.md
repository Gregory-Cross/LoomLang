# Replay in scratch
Lean4.34 core (LEAN-VERSION.log), shared flock, per invocation ulimit -v 8388608, -j1 -s65536, timeout150/180s. No Mathlib and no Git writes. Check all inputs against INPUT bindings. Previous cache exact source and SHA checks in PREVIOUS-CACHE.log. For pure modules, only 0573 PolyMath/PolyConverse required from bound earlier mathematical layer; source imports Init only. Rebuild if exact cache unavailable. For runtime join, bound 0573 source/cache closure, core and Meaning/Reading must match (source program parts rejoin byte-for-byte). Prior exact cache may be reused without modifying it. Lean namespace-root search requires a merged scratch olean tree, not partial duplicated Shelf roots; earlier JOIN-R0/R1 diagnostics show lookup issue. Hardlink only checked immutable prior compiled files, not editable sources.

Compile into one scratch olean root; LEAN_PATH pointing to it plus verified prior core. For each module use lean -j1 -s65536 <file>.lean -o <scratch>/<namespace>/<file>.olean:
1. PrimeInverse, EuclidPrime, SubsetDegrees.
2. algebra-author/Algebra into Shelf/Poly/Algebra.olean; algebra-author/Subtraction analogously. Supplemental Division and IrredList in that order, not needed by final join.
3. Normalize, Canonical, Concrete, PureTheorem.
4. source-author/Acceptance, RawAcceptance (exact 0573 source/cache dependencies).
5. Join, then Faults.lean and ReaderControl.lean (plain lean checks, no olean). Audit.lean prints dependencies of 26 key declarations.

Final successful logs INVERSE-R2, EUCLID-R0, SUBSET-R0, NORMAL-R1, CANON-R1, CONCRETE-R1, PURE-R1, JOIN-R3, FAULTS-R1, READER-CONTROL-R0, AUDIT; contributor final logs named in reports. Old failures non-evidence. No native/reference runs or proof installation.
