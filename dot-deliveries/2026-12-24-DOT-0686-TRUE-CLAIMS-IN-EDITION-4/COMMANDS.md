# Reproduction commands and limits

Linux by Dot, Lean 4.34.0, core library only. Stage the exact card input manifest files and the nested dependency files named in INPUT_BINDINGS.json. Use the three exact E4/E3 cloud patch extractions (PATCH-EXTRACT.json) and prior Lean modules (their sealed output manifests). The staging script records hashed files; the extra transitive dependencies PrimeComplete679, PeriodExists683 and Reduced683 are explicitly ledger-bound as documented in REPORT.md. Copy the delivered final new .lean files into the stage's lean directory. Do not compile the initial failed drafts.

Use the supplied build.py from the workspace root. Each Lean call uses a single shared flock with 180 s wait, 150 s timeout, 8 GiB virtual address cap, -j1 -s65536. Cached dependencies are reused only when byte-identical source is available; the log records the SHA of every rebuilt/reused dependency. New modules are checked fresh. The kernel axioms are printed in each module.

Final build targets: OldBridge686, OldBack686, TrueClaims686, WalkTrue686, WalkSound686, Eight686, Extra686, DoubleIdentity686, WalkIdentity686. Helper static reification scripts construct ordinary AST literals from the pinned example graph JSON, then Lean checks equality. No evaluator execution, source document parsing or native compilation was run.
