# groups.sh TREE EVALUATOR-FOLDER WORK GROUP... : the kept tests that run on Linux, after all.sh of the reader of edition 4, with a4_page and a1_hand added
T=$1; EV=$2; W=$3; shift 3; HERE="$(cd "$(dirname "$0")" && pwd)"; mkdir -p $W; D=compiler/m2/development; I=compiler/m2/integration; E4=compiler/m2/editions/E4/tests; E3=compiler/m2/editions/E3/tests/run.py
export LOOM_TREE=$T LOOM_EVALUATOR=$EV/evaluator PYTHONDONTWRITEBYTECODE=1; Q=$(sha256sum $EV/evaluator | cut -d' ' -f1)
r() { n=$1; shift; for x in "$@"; do case $x in compiler/*.py|$T/compiler/*.py|examples/*.py) [ -f $T/${x#$T/} ] || { echo "$n not there"; return; };; esac; done; s=$SECONDS; (cd $T; "$@") > $W/$n.txt 2>&1; echo "$n exit $? $((SECONDS-s))s $(tail -1 $W/$n.txt | cut -c1-260)"; }
l() { for t in "$@"; do export LOOM_WORK=$W/cc-$t; mkdir -p $LOOM_WORK; rm -rf $W/dir-$t; r $t python3 -B $HERE/on_linux2.py $T/$D/$t.py $W/dir-$t; rm -rf $LOOM_WORK; done; }
g() { case $1 in
short) for t in stream_compare_test long_rows_test broken_off_test choice_shapes a4_descriptor a4_page arm_shapes call_shapes export_shapes rule_shapes form_values; do r $t python3 -B $D/$t.py; done; r plan-trees python3 -B $D/plan_runs.py trees; r plan-kept python3 -B $D/plan_runs.py kept ;;
gate) for t in p2_e4 p2_gate p2_receive p2_receive_e3 p2_runs p2_verify; do r $t python3 -B $I/${t}_test.py; done ;;
sets) r set-check python3 -B $E4/run.py --check; r run_test python3 -B $E4/run_test.py
   for o in "" --renamed; do r set$o python3 -B $E4/run.py --set large $o --cmd "$EV/evaluator {key} {observer} program-stdin {bytes}"; done
   r e3-plain python3 -I -B $E3 evaluator $EV/evaluator $Q; r e3-renamed python3 -I -B $E3 evaluator $EV/evaluator $Q renamed; r e3-check python3 -I -B $E3 check; r limit python3 -B $D/a4_limit.py $EV $W/limit
   r examples python3 -B examples/run.py all --evaluator $EV/evaluator ;;
*) l $1 ;;
esac; }
for G in "$@"; do g $G; done
