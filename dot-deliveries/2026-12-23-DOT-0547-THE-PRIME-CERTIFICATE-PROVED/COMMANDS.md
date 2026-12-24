# Reproduction (all Linux by Dot, author-only)
Input files were fetched by coordinator from the public full commit pins and flattened into a read-only input tree. INPUT_BINDINGS parts enumerate every file SHA256 and length; verify every one before use. No other repo source used. Original 464 file input bytes and manifest expansions verified. Lean core 4.34.0 as specified, Linux OCaml 4.14.1/GCC14.2.0 cache reused only after 84 raw OCaml source bindings and staged source/executable digest check against bound 0544 manifests. No new native build in this card. The 0544 prior build used linux-quickstart.py exact source and a compatibility module, not installed compiler. Exact eleven matched Lean core source/olean identities listed LEAN-CACHE.tsv; no fresh aggregate build here.
In a scratch output directory, set LEAN_PATH to your compiled matching core and this card's new-module olean folder, Lean bin to v4.34.0, one shared lock. Commands each use 8GiB virtual address cap and 120s time cap, one thread, stack131072:
    lean -j1 -s131072 -o olean/PrimeMath.olean PrimeMath.lean
    python -B resolve.py INPUTS/examples/08-prime-proof-tree/program.json > PrimeProgram.lean
    lean -j1 -s131072 -o olean/PrimeProgram.olean PrimeProgram.lean
    lean -j1 -s131072 -o olean/PrimeBridge.olean PrimeBridge.lean
    lean -j1 -s131072 Recurrences.lean
    lean -j1 -s131072 Addmod.lean
    python -B check_helper.py INPUTS/examples/08-prime-proof-tree/program.json > CheckEntry.lean
    lean -j1 -s131072 CheckEntry.lean
    python -B make_fault_proofs.py INPUTS faults
    for i in 0 1 2 3 4; do lean -j1 -s131072 faults/Fault$i.lean; done
Finishes requiring core proof are recorded in exact logs; generated source not an achieved proof if command failed. Pure math uses import Lean (core only). No sorry/new axioms.
Native/model: per process 4GiB virtual memory, 30s timeout, shared lock with 16-run blocks; one process per document (driver exact EOF requirement, no batching). Sufficient grant W=C=1,000,000, ordinary observer. Python observer is bound examples/run.py, validates record accounting, does not persist event records. Native results contain only input identifiers/hash, terminal outcome, paid sums and output byte count/digest. Use exact evaluator SHA in CACHE.log.
    python -B cache_verify.py CARD_ROOT PRIOR_0544_BUILD
    python -B ast_model.py INPUTS > model.jsonl
    python -B model_faults.py INPUTS > model-faults.jsonl
    python -B panel-r0.py INPUTS EVALUATOR LOCK faults > faults.jsonl
    python -B panel-r0.py INPUTS EVALUATOR LOCK 0 10000 > panel.jsonl
Then interrupt only own panel at recorded completed chunk boundary; second scheduling frozen to interleave without changing cases:
    python -B panel.py INPUTS EVALUATOR LOCK 0 10000 panel.jsonl > panel-interleaved.jsonl
    python -B panel.py INPUTS EVALUATOR LOCK faults child-recursion > fault-r1.jsonl
    python -B summarize.py SCRATCH RESULTS
The initial script copy panel-r0.py matches the original panel freeze; panel-r1.py is first fault-correction copy; panel.py is final scheduling change. No hidden output or rerun claims. Actual model is separate unmetered interpreter, not paid E3. The exact 10k model results have no timeouts; actual native sample is the retained completed indices in NATIVE-*.jsonl; missing IDs explicitly listed. No raw private records are published.
Supplemental conditional demo wrapper: lean -j1 -s131072 PowerDemo.lean (second attempt passed). Shelf-control script frozen before launch: python -B shelf_cases.py INPUTS EVALUATOR LOCK; only input1 complete before shared-slot priority pause. Other supplemental rows NOT RUN.
