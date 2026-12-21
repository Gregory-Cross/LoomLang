# Runbook · DOT-0123

This delivery has no dependency on a repository checkout, compiler, program interpreter, third-party Python package, or generated public fixture. `PROVENANCE.log`, `PREDICTIONS.log`, `MODELS.log` and `COVERAGE.log` record the UTC times, commands and results obtained in this run. Tools used: Git 2.56.1, Python 3.12.16 (standard library), GNU Bash 5.2.37(1), GNU coreutils sha256sum 9.7. The initial no-checkout clone and all five pin checks completed at 20:38:59 UTC; the pin was then rechecked against the retained byte copies under `PROVENANCE.log`.

## Pin and files

From a scratch parent outside this delivery (Bash), the no-checkout clone and extraction commands are:

```bash
set -euo pipefail
git -c core.hooksPath=/dev/null clone --no-checkout --filter=blob:none --single-branch --branch main https://github.com/Gregory-Cross/LoomLang.git public
pin=928720a550f0a51cc93b88a417163b16562f5a94
git -C public rev-parse --verify "$pin^{commit}"
test ! -e public/compiler
mkdir -p public-inputs/compiler/src public-inputs/compiler/fixtures/checker
while read -r path digest; do
  git -C public cat-file blob "$pin:$path" > "public-inputs/$path"
  printf '%s  %s\n' "$digest" "public-inputs/$path" | sha256sum -c -
done <<'MANIFEST'
compiler/CHECKER.md f6fa6df93b8e5073a460316f164f424c0ae893730f7d8d1ebdd2a447e1068c4c
compiler/src/checker.ml 81205523d6fb9b186c664022faeee53a4d5cf1f89d65edc17a8ffe1577bd1496
compiler/src/checker.mli 9a8f05938d913ba1fadbd25e56f67a1ec8689fc6f3b1f757b30553ef6ca2aa80
compiler/src/reader.mli 601b0d7256939eed8369ec9196ef1f97a3cf6431e4fb3d5661a316484187159c
compiler/fixtures/checker/cases.jsonl 4e263bc90bb6449d0a17f13d296f0b393eaab91daad1b0c0e1e90f9c17d418c2
MANIFEST
```

Stop on mismatch. Do not follow references or imports mentioned in the files. The five byte extractions are not shipped in the delivery.

## Bounded author checks

To reproduce, make a scratch copy of the delivery alongside that `public-inputs` directory, and enter the copy. The three commands run serially (Bash `ulimit -v` is in KiB, set to 1,048,576, equivalent to 1 GiB; `ulimit -t 20` adds a per-process CPU backstop). Use `-B` to disable Python cache writes. The models verify the address-space ceiling. The synthetic selection is fixed at 48 cases, with 12 total program/definition/expression nodes per case and 256 source bytes per input. The instrumented model input is bounded to 512 KiB; the sealed public data scan reads at most 64 KiB and exactly 82 lines. No parallel checks and no generated fixture expansion. Do not run these scripts for the separate independent review if that review instead stipulates independent constructions.

```bash
set -euo pipefail
date -u +'%Y-%m-%dT%H:%M:%SZ'
(ulimit -v 1048576; ulimit -t 20; python3 -B predict.py)
sha256sum PREDICTIONS.md predict.py PRIORITY.json
(ulimit -v 1048576; ulimit -t 20; python3 -B check_priority.py PRIORITY.json RESULTS.json)
(ulimit -v 1048576; ulimit -t 20; python3 -B audit_public.py ../public-inputs/compiler/fixtures/checker/cases.jsonl PUBLIC_COVERAGE.json)
date -u +'%Y-%m-%dT%H:%M:%SZ'
```

Expected: 48 ranked matches and 48 operational matches, 144 variant checks with 4/3/9 changes, 82 existing rows inspected as data and zero native/fixture runs. Caps or missing prespecified selections terminate with `CAPPED` or `NOT RUN`; no such limit was hit in these selections. A failed initial authoring attempt at generating predictions, before any model test or sealing, is noted in `PREDICTIONS.log`.

Hashes in `OUTPUT_BINDINGS.json` are SHA-256 of each delivery file as bytes, including `INPUT_BINDINGS.json` but excluding the output manifest itself.
