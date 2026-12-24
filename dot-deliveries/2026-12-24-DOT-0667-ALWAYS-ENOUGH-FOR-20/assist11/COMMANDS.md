Reverify current 807 explicit and prior 0663 (96 files) and 0650 (185 files) explicit OUTPUT expansions. Source roots are named E3 and E3-shelf, plus exact 0650/program13/proofs/Common646.lean and 0663/Tariff11.lean. CACHE-CHECK.txt gives the thirteen matching source and previous compiled object digests, each matched to the bound successful 0663 build log and actual existing object, complete recursive import closure. Alternatively build the closure fresh in dependency order. Resolve the current staged graph program at Shelf/Planar/Program.lean (SHA c82d1769dc720329412aa41d204e2491d44e7eb2ce0ddf9c2cc6166fac5615e8), current corresponding JSON SHA 468b39531f802fae1ab26cf12bf0e3960bf02aacbc49eacade285959e3f093bf. The prior graph match is bound evidence, not a newly repeated parser theorem.
For each listed module in dependency order, use one shared blocking slot:
```
export LEAN_PATH="$WORK/olean"
export LEAN_NUM_THREADS=1
flock -w 180 "$LOCK" bash -c 'ulimit -v 8388608; exec timeout 150 "$@"' _ "$LEAN434" -j1 -s65536 -o "$WORK/olean/$MOD.olean" "$WORK/$MOD.lean"
```
Modules: PlanScalar667, PlanEdge667, PlanEdges667, PlanIndex667, PlanWidths667; PlanCount667 only if separately marked PASS. These invoke no native evaluator runs.
