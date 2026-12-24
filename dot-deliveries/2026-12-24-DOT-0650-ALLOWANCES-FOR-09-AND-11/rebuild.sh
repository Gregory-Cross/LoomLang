#!/usr/bin/env bash
# Reproduce on a fresh Linux scratch folder; use an already verified source bundle.
# Arguments: input root (staged SHA-bound public paths), Lean 4.34.0 binary, new scratch, shared build lock.
set -eu
D=$(cd "$(dirname "$0")" && pwd)
I=$(realpath "$1"); LEAN=$(realpath "$2"); W=$(realpath -m "$3"); LOCK=$(realpath -m "$4")
[ ! -e "$W" ] || { echo 'scratch must not exist'; exit 2; }
python -B "$D/verify-inputs.py" "$I"
mkdir -p "$W"/olean/{LoomE3/Programs,LoomE3/Names,Shelf/Walk,Shelf/Code}
cd "$W"
export LEAN_PATH="$W/olean:$I/reference/lean/E3:$I/reference/lean/E3-shelf:$W"
run() { flock -w 180 "$LOCK" bash -c 'ulimit -v 8388608; timeout 150s "$@"' bash "$LEAN" -j1 -s65536 "$@"; }
for m in Value Program Price Run Total Width Allowance Refused Admission Rules Names/Named Decode Programs/Loop Programs/Edges; do
 run -o "olean/LoomE3/$m.olean" "$I/reference/lean/E3/LoomE3/$m.lean"
done
for m in Walk/ShortestShelf Code/Program; do
 run -o "olean/Shelf/$m.olean" "$I/reference/lean/E3-shelf/Shelf/$m.lean"
done
cp "$D"/program09/proofs/*.lean "$D"/program13/proofs/*.lean .
cp "$D/program09/graph09.json" "$D/program13/graph13.json" .
for m in Common646 Loop650 WalkTariff650 Scalar650 Vertex650 Signed650 Arrays650 WalkLoop650 BoundedWalk650 Graph650 Dispatch650 NoPath650 EdgePred650 EdgeForward650 EdgeFinite650 NoPathAllowance650 Endpoint650 NegHelpers650 Negative650 NegativeAllowance650 FinitePrefix650 FiniteTail650 FiniteDirect650 Allowance09_650 Whole09_650 Exact646 ExactClose646 Exact09_650 Tariff646 Bit646 Vec646 Weight646 Pow646 Word646 WordScan646 WordProof646 PlainWord646 PlainPair646 PairLoop646 Blocks646 Plain646 Main646 Allowance13_646 Exact13_646; do
 echo "BUILD $m";run -o "olean/$m.olean" "$m.lean"
done
for m in Graph09_650 Graph13_646 PanelGrant650 ReaderReplay650 Checks13_646 RefinePanel650;do run "$m.lean";done
