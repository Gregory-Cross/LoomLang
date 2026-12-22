#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
ulimit -v 1048576
p=../inputs/dot-deliveries/2026-12-21-DOT-0178-ONE-PROGRAM-ANY-SIZE
echo '$ ulimit -v'; ulimit -v
echo '$ python -B --version'; python -B --version
echo '$ date -u +%FT%TZ'; date -u +%FT%TZ
set -x
python -B panel.py alternatives --t 8 --k 2 --arm compact-trim --prior "$p" --out COMPACT-PANEL.json
python -B selected.py --prior "$p" --style compact-trim --k 2 --calibration COMPACT-PANEL.json --emit-only
python -B panel.py alternatives --t 8 --k 2 --arm sym-special --prior "$p" --out SYM-SPECIAL-PANEL.json
set +x
echo '$ date -u +%FT%TZ'; date -u +%FT%TZ
