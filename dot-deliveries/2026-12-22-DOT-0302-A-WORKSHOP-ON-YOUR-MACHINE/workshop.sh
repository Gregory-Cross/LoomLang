#!/bin/bash
# One command: bash workshop.sh PUBLIC_BARE_REPO NEW_EMPTY_WORKSHOP
# Linux only; no owner machine, no settings changes, all outputs in new scratch.
set -euo pipefail
test "$#" -eq 2
here=$(cd -- "$(dirname -- "$0")" && pwd)
repo=$(realpath "$1")
root=$(realpath -m "$2")
mkdir -p "$root"
test -z "$(ls -A "$root")"
bash "$here/install-tools.sh" "$root"
bash "$here/smoke-tools.sh" "$root" > "$root/tool-smoke.log"
export PYTHONDONTWRITEBYTECODE=1
python -B "$here/evaluator/prepare.py" --git-dir "$repo" --out "$root/prepared"
timeout 300 bash "$here/evaluator/build.sh" "$root/prepared" "$root/prefix" "$root/evaluator" "$root/build.lock"
# Both commands record differences in result.json. Continue to compiler even
# if an earlier process fails; inspect reports before returning verdict.
set +e
timeout 1800 flock "$root/build.lock" python -B "$here/evaluator/check.py" suites --prepared "$root/prepared" --exe "$root/evaluator/evaluator" --out "$root/suites"
suite_rc=$?
timeout 1800 flock "$root/build.lock" python -B "$here/evaluator/check.py" checks --prepared "$root/prepared" --exe "$root/evaluator/evaluator" --out "$root/checks"
checks_rc=$?
timeout 600 python -B "$here/evaluator/compare-r2.py" --prepared "$root/prepared" --capture "$root/checks" --out "$root/checks-r2.json"
r2_rc=$?
set -e
bash "$here/compiler/replay.sh" "$repo" "$root/compiler" "$root/build.lock" "$root/check.lock"
(
flock "$root/build.lock"
ulimit -v 1048576
timeout 12 "$root/evaluator/evaluator" E3/G28 ordinary program-stdin 618 < "$root/compiler/compiler/m2/editions/E3/mixed/G28.json" > "$root/compiler/evaluator.jsonl"
)
python -B "$here/compiler/compare_records.py" "$root/compiler/native.jsonl" "$root/compiler/evaluator.jsonl"
printf 'suite_exit=%s checks_exit=%s corrected_comparator_exit=%s\n' "$suite_rc" "$checks_rc" "$r2_rc"
test "$suite_rc" -eq 0 && test "$checks_rc" -eq 0 && test "$r2_rc" -eq 0
python -B - "$root" <<'PYDONE'
import json, pathlib, sys
p=pathlib.Path(sys.argv[1]); s=json.loads((p/"suites/result.json").read_bytes()); c=json.loads((p/"checks-r2.json").read_bytes())
print("suite_identity_matches",sum(r["raw_identity_matches"] for r in s["suites"]),"of",len(s["suites"]),"checks_mismatch_runs",c["corrected_mismatch_runs"])
raise SystemExit(0 if not s["anomalies"] and all(r["raw_identity_matches"] for r in s["suites"]) and c["corrected_mismatch_runs"]==0 else 1)
PYDONE
