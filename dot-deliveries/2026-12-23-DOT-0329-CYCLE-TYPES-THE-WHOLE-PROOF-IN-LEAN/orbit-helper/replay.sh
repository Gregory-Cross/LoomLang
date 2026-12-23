#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
for name in FindProps CycleData ModuloPeriod ShiftPeriod OrbitDef OrbitBasics OrbitTransfer OrbitReverse OrbitNodup OrbitMinimum OrbitRep OrbitValid OrbitDisjoint OrbitCover RepsDef LabelsMem RepsMem RepsNodup BlocksCover BlocksDisjoint BlocksNodup BlocksCount OrbitCountLawProof; do
  bash build.sh "$name" > "$name.replay.log" 2>&1
  printf '%s exit0\n' "$name"
  cat "$name.replay.log"
  if grep -q 'sorryAx\|error:' "$name.replay.log"; then exit 1; fi
done
