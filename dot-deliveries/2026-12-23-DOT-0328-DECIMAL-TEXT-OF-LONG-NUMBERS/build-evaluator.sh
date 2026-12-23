#!/usr/bin/env bash
# usage: build-evaluator.sh MODE PROFILE [METHOD]; scratch only.
set -euo pipefail
cd "$(dirname "$0")"
work="$PWD"; root=$(cd ../.. && pwd); prefix="$root/loom-workshop-r5/prefix"
mode="$1"; profile="$2"; method="${3:-original}"
stage="$work/$mode-$profile-stage"
out="$work/$mode-$profile-$method"
test ! -e "$out"; mkdir "$out"; cp "$stage"/*.ml "$stage"/*.mli "$out/"
cp "$root/workshop-base/compat.ml" "$out/"
if [[ $method != original ]]; then
    cp "$work/$method.ml" "$out/nat.ml"
fi
export PATH="$prefix/bin:$PATH"
cd "$out"
ulimit -v 1048576
opt="$prefix/bin/ocamlopt"
"$opt" -config > ocaml-config.txt
# Lock per module (compile+interface) and link.
lock="$root/loom-workshop-r5/build.lock"
export opt
flock "$lock" "$opt" -c compat.ml
for m in nat json json_in probe_switch core resolved_graph arithmetic program admission driver; do
    echo "compile $mode $profile $method $m"
    flock "$lock" bash -c 'set -e; m=$1; if [[ -f "$m.mli" ]]; then timeout 12 "$opt" -open Compat -c "$m.mli"; fi; timeout 20 "$opt" -open Compat -c "$m.ml"' _ "$m"
    sleep .02
done
flock "$lock" timeout 12 "$opt" -o evaluator compat.cmx nat.cmx json.cmx json_in.cmx probe_switch.cmx core.cmx resolved_graph.cmx arithmetic.cmx program.cmx admission.cmx driver.cmx
sha256sum evaluator
