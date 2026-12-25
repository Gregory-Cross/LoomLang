# Reproduction

Lean 4.34.0 core only, no Mathlib. Place final .lean files Ball688, Geometry688, Join688 in one fresh scratch directory along with the three final .lean files in finite-assist. Use exact source files (not .lean.txt failed drafts). Work from inside the scratch directory with LEAN_PATH set to it.

Run each of the modules in order Ball688, Geometry688, FiniteObstruction688, ThresholdJoin688, Criterion688, Join688 under the shared lock:

```bash
flock -w180 "$LOCK" bash -c 'ulimit -v 8388608; exec timeout 150 "$@"' _ "$LEAN" -j1 -s65536 -o Module.olean Module.lean
```

where LOCK is the shared build-slot file and LEAN is the exact Lean4.34.0 executable. Each run is one heavy task, with the lock released at exit. No native/fault/point data runs. All theorem axiom outputs are in the final successful logs, and CHECKED-MODULES.json records relevant object hashes for this author run.
