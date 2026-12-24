# ev_faults.sh : three faults in the evaluator's sources, built without the digests, against the kept tests
S=$1; T=$S/fin; D=$T/compiler/m2/development
b(){ n=$1; f=$2; o=$3; w=$4; B=$S/evf-$n; rm -rf $B; cp -r $S/ev-fin $B; python3 - "$B/$f" "$o" "$w" <<'Q'
import sys; p,a,c=sys.argv[1:]; t=open(p,encoding="utf-8",newline="").read(); assert t.count(a)==1,t.count(a); open(p,"w",encoding="utf-8",newline="").write(t.replace(a,c))
Q
(cd $B && ocamlopt -open Compat -c program.ml && ocamlopt -open Compat -c driver.ml && ocamlopt -o evaluator $(python3 - $T <<'Q'
import runpy,sys; r=runpy.run_path(sys.argv[1]+"/reference/ocaml/run.py"); print("compat.cmx",*(m+".cmx" for m in r["MODULES"]))
Q
)) || echo "NOT BUILT $n"; }
b low program.ml "::(if Option.is_none zero_mark then" "::(if Option.is_some zero_mark then" & wait
:
(python3 -B $T/reference/ocaml/linux-quickstart.py $S/evf-low suites 2>&1 | grep -v PASS | tail -2 | cut -c1-200) & wait
