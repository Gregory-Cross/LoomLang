#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
work="$PWD"; root=$(cd ../.. && pwd); prefix="$root/loom-workshop-r5/prefix"
tag="$1"; profile="$2";stage="$work/$tag-$profile-stage";out="$work/$tag-$profile"
test ! -e "$out";mkdir "$out";cp "$stage"/*.ml "$stage"/*.mli "$out/"
cp "$root/workshop-base3332/compat.ml" "$out/"
export PATH="$prefix/bin:$PATH";cd "$out";ulimit -v 1048576
opt="$prefix/bin/ocamlopt";export opt
"$opt" -config > ocaml-config.txt
lock="$root/loom-workshop-r5/build.lock"
flock "$lock" "$opt" -c compat.ml
for m in nat json json_in probe_switch core resolved_graph arithmetic program admission driver; do
 echo "$tag $profile $m"
 flock "$lock" bash -c 'set -e; m=$1; if [[ -f "$m.mli" ]]; then timeout 12 "$opt" -open Compat -c "$m.mli"; fi; timeout 20 "$opt" -open Compat -c "$m.ml"' _ "$m"
 sleep .015
done
flock "$lock" timeout 12 "$opt" -o evaluator compat.cmx nat.cmx json.cmx json_in.cmx probe_switch.cmx core.cmx resolved_graph.cmx arithmetic.cmx program.cmx admission.cmx driver.cmx
sha256sum evaluator
