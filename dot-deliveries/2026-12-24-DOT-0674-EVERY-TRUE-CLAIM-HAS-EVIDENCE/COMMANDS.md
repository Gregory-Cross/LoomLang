# Replay

All named card files were SHA-256 checked before use; use the public-input manifest from this packet, not an unpinned checkout. Stage the card base's `reference/lean/E3` and `reference/lean/E3-shelf` as `E3` and `E3-shelf` in a new scratch directory. Copy the final delivered Lean module(s) into its root.

Lean version: Lean 4.34.0 (core only), one thread. For each module hold one shared build slot; run with a 180 s slot-wait cap, 150 s process timeout, 8388608 KiB virtual-memory limit, `-j1 -s65536`. A cap or failure is not a pass. The source matching cache is optional; for a fresh replay use a new empty cache directory. For reused modules the script compares exact source bytes against the earlier cache's checked source. Since direct import paths can shadow a later search path, the repaired script links each verified reused object into the local module tree before compilation.

```sh
python -B compile_dep.py "$STAGE" "$CACHE" "$LEAN_BIN" "$SHARED_LOCK" Complete09Math674
```

The exact listed draft patches `cloud-deliveries/2026-12-24-three-for-math/patches/v-0-rounds-and-bounds.patch` and `x-allowance-of-09.patch` were inspected and only their Lean proof source sections under `Shelf/Price/` and `Shelf/Walk/Price/` respectively were staged in scratch, using prefix strip 3 to match the `E3-shelf` tree. No repository or installed source was edited. See report for whether a fresh explicit numerical-allowance join was actually compiled; an imported draft theorem or staged source is not an execution result. The core mathematical proof above needs neither patch. If replaying the draft allowance, apply those exact sections before the second module.

All execution evidence in this packet is formal Lean kernel elaboration/proof checking, not a physical evaluator or an installed compiler run. No altered checker, runtime trace or private data.

For 13, copy the four files from Code/ into the scratch root and call the same dependency script with target Complete674. Direct order: CompleteMath674, Cover674, CompleteSource674, Complete674. The coauthor independently staged the exact source dependencies, reused exact byte-matched core object files only, and rebuilt the source Code.Proved and required shelf dependencies. That lane's early source elaboration logs are labelled as failures; its final source and grant theorem were clean. No extra native runs.
