#!/bin/bash
set -euo pipefail
q="$(realpath "$(dirname "$0")/..")"; w="$1"
mkdir -p "$w/stage/reference";cp -a "$q/inputs/reference/ocaml" "$w/stage/reference/";cp -a "$q/inputs/compiler" "$w/stage/"
for f in "$q"/inputs/cloud-deliveries/*last-lines-four/series/*.patch; do
 python -B - "$f" <<'PY' > "$w/scoped.patch"
import sys
for a in open(sys.argv[1],'rb').read().split(b'diff --git ')[1:]:
 if a.startswith(b'a/reference/ocaml/') or a.startswith(b'a/compiler/'):
  if b'GIT binary patch' in a or b'Binary files ' in a:continue
  # exact compiler source/runtime, engineering pages only where staged; do not consume test record fixtures
  if a.startswith(b'a/compiler/m2/editions/') or a.startswith(b'a/compiler/m2/machine/') or a.startswith(b'a/compiler/m2/runtime/') or a.startswith(b'a/reference/ocaml/') or a.startswith(b'a/compiler/m2/integration/'):
   sys.stdout.buffer.write(b'diff --git '+a)
PY
 if test -s "$w/scoped.patch"; then (cd "$w/stage";patch --batch --fuzz=0 -p1 < "$w/scoped.patch");fi
done
export PATH="$q/../loom-workshop-r5/prefix/bin:$PATH"
flock -w180 "$q/../loom-workshop-r5/build.lock" bash -c 'ulimit -v 4194304; timeout 120 python -B "$1/stage/reference/ocaml/linux-quickstart.py" "$1/eval4" build' _ "$w"
(cd "$w/eval4";sha256sum *.ml *.mli evaluator)
