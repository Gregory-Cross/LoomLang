# Rechecking the bounded author proof

Inputs are the exact manifest, not a latest-branch checkout. Use Lean 4.34.0 (core only), a scratch tree and exact object closure as in CACHE-VERIFIED.json. For each module, put its source in the scratch tree, set LEAN_PATH to its own and verified dependency-object directories, and check with one exclusive shared build slot, one thread, 8 GiB virtual-address-space cap, and a bounded timeout. Commands (replace `VERIFIED_OBJECT_DIR`, `OWN_SCRATCH`, `SHARED_LOCK`, `LEAN` by your own environment's paths):

```sh
( flock -w 180 9 || exit 75
  export LEAN_PATH="OWN_SCRATCH:VERIFIED_OBJECT_DIR"
  ulimit -v 8388608
  timeout 150 LEAN -j1 -s65536 -o OWN_SCRATCH/Units697.olean OWN_SCRATCH/Units697.lean
) 9>SHARED_LOCK
```

Use the same pattern for checked dependency modules and for the attempted Field, ModBudget, RowBudget, Numeric, Scan etc. modules, in dependency order (Numeric needs Units; Field needs Units; ModBudget needs Units; RowBudget needs ModBudget; Scan needs Field and a row callback; HasCover needs Field; Main needs both loop proofs; Whole needs Main, RowBudget, Numeric and the exactly bound prior Consequence23). Numeric used a 60s cap; long attempts used 150s/300s. Prior draft revisions and their actual dispositions are in REPORT and the freeze index. A timed out, deferred, or unfinished invocation is not a Lean proof. The object cache is not a proof-source substitution: exact named prior identities and their closure must first match; where source is absent this is reuse, not a new proof from source. No external libraries beyond Lean core, no `sorry`/new axioms in the checked modules.

The small input's expected answer is plain modular arithmetic, 4 mod 3 = 1. The prior 0693 Linux ordinary runs are historical bound evidence, not a fresh evaluator execution here. The final report lists their statuses.
