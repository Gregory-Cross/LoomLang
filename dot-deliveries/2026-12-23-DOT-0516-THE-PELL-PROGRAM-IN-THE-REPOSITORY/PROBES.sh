#!/bin/bash
# Only aggregate probe outcomes are written to public log.
set -u
here="$(cd "$(dirname "$0")" && pwd)"; root="$(cd "$here/../.." && pwd)"
src="$here/repo/reference/lean/E3"; tool="$root/q0327/toolchain/lean-4.34.0-linux/bin"
export LEAN_PATH="$here/olean" LEAN_NUM_THREADS=1 PATH="$tool:$PATH"
lock="$root/loom-workshop-r5/build.lock"
cd "$src"
for test in shelf-good shelf-plant sites; do
 case "$test" in
 shelf-good) args=(--run checks/PellShelf.lean ../../../examples/10-pell-least-solution/program.json);;
 shelf-plant) args=(--run checks/PellShelf.lean "$here/plant-program.json");;
 sites) args=(--run checks/PellSites.lean);;
 esac
 flock "$lock" timeout 120s "$tool/lean" -j1 -s131072 "${args[@]}" >"$here/$test.private.log" 2>&1
 echo "$test exit $?"
 sed "s|$root|<scratch>|g" "$here/$test.private.log"|head -20
done
# Re-check actual .olean modules via the official Lean checker, no stock script weakening.
mapfile -t modules < <(find LoomE3 -name '*.lean' -type f | sort|sed 's|/|.|g;s/\.lean$//')
flock "$lock" timeout 180s "$tool/leanchecker" "${modules[@]}" >"$here/kernel-again.private.log" 2>&1
echo "leanchecker ${#modules[@]} module files exit $?"
sed "s|$root|<scratch>|g" "$here/kernel-again.private.log"|tail -20
