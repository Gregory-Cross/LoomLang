#!/bin/bash
set -eu
# replay the bounded, benign display-only experiment, never an installed/accepted Windows run
# bash REPLAY.sh VERIFIED_PUBLIC_TREE HASH_BOUND_INPUT_ROOT VERIFIED_LINUX_EVALUATOR FRESH_WORK SHARED_NATIVE_LOCK
here=$(cd "$(dirname "$0")" && pwd)
public=$(realpath "$1"); inputs=$(realpath "$2"); exe=$(realpath "$3"); work=$(realpath -m "$4"); lock=$(realpath -m "$5")
mkdir -p "$work"; test -z "$(ls -A "$work")" || { echo 'refuse nonempty workspace'; exit 2; }
ulimit -v 1048576
python -B "$here/verify-inputs.py" "$inputs" "$public" "$exe" > "$work/VERIFY.log"
prior="$inputs/dot-deliveries/2026-12-22-DOT-0304-FAULTS-THAT-OUR-TESTS-MISS"
standins="$work/standins";mkdir "$standins"
cp "$inputs/cloud-deliveries/2026-12-22-review-of-stops-and-refusals/shared/compiled/include/"{io.h,windows.h} "$standins/"
packet="$work/packet";mkdir "$packet"
cp "$here/"{FAULTS.json,SAFE-NUMERIC-R1.json,GENERATED-FAULTS.json,NEW-TUPLE-SUBJECT.json,KEY-GENERATED-COVER.json,NUMERIC-REPLAY-INDEX.json} "$packet/"
args=(--public "$public" --work "$work" --delivery "$packet" --prior "$prior" --standins "$standins" --lock "$lock")
timeout 600s python -B "$here/run.py" prepare "${args[@]}" > "$work/PREPARE.log" 2>&1
timeout 600s python -B "$here/batch-baseline.py" "${args[@]}" > "$work/BASELINE.log" 2>&1
timeout 600s python -B "$here/batch-reference.py" "${args[@]}" --evaluator "$exe" > "$work/REFERENCE.log" 2>&1
timeout 600s python -B "$here/batch-campaign.py" markers "${args[@]}" > "$work/MARKERS.log" 2>&1
timeout 30s python -B "$here/supplement.py" --public "$public" --work "$work" --delivery "$packet" --prior "$prior" > "$work/SUPPLEMENT.log" 2>&1
timeout 30s python -B "$here/new-prepare.py" --public "$public" --work "$work" --delivery "$packet" > "$work/NEW-PREPARE.log" 2>&1
timeout 600s python -B "$here/batch-baseline.py" "${args[@]}" > "$work/BASELINE-SUP.log" 2>&1
timeout 600s python -B "$here/batch-reference.py" "${args[@]}" --evaluator "$exe" > "$work/REFERENCE-SUP.log" 2>&1
timeout 600s python -B "$here/batch-campaign.py" markers "${args[@]}" > "$work/MARKERS-SUP.log" 2>&1
timeout 600s python -B "$here/batch-campaign.py" singles "${args[@]}" > "$work/SINGLES.log" 2>&1
timeout 600s python -B "$here/generated-run-r1.py" "${args[@]}" > "$work/GENERATED.json" 2>"$work/GENERATED.log"
# Safe list enforcement is in batch-campaign.py; N03 explicitly excluded, N16 included. The old direct numeric entry point is retired.
timeout 60s python -B "$here/n15-witness.py" "${args[@]}" > "$work/N15-EXTRA.log" 2>&1
timeout 600s python -B "$here/batch-campaign-replay.py" numeric "${args[@]}" --numeric-selection "$packet/NUMERIC-REPLAY-INDEX.json" > "$work/NUMERIC.log" 2>&1
python -B "$here/new-check.py" --work "$work" > "$work/NEW-CHECK.json"
python -B "$here/package.py" --work "$work" --delivery "$packet" > "$work/PACKAGE.log"
timeout 60s python -B "$here/measure-set-r2.py" "${args[@]}" > "$work/MEASURE.log" 2>&1
cp "$work/MEASURE.json" "$packet/MEASURE.json"

cp "$here/check-cover.py" "$packet/check-cover.py"
python -B "$packet/check-cover.py" > "$packet/INDEPENDENT-COVER-CHECK.json"
