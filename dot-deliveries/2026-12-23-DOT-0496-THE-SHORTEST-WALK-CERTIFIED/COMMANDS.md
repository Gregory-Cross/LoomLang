Run on Linux by Dot; from the queue card scratch directory:
- Python hashlib checked each public-inputs.json entry.
- python delivery/generate.py inputs/examples/09-shortest-walk/program.json (output byte-compared to ShortestShelf.lean)
- Shared build lock, timeout 300 python delivery/build.py (it sets RLIMIT_AS 8 GiB, subprocess 120s, lean -j1 -s131072).
- LEAN_PATH local olean directory, shared build lock, ulimit -v 8388608, timeout 60 or 90 per command, Lean 4.34.0:
  - lean -j1 -s131072 -o <olean>/WalkMath.olean WalkMath.lean
  - lean -j1 -s131072 -o <olean>/ShortestShelf.olean ShortestShelf.lean
  - lean -j1 -s131072 Helpers.lean
  - lean -j1 -s131072 AuditShelf.lean
  - lean -j1 -s131072 Join.lean
  - lean -j1 -s131072 Plants.lean
- Plants.lean begins with the three mutant definitions emitted by python delivery/plants.py inputs/examples/09-shortest-walk/program.json; ends with concrete runFor harness.
No native executable; no source edits.
