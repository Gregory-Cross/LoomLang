#!/bin/bash
set -euo pipefail
test "$#" -eq 1
here=$(cd -- "$(dirname -- "$0")" && pwd)
root=$(realpath "$1")
prefix="$root/prefix"
mkdir "$root/smoke"
cp "$here/z_smoke.ml" "$root/smoke/"
(
flock -x 9
ulimit -v 1048576
cd "$root/smoke"
export PATH="$prefix/bin:$PATH" LD_LIBRARY_PATH="$prefix/lib"
python -B "$here/timed.py" 30 ocamlopt -I "$prefix/lib/ocaml/zarith/zarith" zarith.cmxa z_smoke.ml -o z-smoke
python -B "$here/timed.py" 12 ./z-smoke
ocamlopt -version
m4 --version | head -1
grep '^#define __GNU_MP_VERSION' "$prefix/include/gmp.h"
ldd ./z-smoke | grep libgmp | sed "s|$prefix|<PREFIX>|g"
) 9>"$root/build.lock"
