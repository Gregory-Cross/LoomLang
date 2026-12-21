# Reproduction commands

The public acquisition ran separately from the author checks. `INPUT_CHECK.log` records Git 2.56.1, the exact pinned tip guard, the five raw blob extractions and their SHA-256 comparison. The source blobs are not included in this delivery. In a fresh directory next to a copy of the delivery:

```bash
set -euo pipefail
export LC_ALL=C TZ=UTC GIT_TERMINAL_PROMPT=0 GIT_CONFIG_NOSYSTEM=1 GIT_CONFIG_GLOBAL=/dev/null
git -c credential.helper= -c credential.interactive=never -c core.hooksPath=/dev/null clone --depth=1 --no-checkout https://github.com/Gregory-Cross/LoomLang.git public
pin=928720a550f0a51cc93b88a417163b16562f5a94
test "$(git -C public rev-parse --verify 'HEAD^{commit}')" = "$pin"
mkdir -p inputs/compiler/src
for file in compiler/METER.md compiler/src/meter.ml compiler/src/meter.mli compiler/src/natural.ml compiler/src/checker.mli; do
  git -C public show "$pin:$file" > "inputs/$file"
done
```

The original check compared the five extracted bytes to the digests in `INPUT_BINDINGS.json` with `sha256sum -c`. If the tip has changed, acquire the exact named commit explicitly rather than substituting the current tip. The checker also verifies all five raw digests before interpreting them.

From the delivery directory, the exact author check was:

```bash
export LC_ALL=C TZ=UTC
ulimit -v 1048576
python3 -I -B check_widths.py --public-inputs ../inputs --output WIDTHS.json
python3 -I -B readback.py
```

The checker creates its output exclusively. Replay on a separate copy without the generated WIDTHS.json, or use a new output name and compare it to the supplied WIDTHS.json. Do not overwrite the sealed delivery. The readback loads just WIDTHS.json, not any source or checker code, and executes no quotation or payment. Both checks ran serially, with bytecode disabled and the same 1 GiB virtual-memory limit. The checker refuses inputs beyond 64 KiB per source/fixture or modeled integers wider than 256 bits; readback has a 1 MiB file ceiling. None was reached. Use a separately written check for independent review.
