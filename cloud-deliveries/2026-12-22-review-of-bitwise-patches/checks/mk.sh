#!/bin/bash
# mk.sh BUILD PROGRAM.ML OUT : a build like BUILD with another program.ml (text of the repository; probe-only parts stay in comments as staged)
set -e; mkdir -p $3; cp $1/*.ml $1/*.mli $1/*.cm* $1/*.o $3/; cp $2 $3/program.ml; cd $3
for m in program admission driver; do [ -f $m.mli ] && [ $m != program ] && ocamlopt -open Compat -w -a -c $m.mli; ocamlopt -open Compat -w -a -c $m.ml; done
ocamlopt -o ref compat.cmx nat.cmx json.cmx json_in.cmx probe_switch.cmx core.cmx resolved_graph.cmx arithmetic.cmx program.cmx admission.cmx driver.cmx
