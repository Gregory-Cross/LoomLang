# Commands and bounds

Run from cloud scratch. Clone was read-only from the public remote; source work read only the five verified blobs and never checked out or ran the compiler.

```bash
git clone --no-checkout --filter=blob:none https://github.com/Gregory-Cross/LoomLang.git dot-0128-record-presence/public
cd dot-0128-record-presence
ulimit -v 1048576
git -C public rev-parse --verify '928720a550f0a51cc93b88a417163b16562f5a94^{commit}'
date -u +'%Y-%m-%dT%H:%M:%SZ'
git --version
python -B --version
sha256sum --version | sed -n '1p'
ulimit -v
```

For each of the five `path` / `sha256` pairs now recorded in `delivery/INPUT_BINDINGS.json` the extraction loop ran these exact commands (full `git show` invocations and each result are recorded in `delivery/source-check.log`):

```bash
mkdir -p "source/${p%/*}"
git -C public show "928720a550f0a51cc93b88a417163b16562f5a94:$p" > "source/$p"
printf '%s  source/%s\n' "$h" "$p" | sha256sum -c --strict
```

Read with `nl -ba "source/$p"`; this supplied the reported source locations. No Git identity manifest, machine generation, imported source or external captures were consulted.

From the delivery folder, before the checker existed, the hand objects were authored using `printf '%s' '<literal JSON>' > predictions/<ID>.json` (no added LF). Freeze and check commands:

```bash
date -u +'%Y-%m-%dT%H:%M:%SZ'
sha256sum fixtures.json predictions/I{0,1,2}.json predictions/U{0,1,2}.json predictions/{P0,R0}.json
wc -c predictions/I{0,1,2}.json predictions/U{0,1,2}.json predictions/{P0,R0}.json
ulimit -v 1048576
python -B check.py --materialize
python -B check.py
```

The last command replays read-only with existing materialized files. `--materialize` writes only the eight synthetic model objects, in a new `constructed/` directory. The script uses Python standard library only, reads up to 8193 bytes to detect a breach of the 8192-byte object cap, and enforces at most 1073741824 bytes of process address space. It loops over exactly eight base predictions, six single-field controls, four malformed JSON controls and one order-only control, one at a time. Time and version details are printed in the execution logs. No search or cap was reached, and no unlisted file was opened to supply a missing selection.
