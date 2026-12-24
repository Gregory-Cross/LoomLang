#!/usr/bin/env bash
# Combined reproduction recipe; not separately run end to end here.
set -eu
D=$(cd "$(dirname "$0")" && pwd); I=$(realpath "$1"); L=$(realpath "$2"); T=$(realpath -m "$3"); LOCK=$(realpath -m "$4")
python -B "$D/verify-inputs.py" "$I"
python -B "$D/stage-E4.py" "$I" "$T"
mkdir -p "$T/olean/LoomE4/Names"
export LEAN_PATH="$T/olean:$T/reference/E4:$T/reference/E3:$T"
cd "$T"
run(){ flock -w 180 "$LOCK" bash -c 'ulimit -v 8388608; timeout 150s "$@"' bash "$L" -j1 -s65536 "$@"; }
run -o olean/Borrow.olean reference/E4/Borrow.lean
for m in Value Program Price Run Width Total Allowance Refused Admission Rules Names/Named Decode;do run -o "olean/LoomE4/$m.olean" "reference/E4/LoomE4/$m.lean";done
cp "$D/proofs/"*.lean .
cp "$D/reference-runs/program.json" .
for m in Meaning662 SOSMath662 CoeffModel662 SOSProgram662 SOSValue662 SOSVecCommon662 SOSVecEq662 SOSSum662 SOSVectors662 SOSCoeffs662 SOSMain662 SOSCover662 SOSGate662 SOSProved662; do run -o "olean/$m.olean" "$m.lean";done
run SOSGraph662.lean
