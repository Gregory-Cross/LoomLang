Reproduce from SHA-verified named input shards. Copy bound
compiler/m2 and examples into own scratch T; apply each final
last-lines-four series patch with --check, then git apply with
--include='compiler/m2/**' --include='examples/**' (no index or Git
writes). E4 patch2 intentionally spaced fixture warning. All
files are local copies; no unbound files.

Each check one shared heavy slot and cap:
flock -w 90 LOCK bash -c 'ulimit -v 4194304; exec timeout 120 "$@"' _
python -B Q/delivery/compare-page.py Q T 3 0 200
repeat E3 through434, E4 through843, 200-document batches.
compare-compiler.py same args in 100-document batches. This emits
C as text data only, compares independently derived report images,
does NOT run C. Page judge uses exact sealed expected classes and
sole report SHA; no reference model imported.

Generate exact boundary documents in own scratch (some 8 MB):
python -B Q/delivery/boundaries.py T/boundaries
For each boundary file and ten reader files:
flock -w 90 LOCK bash -c 'ulimit -v 4194304; exec timeout 30 "$@"' _
python -B Q/delivery/boundary-run.py Q T FILE
Shelf each index0..29 original:
same cap Q/delivery/shelf.py Q T INDEX original
indices12,13,26,27 additionally modified, explicit proposed changed
failure contract, model-only. No generated/altered C executed.
A shared-lock timeout means no child launch, not a semantic refusal.
Original empty or interrupted ledger retained privately; only
completed safe classifications, counts and whole-text/record digest
summaries public. No raw private events, ground report bodies or
internal per-run phases/provenance retained in delivery.

Supplement source-matched bounded prior evidence:
python -B Q/delivery/prior-compiler-index.py Q T
python -B Q/delivery/prior-image-compare.py Q T
Both assert exact archive document identity. Prior emitter hashes
are bound observations, not freshly run compiler commands.
Optional full shelf page-only judge:
python -B Q/delivery/shelf-judge.py Q T
Run separately frozen fallback 07 generator correction:
same cap Q/delivery/shelf-r2.py Q T INDEX modified (12,13).
