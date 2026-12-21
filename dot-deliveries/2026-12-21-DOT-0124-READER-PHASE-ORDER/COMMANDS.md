# Commands and evidence

The cloud author used Linux x86_64, Git 2.56.1 and Python 3.12.16. Bash `ulimit -v 1048576` set a 1 GiB address-space ceiling before each serial evidence operation. Python calls use `-B`; no repo code or fixture harness is imported or executed. `public` below is a sibling no-checkout clone. All paths inside the packet are relative to the delivery folder.

## Public bytes

The clone was obtained with:

```sh
git -c core.hooksPath=/dev/null clone --no-checkout --filter=blob:none --single-branch -- https://github.com/Gregory-Cross/LoomLang.git public
```

From the parent of the delivery folder, the binding check used the following commands for the four `expected path` rows, recorded in SOURCE-CHECK.txt:

```sh
set -euo pipefail
ulimit -v 1048576
date -u +'%Y-%m-%dT%H:%M:%SZ'
git --version
python3 --version
uname -sm
ulimit -v
pin=928720a550f0a51cc93b88a417163b16562f5a94
git -C public rev-parse --verify "$pin^{commit}"
while read -r expected path; do
    actual=$(git -C public cat-file blob "$pin:$path" | sha256sum | cut -d' ' -f1)
    test "$actual" = "$expected"
    printf 'OK %s %s\n' "$actual" "$path"
done <<'INPUTS'
f06e77bd2a9331e6ef410593c0286a6ea04d4092af9576cf127379fb4bd6c71c compiler/READER.md
48fa4d783fed47b28a58d73fbccf9cff52e5455d84b4579ac32a7b42e5d5a01d compiler/src/reader.ml
601b0d7256939eed8369ec9196ef1f97a3cf6431e4fb3d5661a316484187159c compiler/src/reader.mli
c2eb504de3a307ff8e9c986650c8eb6cb413dc2fa517660b0a9b7619f224c28d compiler/fixtures/reader/cases.jsonl
INPUTS
```

Only these blob paths were read, with `git cat-file blob "$pin:$path" | nl -ba` for line references. Unlisted names in their text were not followed.

## From the delivery folder

The precheck sealed expectations before the comparison call, then separately recorded the hashes of the manually prepared phase table and mutation predictions. The descriptor command processed just the pinned JSON Lines metadata (64 KiB input ceiling).

```sh
set -euo pipefail
ulimit -v 1048576
date -u +'%Y-%m-%dT%H:%M:%SZ'
python3 -B prepare_cases.py
sha256sum SYNTHETIC.json PREDICTIONS.json
date -u +'%Y-%m-%dT%H:%M:%SZ'

git -C ../public cat-file blob 928720a550f0a51cc93b88a417163b16562f5a94:compiler/fixtures/reader/cases.jsonl | python3 -B read_descriptors.py
sha256sum FIXTURE-CENSUS.json

date -u +'%Y-%m-%dT%H:%M:%SZ'
sha256sum PHASES.json MUTATION-PREDICTIONS.md
```

Sealed predictions were verified before the standalone model ran. Replaying `check.py` without the write flag is read-only and needs no clone. Use a copy if regenerating `RESULTS.json` or the prediction files.

```sh
set -euo pipefail
ulimit -v 1048576
date -u +'%Y-%m-%dT%H:%M:%SZ'
python3 --version
ulimit -v
awk '$2=="SYNTHETIC.json" || $2=="PREDICTIONS.json" || $2=="PHASES.json" || $2=="MUTATION-PREDICTIONS.md"' PRECHECK.txt | sha256sum -c -
sha256sum check.py
python3 -B check.py --write-results
sha256sum RESULTS.json
wc -c SYNTHETIC.json PREDICTIONS.json RESULTS.json
date -u +'%Y-%m-%dT%H:%M:%SZ'
```

The first comparison ran on 107 fixed source/limit records, not a search. The checker stops CAPPED beyond 128 source bytes, 108 records or 512 KiB per JSON input. It reports NOT RUN if the memory cap is absent. Each model transformation was evaluated serially; all four ran over those same records. No I/O, native tool, host fault or load-path control was run.
