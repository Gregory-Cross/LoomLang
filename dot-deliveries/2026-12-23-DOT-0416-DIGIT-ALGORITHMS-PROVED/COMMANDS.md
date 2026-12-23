# Run on Linux by Dot (not an accepted or installed Loom run)

Toolchain official release Lean 4.8.0, Linux x86_64, commit df668f00e6c0.
Official download (accessed 2026-12-23 UTC): https://github.com/leanprover/lean4/releases/download/v4.8.0/lean-4.8.0-linux.tar.zst
Official asset metadata https://api.github.com/repos/leanprover/lean4/releases/tags/v4.8.0 (same access date), 188825593 bytes; reported no publisher digest. The computed (not publisher-attested) SHA-256 was c1c6b8c431e0358de4ee75be3a1ced682fb6cedcef63c153adf268d267711a20. The inspected archive had 2787 regular files totaling 936238250 bytes; free space before extraction 1996529664 bytes, after 1053110272 bytes. Only the acquired archive was removed after verifying its digest; toolchain retained for subsequent cards. No credentials, no install on owner machine.

From this delivery directory, create an empty scratch WORK outside it, use an official binary and shared slot:

    LEAN_BIN=/absolute/toolchain/bin/lean WORK=/absolute/scratch/empty-olean-dir \
      BUILD_LOCK=/absolute/shared-native-slot.lock bash REPLAY.sh > REPLAY.log 2>&1

Replay script serializes under flock and uses RLIMIT_AS=1048576KiB (1GiB), timeout120 per Lean invocation. No cap reached. Exit0 overall; each ordinary source and Axioms.lean exit0; each expected failing file exit1 because kernel decision found false proposition. Olean files are not delivery items. Initial proof-development errors were fixed and not evidence; final clean replay is evidence. No C build/re-run, no external Lean packages, no mathlib, no native_decide or admitted axioms. Lean 4.34 second-version compilation NOT RUN; the specified Lean4 core work used 4.8.0.
