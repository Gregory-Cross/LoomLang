# Replay instructions for Card 0102

**SOURCE.** Public read-only input binding: the exact commit in INPUT_BINDINGS.json, no checked-out repository program was executed. Recreate the five input files using a filtered no-checkout clone to a designated cloud scratch folder (Git 2.56.1 as run). The authorize-only workflow used these commands with the destination set to the card's separate cloud scratch. The path loop has an explicit allowlist; do not follow other references in the source.

```bash
set -eu
pin=928720a550f0a51cc93b88a417163b16562f5a94
mkdir -p inputs
env GIT_TERMINAL_PROMPT=0 GIT_CONFIG_NOSYSTEM=1 GIT_CONFIG_GLOBAL=/dev/null \
  git -c credential.helper= clone --no-checkout --depth=1 --filter=blob:none \
      --revision="$pin" https://github.com/Gregory-Cross/LoomLang.git public
test "$(git -C public rev-parse HEAD)" = "$pin"
for p in compiler/m2/OPEN-ITEM.md \
  compiler/m2/development/a1_charge.c compiler/m2/development/a1_charge.py \
  compiler/m2/runtime/a1_nat.c compiler/m2/runtime/a1_nat.h; do
    mkdir -p "inputs/${p%/*}"
    env GIT_TERMINAL_PROMPT=0 GIT_CONFIG_NOSYSTEM=1 GIT_CONFIG_GLOBAL=/dev/null \
      git -C public -c credential.helper= show "$pin":"$p" > "inputs/$p"
    sha256sum "inputs/$p"
done
```

From an exact copy of the delivery folder beside `inputs`, run the read-only replay:

```bash
(ulimit -Sv 1048576; timeout 30s python3 -I -B check_charges.py ../inputs)
```

The package generation used the same command with `--generate` appended, then the read-only check above. The generation option rewrites five synthetic outputs (including the public input binding) next to the script, so use it only on a separate scratch copy. Read-only verifies them byte for byte. Each measurement is serial. The fixed boundaries are 2,048 width operation cases, 480 matrix positions, four specified sequences within the limit of twelve (at most three steps each), 14 single faults on existing controls, 524,288 bytes per data file, 32,768 bytes for the fixture schedule, 1 GiB virtual memory and 30 seconds. No external library, native/compiled code or captured reference stream is read by the checker. See RUN.log for the exact measured tool versions and first comparison fields.
