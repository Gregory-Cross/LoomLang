# Reproduction (Linux, ordinary performance only)

Use a local read-only bare clone of the public LoomLang repo supplying commit 724fd4f12a90571677c37e7b324894c4d02a4260. Q is a fresh scratch directory. PACKET is this delivery. LOCK is the shared native build/run lock. REF is the exact rebuilt 0302 reference executable (ELF SHA in BUILD-STANDING.md). INCLUDES contains the two exact peer header stand-ins from the bound claude/cloud-2026-12-22-review-of-stops-and-refusals commit. No owner Windows installation, account or Codex/Work task is used. Keep all builds and writes in Q.

    mkdir -p "$Q/source"
    git --git-dir="$BARE" archive 724fd4f12a90571677c37e7b324894c4d02a4260 compiler/m2/machine compiler/m2/runtime compiler/m2/integration compiler/m2/editions/E3 compiler/m2/development/a1_offer.py compiler/m2/development/c_forms.py | tar -xf - -C "$Q/source"
    (cd "$Q/source" && sha256sum -c "$PACKET/SOURCE-SHA256.txt")
    python -B "$PACKET/benchgen.py" "$Q/panel"
    (cd "$Q/panel" && sha256sum -c "$PACKET/PANEL.sha256")

The prior workshop source/regular staged hashes and actual evaluator ELF are verified separately, not assumed identical raw and staged bytes. Review scripts and their source hashes are bound in INPUT_BINDINGS.json; only the ordinary source-bundle/offer functions are used, not their mutation suites.

Then run each phase serially with the same memory cap. The driver uses the shared lock, measured wait4 children, 30s runtime cap, 128MiB file cap and at most 5s active short groups; object build units are content-addressed. Compile time is excluded from execution timings.

    (ulimit -v 1048576; python -B "$PACKET/driver.py" --root "$Q/source" --panel "$Q/panel" --work "$Q/work" --includes "$INCLUDES" --reference "$REF" --lock "$LOCK" --phase gate)
    (ulimit -v 1048576; python -B "$PACKET/driver.py" --root "$Q/source" --panel "$Q/panel" --work "$Q/work" --includes "$INCLUDES" --reference "$REF" --lock "$LOCK" --phase times)
    (ulimit -v 1048576; python -B "$PACKET/driver.py" --root "$Q/source" --panel "$Q/panel" --work "$Q/work" --includes "$INCLUDES" --reference "$REF" --lock "$LOCK" --phase profile)
    (ulimit -v 1048576; python -B "$PACKET/trial.py" --root "$Q/source" --panel "$Q/panel" --work "$Q/work" --includes "$INCLUDES" --reference "$REF" --lock "$LOCK")
    (ulimit -v 1048576; python -B "$PACKET/function-profile.py" --root "$Q/source" --panel "$Q/panel" --work "$Q/work" --includes "$INCLUDES" --lock "$LOCK")
    (ulimit -v 1048576; python -B "$PACKET/minima.py" --root "$Q/source" --work "$Q/minima-work" --includes "$INCLUDES" --reference "$REF" --lock "$LOCK")

For numeric tables, use analyze.py and extra-analysis.py with Q/work and a separate output directory. The primary raw logs are split on whole JSON lines in TIMES-*.jsonl; GATE, TRIAL-GATE and FUNCTION-TIMES are distinct. Command paths in copied diagnostic/build logs are redacted to <scratch> for a public packet; stdout hashes and logical records are not modified.

GPROF profiles retain first and aggregate text for both sinks, with raw per-run gprof/gmon hashes in timing rows. Supplementary function profiler's raw scratch addresses are not published; mapped symbol names and generated-unit line numbers are complete in profiles/. The two unmodified smallest witness streams are included once; both raw compiled/reference hashes are in GATE. Re-running the above reproduces the exact comparison, while the wall seconds and sampling observations may differ on another machine.
