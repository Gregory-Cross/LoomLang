Run on Linux by Dot: Lean 4.34.0 core, shared heavy lock; ulimit -v 8388608; timeout 120 per Lean invocation; lean -j1 -s131072. Byte-identical checked compiled dependencies reused; LEAN_PATH includes new scratch and prior verified caches.
- Verify all 218 staged public hashes; compare E3 .lean and reused proof source files byte-for-byte.
- compile bound0505 JoinR2.lean to scratch olean (build.log)
- compile WalkLoop.lean to scratch olean (loop-final.log)
- compile Fields.lean to scratch olean, check JoinR3.lean (join.log)
- run Controls.lean (controls.log). plant_gen.py <bound0496/generate.py> <bound shelf program.json> emits changed definition prefixes; actual harness follows.
Earlier turn.log and fields*.log reflect failed elaborations corrected in final source, not final proof evidence. No resource cap observed on final invocations, no native or private data.
