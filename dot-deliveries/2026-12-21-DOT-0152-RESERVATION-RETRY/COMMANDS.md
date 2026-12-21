# Reproduction and validation

The public pin was fetched without a source checkout. Exact commands
below use `public` for the isolated Git object store, relative to its
parent directory, and use the delivery directory for the Python checks.
No private paths or records are needed for replaying the delivered evidence.

```sh
git init -q public
git -C public fetch --depth=1 https://github.com/Gregory-Cross/LoomLang.git 928720a550f0a51cc93b88a417163b16562f5a94
git -C public rev-parse FETCH_HEAD
# For each of the four public repository paths in INPUT_BINDINGS.json:
git -C public show "928720a550f0a51cc93b88a417163b16562f5a94:$path" | sha256sum
git -C public show "928720a550f0a51cc93b88a417163b16562f5a94:$path" | nl -ba
```

The digest check compared the first field from `sha256sum` with the
listed expected digest before opening the source for technical work.
`VERIFY-INPUTS.log` records the raw byte digests, Git, Bash and Python
versions. Clock values came from `date -u '+… %FT%TZ'`.

Run in this delivery directory, one check at a time:
```sh
sha256sum PREDICTIONS.md FIXTURES.json check_retries.py
(ulimit -v 1048576; python3 -B check_retries.py --fixtures FIXTURES.json --output RETRIES.json)
sha256sum crosscheck_retries.py RETRIES.json
(ulimit -v 1048576; python3 -B crosscheck_retries.py RETRIES.json)
```

The supplied logs preserve clock, input/result hashes, limits,
actual counts and exit codes for the Python execution. The second
checker reads the resulting JSON and does not import the first
checker. Python 3.12.16 used only its standard library under
`RLIMIT_AS=1073741824` soft and hard. Each shuffle census caps at
10 A/B steps and 4,096 complete histories per scenario, with a
separate deterministic one- or two-step C. In all actual runs the
longest A/B+C trace was 10 steps. The byte cross-check also enforces
an 8 MiB JSON file cutoff. `-B` disables bytecode cache writes.

New files are UTF-8 without BOM with LF endings; the fetched source
blobs were read unchanged. Sha256 binds output files in
`OUTPUT_BINDINGS.json` (not the manifest itself).
