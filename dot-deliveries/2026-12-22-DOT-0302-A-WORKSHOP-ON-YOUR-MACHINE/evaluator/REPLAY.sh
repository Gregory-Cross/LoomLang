#!/usr/bin/env bash
# Reproduce evaluator build and the two frozen capture sets, using already built OCaml 4.14.1.
# Usage: bash REPLAY.sh PUBLIC_BARE_GIT LOCAL_OCAML_PREFIX FRESH_WORKDIR SHARED_SERIAL_LOCK
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
repo=$(realpath "$1")
prefix=$(realpath "$2")
work=$(realpath -m "$3")
lock=$(realpath -m "$4")
mkdir "$work"
python -B "$here/prepare.py" --git-dir "$repo" --out "$work/prepared"
bash "$here/build.sh" "$work/prepared" "$prefix" "$work/build" "$lock"
(
  exec 9>"$lock"
  flock 9
  ulimit -v 1048576
  timeout 600 python -B "$here/check.py" suites --prepared "$work/prepared" --exe "$work/build/evaluator" --out "$work/suites"
  timeout 600 python -B "$here/check.py" checks --prepared "$work/prepared" --exe "$work/build/evaluator" --out "$work/checks"
  timeout 30 python -B "$here/compare-r2.py" --prepared "$work/prepared" --capture "$work/checks" --out "$work/checks-r2.json"
  python -B "$here/gate.py" "$work/suites/result.json" "$work/checks/result.json" "$work/checks-r2.json"
)
