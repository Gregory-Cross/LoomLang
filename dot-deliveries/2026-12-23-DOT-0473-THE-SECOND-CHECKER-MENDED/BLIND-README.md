# Frozen blind source mutations

Only the five baseline C/JSON pairs were consulted. No checker, patch, implementation, key or execution results were inspected. The generator applies explicit, anchored textual edits to those files and emits 60 distinct C source files (12 per baseline). MANIFEST.json contains stable mutant IDs, categories, reasons for expected rejection as exact source correspondence, exact starting bytes' SHA-256, input JSON SHA-256, mutant SHA-256, and reconstructible line edits.

Counts: row-order/row-content/occurrence correspondence 22; tail-cross/call-transfer 12; self-tail 5; declaration 6; digest 5; size-bound 5; unused-table 5.

This is a static checker-only mutation corpus. None of the 60 C files has been compiled or executed by the generator. It does not test unsafe execution, memory faults, external effects or actual runtime semantics. In particular, unused tables and larger backing-array declarations may preserve observable runtime behavior; they are deliberate exact-image correspondence challenges, not asserted behavioral counterexamples. Some operand-order changes may also yield the same mathematical answer yet violate source ordering. Wrong source and detectable runtime discrepancy are separate claims. The expected_reason strings are blind judgments rather than claims about the checker's actual rejection format.

All source baselines and mutants were hashed by the generator; it asserts exactly 60 different mutant hashes and no mutant identical to its baseline.
