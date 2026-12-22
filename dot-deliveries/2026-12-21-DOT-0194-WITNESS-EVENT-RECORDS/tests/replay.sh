#!/bin/bash
# Run from the delivery directory. All use the per-card serial lock.
set -euo pipefail
sha256sum -c --quiet WRITER-FREEZE.sha256
sha256sum -c --quiet ERRATUM-FREEZE.sha256
mode=()
if [ "${1-}" = "--check" ]; then mode=(--check); fi
exec flock ../check.lock bash -c '
  set -euo pipefail
  ulimit -v 1048576
  b=$(awk "\$2==\"BASELINE.json\" {print \$1}" WRITER-FREEZE.sha256)
  w=$(awk "\$2==\"writer.py\" {print \$1}" WRITER-FREEZE.sha256)
  e=$(awk "\$2==\"ERRATUM-INDEX.json\" {print \$1}" ERRATUM-FREEZE.sha256)
  python -B tests/scope_audit.py "$@"
  python -B tests/mutation_audit.py --baseline-sha256 "$b" --writer-sha256 "$w" --erratum-sha256 "$e" "$@"
  python -B tests/seam_audit.py "$@"
' runner "${mode[@]}"
