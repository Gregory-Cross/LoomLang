# Commands and replay

Cloud scratch only; tool versions, UTC bounds and observed results are in `RUN-LOG.txt`. The shell limits virtual memory to 1,048,576 KiB, the two Python programs additionally enforce an address-space ceiling of 1 GiB, and each simulated stream is limited to 8,200 read attempts. Cases and programs ran serially for this card. Neither script imports repository code or touches a synthetic path. Python 3 standard library only; `-B` suppresses bytecode output.

## Public source extraction and verification

Run from a fresh scratch folder with the delivery material in `delivery/`:

```sh
set -eu
ulimit -v 1048576
pin=928720a550f0a51cc93b88a417163b16562f5a94
URL=https://github.com/Gregory-Cross/LoomLang.git
git -c credential.helper= -c core.hooksPath=/dev/null clone --quiet --no-checkout --no-tags --single-branch "$URL" public
git -C public rev-parse --verify "$pin^{commit}"
mkdir inputs
for f in compiler/DRIVER.md compiler/src/driver.ml compiler/src/run_record.ml compiler/src/reader.mli; do
  mkdir -p "inputs/$(dirname "$f")"
  git -C public show "$pin:$f" >"inputs/$f"
done
(cd inputs && sha256sum -c - <<'EOF'
38b41a7c792f403f968048d5984ad0aa33517351d1c2ab64c3e4bd2a796dfe9f  compiler/DRIVER.md
99cc7c2beeb7f5d9f9821aba7e1ec0345c5451095e4cb9cd253c2374e0a38736  compiler/src/driver.ml
6163a41438a379da3501251f8aab523bd4156a083c80f64325cc8007a99919a7  compiler/src/run_record.ml
601b0d7256939eed8369ec9196ef1f97a3cf6431e4fb3d5661a316484187159c  compiler/src/reader.mli
EOF
)
```

Reading was limited to the four extracted blobs. No path cited by those documents was followed.

## Synthetic checks

To compare against the sealed forecasts and results without changing the delivery, run from the folder containing `delivery/`:

```sh
set -eu
ulimit -v 1048576
python3 -B delivery/check_streams.py --verify
```

For fresh figures on a separate copy, run the following, in order. The first command writes the deterministic fixtures and forecast. The second validates the forecast SHA-256 bindings from the preregistration. The third writes `STREAMS.json`; the fourth compares bytes of a fresh in-memory replay with that file, without rewriting it.

```sh
set -eu
ulimit -v 1048576
python3 -B delivery/predict.py
sha256sum -c - <<'EOF'
c5a71d3bdf0b3363450edd97ba2320bc3c3a8a120f6761cccf8e3cec66873424  delivery/FIXTURES.json
516f86cbd476914d6310401b6e2bc9e396a0deb65f72cd591aa778fd3fefd173  delivery/PREDICTIONS.json
EOF
python3 -B delivery/check_streams.py
python3 -B delivery/check_streams.py --verify
```
