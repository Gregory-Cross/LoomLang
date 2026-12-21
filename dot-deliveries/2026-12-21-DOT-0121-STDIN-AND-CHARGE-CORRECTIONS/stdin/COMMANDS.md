# 0121 stopped-stdin desk replay

No project source is executed. Use an existing public LoomLang clone containing the pinned commits listed in [`../INPUT_BINDINGS.json`](../INPUT_BINDINGS.json). Read only the named public paths. This packet's preparation bound cached contents to Git tree blob IDs and also matched every original SHA-256 and length in the two public output manifests. The ten pinned source files also matched the original SHA-256 bindings. All same-byte comparisons used raw bytes, without line-ending conversion.

From this folder in a copy of the packet:

```bash
set -eu
repo=/absolute/path/to/public/LoomLang
work=$(mktemp -d)
prior=166cb9157065242be53e8caf4927185537edf124
prior_file=dot-deliveries/2026-12-21-DOT-0101-STOPPED-STDIN/STDIN.json
git -C "$repo" cat-file blob "$prior:$prior_file" > "$work/STDIN.json"
(ulimit -Sv 1048576; timeout 30s python3 -I -B check_stdin.py "$work/STDIN.json")
```

The script verifies the input SHA-256 and reproduces the corrected `STDIN.json` byte for byte. Add `--generate` only in a scratch copy to write that output. The generator does not change the old input. Each command uses one serial standard-library process, 1 GiB virtual address limit, 30-second wall cap, 262,144-byte data cap, exactly 48 matrix + 12 original contrasts + 9 matched controls, and a wrapper-only projection unit. The 4,096-byte live-line bound is a modeled premise. `RUN.log` records the actual exercised commands and versions. No source imports, launch evidence, historical replay or installation is produced.
