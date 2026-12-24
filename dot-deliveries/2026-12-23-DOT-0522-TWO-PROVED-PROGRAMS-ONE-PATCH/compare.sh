#!/bin/bash
set -u
root="$PWD"
src="$root/q0522/work/$1/reference/lean/E3"
export LEAN_PATH="$root/q0522/work/olean" LEAN_NUM_THREADS=1 PATH="$root/q0327/toolchain/lean-4.34.0-linux/bin:$PATH"
cd "$src"
cat >run-local.sh <<'WRAP'
#!/bin/bash
exec lean -j1 -s131072 --run Main.lean "$@"
WRAP
chmod +x run-local.sh
flock "$root/loom-workshop-r5/build.lock" bash -c 'ulimit -v 8388608; timeout 180 python -B checks/compare.py --lean "$PWD/run-local.sh"' >"$root/q0522/work/$1-compare.private.log" 2>&1
echo "compare exit $?"
grep -E 'expected answers:|rows, ends|files cut|UTF-8' "$root/q0522/work/$1-compare.private.log"|cut -c1-200|head -20
rm run-local.sh
