# Reproduction

The author used a separate public Git clone (no checkout), Git 2.56.1, Bash, CPython 3.12.16 and GNU timeout 9.7. All paths below are relative to a separate scratch directory or this delivery. Only these five blobs were extracted and inspected. The compiler and its dependencies are never loaded.

## Acquisition and digest gate

From the parent of the delivery folder (create only these scratch paths if needed):

    set -euo pipefail
    pin=928720a550f0a51cc93b88a417163b16562f5a94
    GIT_TERMINAL_PROMPT=0 timeout 20s git -c core.hooksPath=/dev/null clone --no-checkout --filter=blob:none https://github.com/Gregory-Cross/LoomLang.git public
    git -C public rev-parse --verify "$pin^{commit}"
    mkdir -p inputs/compiler/src inputs/compiler/fixtures/reader
    for f in compiler/READER.md compiler/src/reader.ml compiler/src/reader.mli compiler/src/driver.ml compiler/fixtures/reader/cases.jsonl; do
        git -C public show "$pin:$f" > "inputs/$f"
    done
    (cd inputs && sha256sum -c <<'DIGESTS'
    f06e77bd2a9331e6ef410593c0286a6ea04d4092af9576cf127379fb4bd6c71c  compiler/READER.md
    48fa4d783fed47b28a58d73fbccf9cff52e5455d84b4579ac32a7b42e5d5a01d  compiler/src/reader.ml
    601b0d7256939eed8369ec9196ef1f97a3cf6431e4fb3d5661a316484187159c  compiler/src/reader.mli
    99cc7c2beeb7f5d9f9821aba7e1ec0345c5451095e4cb9cd253c2374e0a38736  compiler/src/driver.ml
    c2eb504de3a307ff8e9c986650c8eb6cb413dc2fa517660b0a9b7619f224c28d  compiler/fixtures/reader/cases.jsonl
    DIGESTS
    )

The recorded UTC-check window and hash checks are in INPUT_VERIFICATION.log. The supplied descriptor is treated as JSON-lines metadata only. Unlisted paths referenced by any source or descriptor are opaque.

## Bounded models

From the delivery directory:

    TZ=UTC date -u +%Y-%m-%dT%H:%M:%SZ
    sha256sum PREDICTIONS.md SYNTHETIC_FIXTURES.json
    ulimit -v 1048576
    time timeout 120s python3 -B CHECK.py --fixtures SYNTHETIC_FIXTURES.json --descriptors ../inputs/compiler/fixtures/reader/cases.jsonl --out UTF8.replay.json
    TZ=UTC date -u +%Y-%m-%dT%H:%M:%SZ

The author's run used UTF8.json as the output and is clocked in RUN.log. The census is serial; 280,000 labelled corpus rows and 24 bytes per source are enforced, with targeted mutations on existing labels only. Both metadata inputs have a 131,072-byte bound. The replay output can be compared by family ordered_sha256 or bytewise under the same Python and virtual-memory settings. A missing descriptor selection is explicitly NOT RUN. The 120-second shell backstop reports CAPPED on exit 124; the author's bounded run finished normally.
