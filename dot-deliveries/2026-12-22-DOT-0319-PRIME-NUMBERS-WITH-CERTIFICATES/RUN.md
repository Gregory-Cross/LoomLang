# Reproducing the bounded Linux experiment

SOURCE: The exact 161 public blobs were staged from the commits enumerated in INPUT_BINDINGS.json. Obtain only those pinned files with matching byte hashes; input-check.log is the original verification result. For the E3 Linux binary, use the bound 0302 workshop packet and run its official hash-bound installer. The fresh installation here was OCaml 4.14.1, GMP 6.3.0, Zarith 1.13, m4 1.4.19; reference evaluator source tree at base e674e4593585ad6bb6077faea7a2de9600e10587 matched the 0302 regular tree, compiled in the shared workshop with no source change, Linux build shell/linker only. The old E3 printed value names are intentional; this is not an implementation of the new draft name spelling.

Exact actual executable binary SHA-256 c2712bb7b6997cb68345c4a4b0e1208b360543e348b70e640f46e50d9c57ffad. This checks a frozen environment, not portability. Build logs and versioned source material are in the bound 0302 packet, not reprinted here. E4 script exact at commit 5bcbe5051327f5eff66517ff177d5c16bf167dc6, cloud-deliveries/2026-12-22-last-review-of-multiplication/evaluator/e4.mjs, hash 48ac1bf19d14dad53e8ed7204c6cb4ecbb1e325d5e68523e01fff0a5869c409b. Entire 583-line module read before execution; imports `node:fs` and `node:readline` are standard library, no external module or network. Node v24.24.0, `--jitless --max-old-space-size=128` under 1GiB AS (ordinary Node startup was unavailable under this bound); peer draft only. Windows NOT RUN.

Use separate scratch outputs, not edits to the packet, and the shared workshop lock. Actual scripts implement per-child limits. The outer Python process is also capped at 1GiB. Bash (set paths to the matching local files before invoking):

```sh
cd /path/to/this/delivery
E3=/path/to/workshop-base/build/evaluator
E4=/path/to/pinned/e4.mjs
LOCK=/path/to/shared-workshop/build.lock
OUT=/path/to/new-output-directory
ulimit -v 1048576
sha256sum -c ACTUAL-FREEZE.sha256
python -B replay.py "$E3" "$E4" --node node --lock "$LOCK" --out "$OUT"
```

Equivalent actual retry, in a new output folder, preserving the original ledger:

```sh
python -B retry.py "$E3" "$LOCK" /path/to/new-retry-output
```

Pre-run model/regeneration command (separate output directory, stdlib Python, 1GiB AS):

```sh
python -B panel.py /path/to/new-model-output
```

Reconstruct the original pretty JSON proof list and check its frozen SHA-256 (the compact JSONL chunk is itself byte-bound):

```sh
python -B - <<'PY'
import json,hashlib,pathlib
rows=[json.loads(l) for p in sorted(pathlib.Path('.').glob('CERTIFICATES-*.jsonl')) for l in p.open()]
b=(json.dumps(rows,indent=2)+'\n').encode()
assert hashlib.sha256(b).hexdigest()=='16fb77d1c9e94e0a2eb6085a6a4826c7ae3813f09156e0b549a32896c3ef3ce9'
print(len(rows),'certificates, reconstructed digest',hashlib.sha256(b).hexdigest())
PY
```

A complete actual record must end with LF and a public projection. The independent host tally recomputes running paid pairs from actual private-event debits; compares projected result, cost and event count to fixed predictions, and labels any cap or refusal separately. Match is agreement to the prediction, not a statement that every input has a positive certificate. Capture hashes bind original bytes, with selected small raw records retained; absent large raw streams require rerunning. A timeout is NOT RUN for the full comparison, even when an execution began. A separately frozen full-budget retry is new evidence, not replacement of the first row.
