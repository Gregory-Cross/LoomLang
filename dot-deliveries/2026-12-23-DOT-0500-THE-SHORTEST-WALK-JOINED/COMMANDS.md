Run on Linux by Dot. Lean 4.34.0 core, one heavy run using shared flock; ulimit -v 8388608 (8 GiB), timeout 120 per Lean command. No resource cap hit.
- Python hashlib verifies all public-inputs.json entries; compare all E3 .lean files with previous verified build, and bound0496 ShortestShelf.lean, WalkMath.lean, Join.lean with previous verified files.
- LEAN_PATH includes reusable q0496/olean (same bound sources) and new scratch q0500/olean.
- lean -j1 -s131072 -o <new>/Join.olean <bound0496>/Join.lean
- lean -j1 -s131072 -o <new>/FiniteLoop.olean delivery/FiniteLoop.lean
- lean -j1 -s131072 delivery/JoinR1.lean
- lean -j1 -s131072 delivery/MaskLocal.lean
- lean -j1 -s131072 delivery/WrongForm.lean
- lean -j1 -s131072 <bound0496>/Plants.lean
Every Lean command above produced successful final logs, no native_decide, no new axiom. Only source proofs/logs delivered, no olean cache.
