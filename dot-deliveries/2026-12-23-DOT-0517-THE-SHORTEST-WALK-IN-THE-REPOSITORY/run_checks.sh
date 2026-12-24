#!/usr/bin/env bash
set -u
export LEAN_NUM_THREADS=1
ulimit -v 4194304
export LEAN_PATH="$PWD/olean"
export PATH="$LEAN_BIN:$PATH"
echo "$LABEL Lean version:"
lean --version
for p in quotes pins; do
  timeout 20 python -B checks/$p.py >"$LOGDIR/$LABEL-$p.log" 2>&1
  echo "$p exit $?"
done
# These inputs lack descriptor.json and PROGRAM-INPUT.md; faults.py requires them.
# No attempt to copy or infer absent source. Record exact path inventory.
test -f ../../../compiler/m2/editions/E3/descriptor.json; echo "descriptor exists (0 yes): $?"
test -f ../../../reference/ocaml/PROGRAM-INPUT.md; echo "PROGRAM-INPUT exists (0 yes): $?"
cat >run-local.sh <<'WRAP'
#!/usr/bin/env bash
exec lean -j1 -s131072 --run Main.lean "$@"
WRAP
chmod +x run-local.sh
timeout 180 python -B checks/compare.py --lean "$PWD/run-local.sh" >"$LOGDIR/$LABEL-compare.private.log" 2>&1
echo "compare exit $?"
# Kernel replay every module; original script would do this after native build.
modules="$(find LoomE3 -type f -name '*.lean' | sed 's/\.lean$//;s|/|.|g' | sort)"
timeout 180 taskset -c "$(python -B -c 'import os;print(min(os.sched_getaffinity(0)))')" leanchecker $modules >"$LOGDIR/$LABEL-kernel.log" 2>&1
echo "kernel exit $?"
