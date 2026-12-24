# Reproduce author work
1. Recheck INPUT bindings, stage exact source and prior public output manifests.
2. python3 -B regenerate-counts.py <bound 0572 P08.lean> produces the same parsed JSON counts as STATIC-COUNTS.json; key order may differ due to Counter/set iteration. No changes to frozen formula.
3. python3 -B bound.py prints example D components. See PROOF.md.
4. Lean 4.34 core only. lean -j1 -s65536 Bounds.lean -o <scratch>/Bounds.olean (8 GiB virtual cap, timeout120 s, shared flock), then lean -j1 -s65536 Faults.lean same caps. Final logs BOUNDS-R2 and FAULTS; R0/R1 failed and retained. LEAN_PATH=<scratch>:<exact prior 0572 E4 olean>:<0570 E3 Shelf olean>:<0528 exact E3 core olean> lean -j1 -s65536 PriceBridge.lean. Verify source and cache provenance per PRICE-CACHE.log and bound 0572 manifests first. No new tool installs. Actual E4 compiled cache from successful 0572 build, source hashes all match.
5. Read and run measurement scripts in scratch according to measurement/REPORT.md; primary executable reused only after source identity, 20-case batches, each under shared lock and cap. No raw event archives in delivery.
