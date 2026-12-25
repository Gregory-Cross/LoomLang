# Replay
Bind exact named 863 public inputs (INPUT_BINDINGS shards). Verify nested prior 0682/0689/0692 output member hashes; 0685 transitive proof dependencies explicitly SHA-bound in 0692's named input bindings and helper source logs. Stage only public bound files; no source repository writes. The current base agrees byte-for-byte with previously verified exact proof cache. Fresh full proof toolchain-from-empty build NOT RUN, exact prior checked modules reused.

Proof order: use prior output instructions for 0682, 0685, 0689, 0692. Current modules in order: Graph692Candidate, HeightValue692, Facts696, Transport696, Main696, Appearance696, Final696. Compile with Lean 4.34.0 core only, -j1 -s65536, one exclusive blocking build slot, 180s acquire, per-module 150s cap and 8GiB virtual address cap. The reviewed current program graph is Source/Graph692Candidate.lean, actual new height source value Source/HeightValue692.lean, raw entry extraction Source/Main696.lean, mathematical H-parametric proof Mathematical/Appearance696.lean, final Source/Final696.lean. Each final audited theorem uses only propext, Classical.choice, Quot.sound. Failed helper elaborations distinctly preserved, not evidence. No sorry. The kernel theorem is about actual E4 Runs.

Regenerate fixed ordinary docs using delivered CERTIFICATES.json (the 0692 exact regenerated coarse-evidence ten cases, with old polynomial descriptions) and:
  python -B generate696.py <owned-panel-directory> CERTIFICATES.json
Compare generated program.json and PLAN.json hashes to delivery; each of 10 start hashes in PLAN. No raw captures saved. Independently parse and verify actual document/graph via the exact current E4 Lean Decode.document and ActualReader696; its expected input directory is panel/starts. The proof source and actual rendered program Repr must agree, as all ten did here.

Run ordinary reference only after the checked document match. Actual Linux evaluator was prior source-identical regular cached image; all 18 staged sources rechecked against exact current run.py SOURCE_LOCK + SWITCH_LOCKS.regular + REGULAR_SOURCES. Image SHA72af4fbb6f2ed4f521e5a60a287808e2afaed76c025f78dae0e595f4613c1bd8. No installed/accepted run. Use exact bound prior 0682 run682.py:
  python -B run682.py <owned-panel-directory> <verified-Linux-reference> <shared-lock> <summary-output.jsonl> lift
60s wall deadline, 4GiB address cap, 512MiB stream cap, 8MiB line cap, 1MiB stderr, 180s slot wait. No cap alterations, no rerun of previously refused documents. Digest/aggregate summaries only.

Model:
  python -B model696.py <owned-panel-directory> 
Model instrumented only for paid H-subexpression; old input replay uses bound 0682 panel plan (model only). New whole paid pairs compared with actual; the H-subexpression comparison is modeled, not a direct native per-site projection.

CERTIFICATES.json is the exact frozen generator input, preserving incidental old panel metadata fields (old groups, evidence width and comparison counts) from the bound 0682 rows. Only f,p,a and lifts are read by the generator. NEW-EVIDENCE.json is the explicitly scoped clean derived certificate table with current H/M, new widths and regenerated group checks from exact prior 0692 HEIGHT-COST; no post-freeze start change.
