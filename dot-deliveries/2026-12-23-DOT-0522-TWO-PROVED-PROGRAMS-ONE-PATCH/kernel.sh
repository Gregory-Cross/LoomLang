#!/bin/bash
set -u
root="$PWD"; src="$root/q0522/work/refactored/reference/lean/E3"
cd "$src"
export LEAN_PATH="$root/q0522/work/olean" LEAN_NUM_THREADS=1 PATH="$root/q0327/toolchain/lean-4.34.0-linux/bin:$PATH"
mapfile -t modules < <(find LoomE3 -name '*.lean' -type f | sort|sed 's|/|.|g;s/\.lean$//')
flock "$root/loom-workshop-r5/build.lock" bash -c 'ulimit -v 8388608; exec timeout 180 leanchecker "$@"' -- "${modules[@]}" >"$root/q0522/work/kernel.private.log" 2>&1
echo "leanchecker ${#modules[@]} files exit $?"
tail -10 "$root/q0522/work/kernel.private.log"|sed "s|$root|<scratch>|g"
