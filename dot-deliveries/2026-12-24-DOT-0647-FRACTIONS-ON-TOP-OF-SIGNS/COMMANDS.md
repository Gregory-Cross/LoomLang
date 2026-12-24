# Run/replay
These are scratch author instructions, not an install. Let CARD_DIR point to the verified input staging directory (the supplied scripts use q0647 as that card directory), STAGE a fresh scratch directory, LOCK the shared exclusive heavy-job slot file, and LEAN the Lean4.34.0 core executable. Preserve separate grants and actual caps. All source inputs come from exact public branch commits and manifest hashes.

1. Verify input hashes and prior source-file hashes against their named OUTPUT_BINDINGS. Stage Way A and the final eight E4 patches:
   python3 -B stage647.py STAGE CARD_DIR
   sh build.sh CARD_DIR STAGE/native LOCK
   This uses bound regular Linux quickstart, OCaml 4.14.1, 1GiB inner/4GiB outer, 150s.
2. Generate the library, program JSON and input/price panels (all definitions in library.json preserve signed prefix). Reuse the existing frozen starts by their hashes or regenerate exactly:
   python3 -B fraction_gen.py CARD_DIR
   python3 -B panel.py CARD_DIR STAGE
   python3 -B run.py STAGE STAGE/native/ref-build/evaluator LOCK RUN-hand.log --group hand
   Also groups width, sum, example. Exact predicted body invoices:
   python3 -B fraccost.py
   python3 -B price-replay.py CARD_DIR STAGE
   python3 -B run.py STAGE STAGE/native/ref-build/evaluator LOCK RUN-price-replay.log --group price-replay
   Optional separate decimal group:
   python3 -B decimal-panel.py CARD_DIR STAGE
   python3 -B run.py STAGE STAGE/native/ref-build/evaluator LOCK RUN-decimal.log --group decimal
   The generation scripts change only their own scratch/output; the original frozen delivery must not be rewritten by a reader. For the exact formula use fraccost.py wholeprice; signed_formulas644.py is the exact named previous source. Group plan files bind input start SHA and expected result, not observed values. The run script takes an exclusive lock 180s maximum before one 4GiB/60s native run, 128MiB stream and 8MiB line cap,1MiB stderr. Only public mathematical result, paid pair, stream count, digest and elapsed time retained.
3. Lean4.34.0 core: exact E4 proof dependencies reused from the freshly compiled source-identical 0644 stage (CACHE-SOURCE.log). All new files checked again, including the earlier signed theorem scripts adapted *only* to the new resolved program namespace and prefix. For a new dependency build, use 0644 replay-proof's core stage (Borrow, Value, Program, Price, Run, Width, Total, Allowance, Refused, Admission, Rules, Shelf4.Meaning, Names.Named, Decode) on these bound identical sources. Copy files into own scratch. Compile in order SignedMath, FractionGraph647, FractionSigned647, FractionDivide647, FractionSignedCalls647, FractionCore647, FractionMath647, FractionOps647, FractionOption647, FractionCalls647, FractionSound647, FractionContract647. FractionCalls and FractionSound files are in source-assist; FractionMath in math-assist. All new proof builds use 8GiB VAS, 150s/module and shared slot. Math helper originally 4GiB, final same proof also rebuilt in main author stage. Construct graph with resolve.py and compare frame647.py vs actual Lean GraphDump647; run authentic Decode.document script ActualReader647 with its bound complete LibraryStart647. Check no sorry or nonstandard axiom in successful sources (failed logs kept). No end-to-end fresh dependency rebuild on this card; source-matched 0644 cache reused, not passed off as fresh.
4. User example: intersection.json accepts six signed integers (a,b,c,d,e,f) for ax+by=e and cx+dy=f. Exact start is the one frozen in PLAN-example with (2,1,1,-1,7,1), option.1 tuple of two canonical fractions; its code checks both equations with fracCmp before return. May modify input in a new start; zero determinant returns option.0 from construction, not a general singular-system classifier.
