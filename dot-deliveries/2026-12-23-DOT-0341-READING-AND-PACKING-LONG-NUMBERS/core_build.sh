#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"; work="$PWD";root=$(cd ../.. && pwd)
tag="$1";prefix="$root/loom-workshop-r5/prefix";lock="$root/loom-workshop-r5/build.lock";out="$work/$tag-corebench"
mkdir "$out"; cp "$work/$tag-regular"/{compat,nat,json,probe_switch,core}.{cmx,cmi,o} "$out/"
cp "$work/corebench.ml" "$out/"
(cd "$out"; flock "$lock" bash -c 'ulimit -v 1048576; PATH="$1/bin:$PATH" "$1/bin/ocamlopt" -open Compat -o corebench unix.cmxa compat.cmx nat.cmx json.cmx probe_switch.cmx core.cmx corebench.ml' _ "$prefix")
sha256sum "$out/corebench"
