# Eight planted faults in copies of the reference evaluator. cases.py must differ on each. usage: sh plants.sh WORKDIR OCAMLBIN
here=$(cd "$(dirname "$0")" && pwd); repo=$(cd "$here/../../.." && pwd); PATH=$2:$PATH; export PATH
try() { n=$1; python3 -B "$here/../reference-build/build_linux.py" "$repo" "$W/$n" --plant "$2" "$3" >/dev/null || { echo "$n NOT BUILT"; return; }
  echo "== $n"; python3 -B "$here/cases.py" "$W/$n/evaluator" | grep -v 'ok$' | cut -c1-110; }
W=$1; mkdir -p "$W"
try empty-child-unchecked '| _ -> Some (obj ["payload_depth", i (depth + 1); "reason", str "non-empty-payload"])' '| _ -> None'
try failure-reversed 'raise (Failed (target, references))' 'raise (Failed (target, List.rev references))'
try b14-sees-all-bodies 'if unconditional d rule then [rule] else' 'if false && unconditional d rule then [rule] else'
try jump-skips-head-zero 'attempt 0 [] rules' 'attempt 0 [] (if String.equal target env.d.name then List.tl rules else rules)'
try variable-paid-by-the-call '("argument_paid_event", paid_json (paid_of argument))' '("argument_paid_event", paid_json paid)'
try tag-ignored 'Case_node tag when tag.token = expected.token' 'Case_node tag when tag.token = expected.token || true'
try unreached-not-said '| Ruled _ -> selection visit ["phase", str "WorkCheck"; "selection", str "unreached"]' '| Ruled _ -> ()'
try activation-of-the-new-turn '("argument_paid_event", paid_json (paid_of argument))' '("argument_paid_event", paid_json {(paid_of argument) with p_activation = fresh - 1})'
