# Independent visitor, 0606 — PARTIAL, page-only build blocked

**Verdict:** Preparation and production-mode source emission succeed. The reference's bound staging script rejects the post-series source before OCaml compilation; a Linux GCC compile of the generated seven-unit bundle fails on Windows headers. No reference or C image was made by this visitor. No stream comparison, public result, timing, or measured agreement is claimed.

**SOURCE:** I selected the small binary divisibility-by-three example introduced by patch 5, without reading the author's panel. Its three states update the remainder by (2r+d) mod 3. For input [1,0,1], the residues are 1,2,2. The page forecasts truth.0(⟨⟩), 306 work and 27 construction. This is my pre-run forecast (FREEZE.md), not observed output.

**SOURCE:** All 1,761 staged public-input file digests matched. 642 entries were indirectly bound by prior deliveries rather than quoted individually; not used by this visitor. I applied the eight bound patches restricted to evaluator src, compiler machine/runtime/integration/edition and examples paths in a fresh temporary tree. This is not complete installation: base a1_deep.py and three design pages needed for the wider patch sequence are not supplied; unrelated development/design/Lean paths excluded. Patched example and bundle hashes in derived-source-bindings.json.

**SOURCE:** Pages read: final read/README.md, read/EDITION.md (a4-pair and format), read/TESTS-README.md (invocation), final INSTALL.md (Windows-only), compiler/README.md (old bootstrap), examples/README.md and patch-5 example 15 README. compiler/m2/README.md is not supplied, and the shelf's linked docs/start/RUN.md (Linux reference build) is not supplied. INSTALL.md explicitly says six rows have no whole command and the public repository has no maker of the plan. The visitor lacks a Linux build recipe, source pin/marker renewal, and a complete plan/transport launch procedure.

**RUN on Linux by Dot:** Python 3.12.16, GCC 14.2.0; available OCaml 4.14.1, no OCaml compilation completed. The shelf --prepare --records wrote two E4 starts without evaluation. Production-mode bundle emission succeeded with sizing-only metadata. Selected start SHA256 4fa0852d5f219b3040f82da1a1d4c2ae3b7b0e527747f02327ea7ee848a37917; program.c ae1344cf0e1241072390a981dc46d6ab29da79dbf42549f1cea22c3b809b8e01; emitted subject 71a48afff3ae16fb8aa586e81756d072e7221f4bfa86c0de7da897df39be2f12.

**Observed blockers:**
- Bound reference run.py targets the previous Windows lock. To test whether staging supports a Linux-only derivation, I passed freshly computed patched-source bindings to its unchanged regular-profile stage_sources function. It returned ValueError: program.ml: incomplete pre-entry probe regions. READ_REGIONS expects 285 probe-only regions, but patched program.ml contains 288 paired markers. This failed before OCaml compilation; not evidence of an evaluator runtime disagreement.
- GCC -std=c11 -O2 -o evaluator *.c from the emitted units exited 1: missing windows.h in child.c, live.c and m1_records.c; missing io.h in m1_runtime.c. No shim or source mutation was performed. Portability obstacle, not evidence of wrong emitted logic.
- Both build attempts used the shared build lock (180s acquisition timeout), 1GiB virtual-memory cap, 120s reference/60s C time cap. No cap reached. No raw internal record created or published.

**Commands:** python3 -B examples/run.py 15-divisible-by-three --prepare --records starts --json; python3 -B compiler/m2/machine/a1_bundle.py starts/15-divisible-by-three-input-1.start.json bundle production; build-reference.sh (staging attempt only) and GCC as above. See preparation.jsonl, bundle-status.txt, reference-build.log, compiled-gcc.log/exit, verification.txt, derived-source-bindings.json.

**INFERENCE:** The visitor can obtain a resolved E4 start and generated C, but the pages and bound source set do not support end-to-end visitor build on Linux. No matching record can be inferred from source emission or the page's predicted price.

**PROPOSED:** Publish complete visitor build and launch instructions for E4 including tested Linux support, reconciled reference marker inventory/locks, and exact start-to-plan/offer steps with frame measurements. Keep the binary-101 small smoke test. A Linux stand-in in another panel may separately supply author evidence, but doesn't repair the page-only visitor path.

**NOT RUN:** evaluator/compiled streams, record digest/length/line count and public projection, second input evaluation, frame/plan gate, installed Windows compiler.
