set -e
# program.ml was changed in this copy of the build folder: compile it and what comes after it, link all
ocamlopt -version >/dev/null
FLAGS="-open Compat"
ocamlopt $FLAGS -c program.ml
for m in admission driver; do ocamlopt $FLAGS -c $m.ml; done
ocamlopt $FLAGS -o evaluator compat.cmx nat.cmx json.cmx json_in.cmx probe_switch.cmx core.cmx resolved_graph.cmx arithmetic.cmx program.cmx admission.cmx driver.cmx
