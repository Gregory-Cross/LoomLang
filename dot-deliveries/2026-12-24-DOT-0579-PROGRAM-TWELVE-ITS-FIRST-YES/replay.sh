#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
for m in EisenLower EisenValue EisenClaim EisenDiv ShiftShape EisenRun RawEisen MathGauss Shift EisenTheorem FaultsMath; do
 ../q0579/lean.sh -o "olean/Shelf/Poly/$m.olean" "work/Shelf/Poly/$m.lean" > "recheck-$m.log" 2>&1
done
../q0579/lean.sh "work/Shelf/Poly/Audit0579.lean" > "audit-final.log" 2>&1
