# Card 0084 | M2 runtime and machine review

**Verdict: 2 bugs, 1 issue, 0 nits.** The bugs are in failure reporting, not demonstrated healthy-run semantic disagreements. The author evidence is sealed for review; no patch or installation is included.

1. **F1, bug:** an allocator refusal during A-1 catalogue setup returns INVALID instead of INCOMPLETE.
2. **F2, bug:** legacy G2 counts a line as sent before the sink accepts it, so a correctly incomplete run can report the wrong byte count.
3. **F3, issue:** the portable arithmetic differential catches wrong numeric results and digit visitation, but not a wrong observed digit. A witness-only flip passed all 24 selected arithmetic rows; the independent witness check rejected it.

**SOURCE — scope.** Public LoomLang `59ef6266349dd11985c4d234f4d8b16f2762df45`, detached and clean. Reviewed the C runtime under `compiler/m2/runtime/` and the adjacent native machine interfaces and tests. There are no tracked OCaml sources under the two assigned runtime/machine directories at the pin. Looked at C image admission, ordinary call/let ownership, arithmetic quote through cleanup, publication, live counters, and their portable and frozen evidence. Used the Python machine and comparer sources only to trace the boundary. The relevant source lines, small distinguishing cases and proposed fixes are in [FINDINGS.md](FINDINGS.md).

**SOURCE — evidence.** [PORTABLE.log](logs/PORTABLE.log) records a bounded Linux C arithmetic control using the existing C toolchain: 24 expected numeric records at base, 24 after the diagnostic-only change, and a separately specified two-digit witness that distinguishes the arms. F1 and F2 are source-path arguments, not reports of a run with allocation or Windows I/O failure. The checkout byte comparison, controls and independent witness are reproducible with `python -B tests/check.py /path/to/pinned/clone`.

**INFERENCE — triage.** Fix F1 first, at the boundary that assigns the terminal class, without changing cleanup. Establish an explicitly reviewed byte-account convention for F2 before modifying legacy evidence files; the newer A-1 sends already count each reported OS write. F3 can be strengthened independently without changing a runtime operation or qualification claim.

**SOURCE — NOT RUN.** No Windows binary, native launch, OS transport/allocator fault injection, frozen population replay, reference evaluator build, independent approval, installation or production claims. Existing inherited nonpasses remain as recorded.
