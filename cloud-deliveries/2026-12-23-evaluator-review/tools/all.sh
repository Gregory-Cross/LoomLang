# all.sh TREE VER : kept test, set of edition 3 in four forms, suites on both images
S=SCRATCH; cd $S/tr/$1; v=$2
r=$S/im/$1-regular-$v/ref; p=$S/im/$1-probe-$v/ref; o=$S/log/all-$1-$v.txt; : > $o
sh=$(sha256sum $r | cut -c1-64); sp=$(sha256sum $p | cut -c1-64)
k=reference/ocaml/tests/kept.py; [ -f $k ] || k=$S/tr/t4/$k
run() { n=$1; shift; out=$("$@" 2>&1); c=$?; echo "$n | exit $c | $(printf '%s' "$out" | tail -1 | cut -c1-200)" >> $o; }
run kept python3 -I -B $k $r
for q in E3; do t=compiler/m2/editions/$q/tests/run.py; [ -f $t ] || continue
run "$q regular" python3 -I -B $t evaluator $r $sh; run "$q regular renamed" python3 -I -B $t evaluator $r $sh renamed
run "$q probe" python3 -I -B $t evaluator $p $sp --probe; run "$q probe renamed" python3 -I -B $t evaluator $p $sp --probe renamed; done
run "suites regular" python3 -B $S/ev/tools/suites.py . $r regular; run "suites probe" python3 -B $S/ev/tools/suites.py . $p probe
q=compiler/m2/editions/E4/tests/run.py; if [ -f $q ]; then for f in "" "--renamed"; do run "E4 regular $f" python3 -B $q --cmd "$r {key} {observer} program-stdin {bytes}" --set large $f; done; fi
