# Commands and provenance

Copy this delivery into scratch, read and verify input/outputs from pinned public commits. INPUT_BINDINGS.json binds 37 data/source files; input-check.log records recomputed SHA-256 and sizes. Obtain prior 0318 folder and original peer packet from those commits; do not reuse source code as an oracle. All Python standard library, serial under 1GiB AS. `CHECKER-FREEZE.sha256` is first checker before adapter retry; `ADAPTER-RETRY-FREEZE.sha256` binds adapter R1. `check_original-first.py.txt` is failed first adapter attempt source as text, not required running program.

Official Lean binary archive (no outside library or paid service): https://releases.lean-lang.org/lean4/v4.19.0/lean-4.19.0-linux.tar.zst redirects to official leanprover GitHub release; archive SHA-256 6fe3ce97a58f44e2b3567d455b994eacec5bfe9ae7774f2a573444480ba813fe, 343842845 bytes, downloaded via curl -fL; `tar --zstd -xf`; version log identifies Lean 4.19.0 build 6caaee842e94 Release and Lake 5.0.0-6caaee8. No installation on owner's PC. No package beyond bundled Std. `LEAN-DOWNLOAD.log` includes download byte count, hash and versions. Reference: official release distribution and tools docs https://lean-lang.org/doc/reference/latest/Build-Tools-and-Distribution/Managing-Toolchains-with-Elan/ opened 2026-12-23 UTC; pin version rather than stable. Installation is not promised to persist across cloud reconnects.

In delivery root, define `PRIOR` absolute path to bound 0318 delivery directory, `LEAN` absolute path to unpacked `lean-4.19.0-linux/bin/lean`, `LOCK` absolute shared native build lock, and `BUILD` fresh scratch output directory. Each compile acquires shared slot, releases after 5s or exit, 1GiB AS, single Lean thread, cooperative yield after release. Do not run these in the owner repo. Capture all errors/caps, no successful file from a failed build. No `native_decide`, no `sorry`, no extra axioms in successful files. Old failed attempts from error recovery may report `sorryAx`; those are diagnostic text, never accepted proof.

```sh
ulimit -v 1048576
# Independent original graph, source inputs bound; output path new.
timeout 20s python -B check_original.py graph /path/to/new/certificate.json "$PRIOR"
# Separate finite sample attempts (first capped; retry n≤18 completed then capped):
timeout 20s python -B check_original.py witnesses 20
timeout 20s python -B words_retry.py 20
# Plant deliberately omits growth sign; formula mismatches even if closure succeeds.
timeout 20s python -B check_original.py plant
timeout 20s python -B foata_control.py
# Kernel baseline (includes first failed banks and records statuses; follow R1/R2/R3 below):
bash run-lean.sh "$LEAN" "$LOCK" "$BUILD"
```

For reproducibility of original certificate shards:

```sh
python -B - <<'PY'
import json,pathlib,hashlib
p=pathlib.Path('.');m=json.loads((p/'ORIGINAL-SHARDS.json').read_text());b={}
for k,n,count in m['files']:
    rows=[json.loads(l) for l in (p/n).open()]; assert len(rows)==count
    b.setdefault(k,[]).extend(rows)
x=(json.dumps(b,separators=(',',':'))+'\n').encode()
assert len(x)==m['bytes'] and hashlib.sha256(x).hexdigest()==m['sha256']
print('original certificate reconstruction OK',m['sha256'])
PY
```

After building CertificateCore.olean and CertificateEdges.olean in BUILD, reproduce each isolated file via `LEAN_PATH="$BUILD" flock "$LOCK" bash -c 'ulimit -v 1048576; timeout 5s "$@"' _ "$LEAN" -j1 <file>` with one at a time. Include StateAlgebra.lean and Reflection.lean. `lean-finite/` initial bank; `lean-refl/` separate R1 unchanged-proposition retries; `lean-chunk-r2/` and `lean-chunk-r3/`, and `lean-chunk-r4/` separate frozen chunked reruns. Their actual exit/axiom logs are named by pass. To regenerate text from the public data, use `generate_lean.py <new folder> "$PRIOR" /path/to/new/certificate.json`, then `split_retry.py <new folder> /path/to/new/certificate.json <initial folder>` and `split_structure.py <new folder> <initial folder> "$PRIOR/TRIMMED.json"`. Data generation and kernel verification are distinct; proof checking is the actual Lean elaboration/kernel build, not Python output.
