#!/usr/bin/env bash
set -u
root="$(pwd)"
tool="$root/q0327/toolchain/lean-4.34.0-linux/bin/lean"
dest="$root/q0722/delivery"
lock="$root/loom-workshop-r5/build.lock"
mkdir -p "$dest/logs"
"$tool" --version > "$dest/VERSION.txt"
for family in graph refutation; do
  for n in 4 8 12; do
    for mode in list-default bits-default bits-kernel bits-split bits-split-kernel; do
      id="$family-$n-$mode"
      # One process under flock, not parallel. Capture process elapsed and rusage.
      ( flock -w 120 9 || exit 125
        ulimit -v 4194304
        ulimit -t 60
        python -B - "$tool" "$dest/lean/$id.lean" <<'PY'
import subprocess,sys,time,resource
t=time.monotonic()
try:
  p=subprocess.run([sys.argv[1],'-j1',sys.argv[2]],timeout=60)
  code=p.returncode
except subprocess.TimeoutExpired:
  code=124
print('MEASUREMENT elapsed_s=%.6f peak_KiB=%s exit=%s'%(time.monotonic()-t,resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss,code))
sys.exit(code)
PY
      ) 9>"$lock" > "$dest/logs/$id.log" 2>&1
      code=$?
      printf '%s\t%s\n' "$id" "$code" >> "$dest/STATUS.tsv"
      if [[ "$code" == 124 || "$code" == 125 || "$code" == 137 ]]; then exit "$code"; fi
    done
  done
done
