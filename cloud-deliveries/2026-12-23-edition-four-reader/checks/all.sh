# all.sh TREE EVALUATOR-FOLDER WORK GROUP : the kept tests of editions 1 to 4 that run on Linux, in four groups that don't depend on each other
T=$1; EV=$2; W=$3; G=$4; HERE="$(cd "$(dirname "$0")" && pwd)"; mkdir -p $W; D=compiler/m2/development; I=compiler/m2/integration; E4=compiler/m2/editions/E4/tests; E3=compiler/m2/editions/E3/tests/run.py
export LOOM_TREE=$T LOOM_EVALUATOR=$EV/evaluator LOOM_WORK=$W/cc-$G PYTHONDONTWRITEBYTECODE=1; mkdir -p $LOOM_WORK
r() { n=$1; shift; s=$SECONDS; (cd $T; "$@") > $W/$n.txt 2>&1; echo "$n exit $? $((SECONDS-s))s $(tail -1 $W/$n.txt | cut -c1-260)"; }
l() { for t in "$@"; do r $t python3 -B $HERE/on_linux2.py $T/$D/$t.py $W/dir-$t; done; }
Q=$(sha256sum $EV/evaluator | cut -d' ' -f1)
case $G in
1) for t in stream_compare_test long_rows_test broken_off_test choice_shapes a4_descriptor arm_shapes call_shapes export_shapes rule_shapes form_values; do r $t python3 -B $D/$t.py; done; r plan-trees python3 -B $D/plan_runs.py trees; r plan-kept python3 -B $D/plan_runs.py kept
   for t in p2_e4 p2_gate p2_receive p2_receive_e3 p2_runs p2_verify; do r $t python3 -B $I/${t}_test.py; done
   r set-plain python3 -B $E4/run.py --set large --cmd "$EV/evaluator {key} {observer} program-stdin {bytes}"; r set-renamed python3 -B $E4/run.py --set large --renamed --cmd "$EV/evaluator {key} {observer} program-stdin {bytes}"
   r e3-plain python3 -I -B $E3 evaluator $EV/evaluator $Q; r e3-renamed python3 -I -B $E3 evaluator $EV/evaluator $Q renamed; r e3-check python3 -I -B $E3 check
   r limit python3 -B $D/a4_limit.py $EV $W/limit; r run_test python3 -B $E4/run_test.py; l a1_deep a1_frames a1_log e3_shared ;;
2) l a1_analysis a4_set a4_ends e3_offer;;
3) l e3_stops a1_case a1_order;;
4) l a4_compared a1_compared a1_kinds a1_form profile_names a1_offer runtime_finds;;
5) l a1_rules;;
6) l a1_jumps;;
esac
