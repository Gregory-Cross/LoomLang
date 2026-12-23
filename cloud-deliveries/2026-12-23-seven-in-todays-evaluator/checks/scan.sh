#!/bin/bash
# scan.sh REPO OUT : written-order scan (scan2.ml) of both staged profiles with OCaml 5.5.2
set -e; R=$1; O=$2; S=$(dirname $(dirname $(realpath $0))); mkdir -p $O; B=$S/ocaml552/bin
for k in regular probe; do python3 -B - $R $O/$k $k <<'P'
import sys; from pathlib import Path
sys.dont_write_bytecode=True; sys.path.insert(0,sys.argv[1]+'/reference/ocaml'); import run
out=Path(sys.argv[2]); out.mkdir(parents=True); p=sys.argv[3]=='probe'
run.stage_sources(out,p,run.lock_entries(run.SOURCE_LOCK+run.SWITCH_LOCKS[sys.argv[3]],18))
P
cd $O/$k; $B/ocamlc -w -a -bin-annot -c $($B/ocamldep -sort *.ml *.mli); $B/ocaml -noinit -noprompt -I +compiler-libs ocamlcommon.cma $S/wb/reference/ocaml/tools/written-order/scan2.ml $O/$k.tsv nat json json_in probe_switch core resolved_graph arithmetic program admission driver; done
