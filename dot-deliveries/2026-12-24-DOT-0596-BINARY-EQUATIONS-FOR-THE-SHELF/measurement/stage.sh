#!/bin/bash
set -euo pipefail
q="$(realpath "$(dirname "$0")/..")"
work="$1"
mkdir -p "$work/stage/reference"
cp -a "$q/inputs/reference/ocaml" "$work/stage/reference/"
for f in "$q"/inputs/cloud-deliveries/*last-lines-four/series/*.patch; do
 python -B - "$f" <<'PY' > "$work/ocaml.patch"
import sys
b=open(sys.argv[1],'rb').read()
for a in b.split(b'diff --git ')[1:]:
 if a.startswith(b'a/reference/ocaml/'):sys.stdout.buffer.write(b'diff --git '+a)
PY
 if test -s "$work/ocaml.patch"; then ( cd "$work/stage"; patch --batch --fuzz=0 -p1 < "$work/ocaml.patch" ); fi
done
export PATH="$q/../loom-workshop-r5/prefix/bin:$PATH"
# Quickstart itself sets 1 GiB and 64 MB output file limits.
flock -w 180 "$q/../loom-workshop-r5/build.lock" bash -c 'ulimit -v 4194304; timeout 120s python -B "$1/stage/reference/ocaml/linux-quickstart.py" "$1/eval4" build' _ "$work"
(cd "$work/eval4"; sha256sum *.ml *.mli evaluator) > "$q/measurement/BUILD-SOURCES.sha256"
