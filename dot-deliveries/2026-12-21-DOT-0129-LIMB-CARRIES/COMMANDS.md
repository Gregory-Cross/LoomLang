# Reproduce the finite author check

Versions recorded: Python 3.12.16, Git 2.56.1, GNU Bash 5.2.37(1),
GNU coreutils sha256sum 9.7, Linux 6.18.64 x86_64. See the four clocked
logs for the exact run order and recorded output hashes. No network is
needed for the Python experiment.

## Verify the public source pin (static only)

Run in a separate, new scratch directory, not in the delivery directory.
Do not check out or execute anything.

```bash
set -euo pipefail
pin=928720a550f0a51cc93b88a417163b16562f5a94
git clone --no-checkout --depth=1 --single-branch --no-tags --filter=blob:none \
  https://github.com/Gregory-Cross/LoomLang.git public
git -C public rev-parse HEAD
test "$(git -C public rev-parse HEAD)" = "$pin"
mkdir -p inputs/compiler/src
for p in compiler/NATURALS.md compiler/src/natural.ml compiler/src/natural.mli compiler/natural_corpus.py; do
    git -C public show "$pin:$p" > "inputs/$p"
done
(
    cd inputs
    sha256sum -c - <<'EXPECTED'
e1d9082d9e1a46edc0c20181bf8a46100e29be512b411a79d91206204d038fa7  compiler/NATURALS.md
c9daba2f8925ada42019bd530172c22180bc65be2f1cf66bb266ca95bf5db69a  compiler/src/natural.ml
8ca5c6f2623ffddbd7603bb71e243cba694574f3caeea59d537f047aea063760  compiler/src/natural.mli
3a63a0d4fb803b4339de1b5621f56b26337fd02299e472c4567ceb3a602bac4a  compiler/natural_corpus.py
EXPECTED
)
(cd inputs && sha256sum compiler/NATURALS.md compiler/src/natural.ml compiler/src/natural.mli compiler/natural_corpus.py)
```

This was the successful retrieval at the exact public pin when it was the
default tip. If reproducing after the tip moves, fetch the exact recorded
commit into the new non-checkout clone, use its named blobs rather than
current HEAD, and verify the four digests before interpreting any source.

## Run the bounded Python experiments

Copy only `predict.py`, `check.py` and `readback.py` to an empty scratch
directory. Run the following there, serially. The scripts create new
evidence files rather than replacing frozen files. Bash sets both soft
and hard address-space limits; the scripts require and report them.

```bash
set -euo pipefail
date -u +%Y-%m-%dT%H:%M:%SZ
(ulimit -v 1048576; python3 -I -B predict.py)
sha256sum FIXTURES.json PREDICTIONS.json predict.py

date -u +%Y-%m-%dT%H:%M:%SZ
(ulimit -v 1048576; python3 -I -B check.py \
  d53405ca1e15492e4e94b9b1feef492446fc526afcca577b27b407a140b6572f \
  3d7d61a248513210d82cc4331aa9927142c46fb2d6068e79259dc87c3251bde2)
sha256sum check.py ACTUAL.jsonl SUMMARY.json MUTATIONS.json

date -u +%Y-%m-%dT%H:%M:%SZ
(ulimit -v 1048576; python3 -I -B readback.py)
date -u +%Y-%m-%dT%H:%M:%SZ
```

The first script knows no limb-loop model. The second refuses changed
fixture or prediction bytes and does all healthy comparisons before the
mutants. The third decodes the written evidence directly and imports
neither previous script. Canonical zero is `[]`. Published `part` hex fields
must be parsed as exact integers if converted.

Bounds: four 7-by-7 matrices; five input limbs per operand, ten product limbs,
and 25 inner multiplication cells per pair. At most 196 pairs for each of
the three serial model mutations. The checker limits each frozen JSON input
to 256 KiB; readback limits each file to 1 MiB. The memory ceiling was
1,073,741,824 bytes (1 GiB). No search, input or memory cap was reached.
