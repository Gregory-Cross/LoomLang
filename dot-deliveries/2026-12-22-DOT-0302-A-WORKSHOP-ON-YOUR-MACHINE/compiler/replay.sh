#!/bin/bash
# Usage: bash replay.sh PUBLIC_BARE_REPO NEW_EMPTY_DIR BUILD_LOCK CHECK_LOCK
# All inputs in immutable public base; never writes the repository.
set -eu
if [ "$#" != 4 ]; then echo "usage: $0 PUBLIC_BARE_REPO NEW_EMPTY_DIR BUILD_LOCK CHECK_LOCK" >&2; exit 2; fi
assets=$(cd -- "$(dirname -- "$0")" && pwd)
repo=$(realpath -- "$1")
work=$(realpath -m -- "$2")
buildlock=$(realpath -m -- "$3")
checklock=$(realpath -m -- "$4")
base=9485e685588adab3aa95dece386ba0d9df7aff95
mkdir -p -- "$work"
test -z "$(ls -A -- "$work")" || { echo "refuse nonempty replay folder" >&2; exit 2; }
cd -- "$work"
# Source list is the fixed list of pinned base paths, not a repo executable.
mapfile -t paths < <(cut -d' ' -f3- "$assets/source-sha256.txt")
git --git-dir="$repo" archive "$base" "${paths[@]}" | tar -xf -
sha256sum -c "$assets/source-sha256.txt"
mkdir standins
cp "$assets"/{windows.h,io.h} standins/
cp "$assets"/{measure.py,run_child.py} .
gcc --version | head -1
python --version
frame=compiler/m2/editions/E3/mixed/G28.json
# G28 is the single desk fixture bound by the card's checks.json.
export PYTHONDONTWRITEBYTECODE=1
timeout 180 flock -w 150 "$checklock" bash -c 'ulimit -v 1048576; python -B measure.py print.metrics 30 python -B compiler/m2/machine/a1_bundle.py compiler/m2/editions/E3/mixed/G28.json generated production >print.out 2>print.err'
timeout 180 flock -w 150 "$checklock" bash -c 'ulimit -v 1048576; PYTHONPATH=compiler/m2/machine python -B -c "from pathlib import Path; from a1_emit import prepare; Path(\"offer.json\").write_bytes(prepare(Path(\"compiler/m2/editions/E3/mixed/G28.json\").read_bytes(),\"ordinary\")[1])"'
timeout 950 flock -w 900 "$buildlock" flock -w 45 "$checklock" bash -c 'ulimit -v 1048576; python -B measure.py gcc.metrics 90 gcc -std=gnu11 -O2 -Wall -Wextra -DA1_DEVELOPMENT=0 -Istandins generated/child.c generated/m1_admission.c generated/m1_nat.c generated/m1_records.c generated/m1_runtime.c generated/live.c generated/program.c -o image >gcc.out 2>gcc.err'
timeout 60 flock -w 30 "$checklock" bash -c 'ulimit -v 1048576; python -B measure.py run.metrics 30 python -B run_child.py image offer.json native.jsonl native.err >run.out 2>run.err'
cat print.metrics gcc.metrics run.metrics run.out
sha256sum generated/program.c generated/manifest.json generated/export.p2 offer.json image native.jsonl
