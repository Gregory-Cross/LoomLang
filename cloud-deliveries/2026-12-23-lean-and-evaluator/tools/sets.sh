# sets.sh S TREE IMAGES : one line for each test of the package, on Linux images
S=$1; T=$S/tr/$2; r=$S/im/$3-regular/ref; p=$S/im/$3-probe/ref; cd $T; sr=$(sha256sum $r | cut -c1-64); sp=$(sha256sum $p | cut -c1-64); e3=compiler/m2/editions/E3/tests/run.py; e4=compiler/m2/editions/E4/tests/run.py; export PYTHONUTF8=1
run() { n=$1; shift; o=$("$@" 2>&1); c=$?; echo "x | $n | exit $c | $(printf '%s' "$o" | grep -v '^$' | tail -1 | cut -c1-170)"; }
{ [ -f reference/ocaml/tests/kept.py ] && run "kept" python3 -I -B reference/ocaml/tests/kept.py $r
run "edition 3" python3 -I -B $e3 evaluator $r $sr; run "edition 3 renamed" python3 -I -B $e3 evaluator $r $sr renamed; run "edition 3 probe" python3 -I -B $e3 evaluator $p $sp --probe; run "edition 3 probe renamed" python3 -I -B $e3 evaluator $p $sp --probe renamed
run "13 suites regular" python3 -B $S/pkg/tools/suites.py . $r regular; run "13 suites probe" python3 -B $S/pkg/tools/suites.py . $p probe
[ -f $e4 ] && { run "edition 4" python3 -B $e4 --set large --cmd "$r {key} {observer} program-stdin {bytes}"; run "edition 4 renamed" python3 -B $e4 --set large --renamed --cmd "$r {key} {observer} program-stdin {bytes}"; run "edition 4 probe" python3 -B $e4 --set large --cmd "$p {key} {observer} program-stdin {bytes}"; }
} | sed "s/^x |/$3 |/" > $S/log/sets-$3.txt
