#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
ulimit -v 1048576
p=../inputs/dot-deliveries/2026-12-21-DOT-0178-ONE-PROGRAM-ANY-SIZE
echo '$ ulimit -v'; ulimit -v
echo '$ python -B --version'; python -B --version
echo '$ date -u +%FT%TZ'; date -u +%FT%TZ
set -x
python -B preferred.py --prior "$p" --calibration SYM-SPECIAL-PANEL.json "$@"
if [ "${1:-}" != "--emit-only" ]; then python -B probe_groups.py --k 2 --preferred; fi
set +x
echo '$ date -u +%FT%TZ'; date -u +%FT%TZ
