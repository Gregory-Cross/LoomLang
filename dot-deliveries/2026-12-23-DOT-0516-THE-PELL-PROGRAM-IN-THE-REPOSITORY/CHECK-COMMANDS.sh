#!/bin/bash
# Run with cwd repository scratch parent; no raw record output published.
set -u
here="$(cd "$(dirname "$0")" && pwd)"
src="$here/repo/reference/lean/E3"
if [ "$1" = BEFORE ]; then src="$here/../inputs/reference/lean/E3"; fi
tool="$(cd "$here/../../q0327/toolchain/lean-4.34.0-linux/bin" && pwd)"
export LEAN_PATH="$here/olean" LEAN_NUM_THREADS=1
cd "$src"
for check in quotes pins; do
 python -B checks/"$check".py >"$here/$1-$check.private.log" 2>&1
 echo "$check exit $?"
 tail -n 1 "$here/$1-$check.private.log"
done
# Stock Audit reads missing shelf 09. Run unchanged baseline audit; report only safe aggregate, not values.
timeout 120s "$tool/lean" -j1 -s131072 checks/Audit.lean >"$here/$1-audit.private.log" 2>&1
echo "Audit.lean exit $?"
grep -E 'axioms:|programs:|shelf:|error:' "$here/$1-audit.private.log"|cut -c1-200|head -20
# Compare stored fixture answers with Main interpreted, not native.
timeout 180s python -B checks/compare.py --lean "$here/lean-main" >"$here/$1-compare.private.log" 2>&1
echo "compare.py exit $?"
grep -E 'expected answers:|rows, ends|files cut|UTF-8' "$here/$1-compare.private.log"|cut -c1-200|head -20
