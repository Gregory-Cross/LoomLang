#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
ulimit -v 1048576
p=../inputs/dot-deliveries/2026-12-21-DOT-0178-ONE-PROGRAM-ANY-SIZE
echo '$ ulimit -v'; ulimit -v
echo '$ python -B --version'; python -B --version
echo '$ date -u +%FT%TZ'; date -u +%FT%TZ
set -x
python -B panel.py groups --prior "$p" --out GROUPS.json
python -B panel.py let-only --prior "$p" --out LET-ONLY.json
# A second actual rank code branch removes the unused accumulator; the third
# handles proved all-zero residual suffixes. Compare full symmetric construction too.
python -B panel.py alternatives --t 4 6 8 --k 8 --arm skinny trim sym trim-sym --prior "$p" --out ALTERNATIVES.json
set +x
echo '$ date -u +%FT%TZ'; date -u +%FT%TZ
