#!/bin/bash
# Usage: bash install-tools.sh NEW_EMPTY_WORKSHOP
set -eu
test "$#" -eq 1
here=$(cd -- "$(dirname -- "$0")" && pwd)
root=$(realpath -m -- "$1")
mkdir -p "$root"
test -z "$(ls -A "$root")" || { echo 'refuse nonempty workshop' >&2; exit 2; }
mkdir "$root"/{downloads,source,prefix}
prefix="$root/prefix"
cd "$root/downloads"
curl -fL --retry 2 --max-time 180 https://github.com/ocaml/ocaml/archive/4.14.1.tar.gz -o ocaml-4.14.1.tar.gz
curl -fL --retry 2 --max-time 180 https://gmplib.org/download/gmp/gmp-6.3.0.tar.xz -o gmp-6.3.0.tar.xz
curl -fL --retry 2 --max-time 180 https://github.com/ocaml/Zarith/archive/release-1.13.tar.gz -o zarith-1.13.tar.gz
curl -fL --retry 2 --max-time 180 https://ftp.gnu.org/gnu/m4/m4-1.4.19.tar.xz -o m4-1.4.19.tar.xz
sha256sum -c "$here/tools.sha256"
python -B - "$root" <<'PY'
import pathlib,sys,tarfile
root=pathlib.Path(sys.argv[1])
for f in sorted((root/'downloads').iterdir()):
    with tarfile.open(f) as tar: tar.extractall(root/'source', filter='data')
PY
(
flock -x 9
ulimit -v 1048576
cd "$root/source/ocaml-4.14.1"
python -B "$here/timed.py" 600 ./configure --prefix="$prefix"
python -B "$here/timed.py" 1800 make -j1 world.opt
python -B "$here/timed.py" 300 make install
export PATH="$prefix/bin:$PATH"
cd "$root/source/m4-1.4.19"
python -B "$here/timed.py" 600 ./configure --prefix="$prefix"
python -B "$here/timed.py" 600 make -j1
python -B "$here/timed.py" 180 make install
cd "$root/source/gmp-6.3.0"
python -B "$here/timed.py" 600 ./configure --prefix="$prefix" --disable-assembly
python -B "$here/timed.py" 1200 make -j1
python -B "$here/timed.py" 300 make install
cd "$root/source/Zarith-release-1.13"
export CPPFLAGS="-I$prefix/include" LDFLAGS="-L$prefix/lib -Wl,-rpath,$prefix/lib" LD_LIBRARY_PATH="$prefix/lib"
python -B "$here/timed.py" 120 ./configure -installdir "$prefix/lib/ocaml/zarith" -no-ocamlfind -gmp
python -B "$here/timed.py" 300 make -j1
python -B "$here/timed.py" 120 make install
ocamlopt -version
ocamlc -version
) 9>"$root/build.lock" > "$root/tools-build.log" 2>&1
