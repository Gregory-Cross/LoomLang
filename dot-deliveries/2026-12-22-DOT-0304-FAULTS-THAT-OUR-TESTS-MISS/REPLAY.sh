#!/usr/bin/env bash
# Usage: bash REPLAY.sh WORKSHOP_BASE OCAML_PREFIX HASH_BOUND_INPUTS FRESH_WORKSPACE SHARED_BUILD_LOCK
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
workspace=$(realpath "$1"); prefix=$(realpath "$2"); inputs=$(realpath "$3")
work=$(realpath -m "$4"); lock=$(realpath -m "$5")
mkdir "$work"
# WORKSHOP_BASE is the reproducibly prepared and built public 0302 evaluator at this card's base.
(cd "$here"; sha256sum -c FREEZE.sha256; sha256sum -c SUPPLEMENT-FREEZE.sha256; sha256sum -c UNIT-FREEZE.sha256; for seal in ADAPTIVE-*-FREEZE.sha256; do sha256sum -c "$seal"; done)
flock "$lock" bash -c 'ulimit -v 1048576; python -B "$1/prior-replay.py" --inputs "$2" --workshop "$3" --out "$4/prior"' _ "$here" "$inputs" "$workspace" "$work"
args=(--prepared "$workspace/prepared" --base "$workspace/build" --prefix "$prefix" --delivery "$here" --work "$work" --lock "$lock")
python -B "$here/runner.py" campaign "${args[@]}"
python -B "$here/supplement-run.py" "${args[@]}"
python -B "$here/unit-run.py" "${args[@]}"
for script in "$here"/adaptive*-run.py; do python -B "$script" --base "$workspace/build" --delivery "$here" --work "$work" --lock "$lock"; done
python -B "$here/cover.py" prior "${args[@]}" --prior "$work/prior"
python -B "$here/cover.py" cover "${args[@]}" --prior "$work/prior"
flock "$lock" bash -c 'ulimit -v 1048576; python -B "$1/audit-baseline.py" "$2/baseline.jsonl" "$3/compiler/m2/editions/E3/checks.json" "$2/E3-baseline-audit.json"' _ "$here" "$work" "$inputs"
