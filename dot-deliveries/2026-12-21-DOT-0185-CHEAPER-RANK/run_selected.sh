#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
ulimit -v 1048576
p=../inputs/dot-deliveries/2026-12-21-DOT-0178-ONE-PROGRAM-ANY-SIZE
echo '$ ulimit -v'; ulimit -v
echo '$ python -B --version'; python -B --version
echo '$ date -u +%FT%TZ'; date -u +%FT%TZ
: "${1:?candidate arm}" "${2:?group size}" "${3:?candidate panel}"
set -x
python -B selected.py --prior "$p" --style "$1" --k "$2" --calibration "$3"
python -B verify_values.py OBSERVED-VALUES.json --out VALUE-CHECKS.json
# Probe k=2 is the bounded compact grouping kept in the selected document.
python -B probe_groups.py --k 2
python -B suffix_cases.py
sha256sum PROFILE.md programs/H{4,6,8}.json compact/H{4,6,8}.json
set +x
echo '$ date -u +%FT%TZ'; date -u +%FT%TZ
