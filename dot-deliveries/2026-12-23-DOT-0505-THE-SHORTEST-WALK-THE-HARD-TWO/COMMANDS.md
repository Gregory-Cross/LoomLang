Run on Linux by Dot: Lean 4.34.0 core, shared heavy lock, ulimit -v 8388608, timeout 120 per Lean invocation, lean -j1 -s131072. Verified 197 public hashes and byte-compared prior source before reusing prior olean dependencies. LEAN_PATH includes new scratch and previous two verified cache directories.
- compile bound0496 Helpers.lean, bound0500 MaskLocal.lean and JoinR1.lean to scratch olean.
- compile LocalEdge.lean to new olean; verify JoinR2.lean; final log join-final.log.
- compile WalkInvariant.lean to scratch; final log walk-final.log.
- run WalkPlants.lean, 9 step controls; final plants-final.log. Its generated prefix is emitted by python generate_plants.py <bound0496/generate.py> <bound shelf program.json>, followed by concrete runFor harness.
Earlier local.log, walk.log are failed/partial iterations (not final proof evidence). No native runs or existing files modified.
