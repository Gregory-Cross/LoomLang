#!/bin/bash
# suite.sh TREE EVALUATOR WORK [NAME..]: the repository's tests that run on Linux, three at a time. BOTH: the checks folder of the review of the compiled seven (on_linux.py).
T=$1; export LOOM_TREE=$T LOOM_EVALUATOR=$2 LOOM_WORK=$3 PYTHONDONTWRITEBYTECODE=1; shift 3
D=$T/compiler/m2/development; mkdir -p $LOOM_WORK/logs $LOOM_WORK/objects $LOOM_WORK/images; cd $LOOM_WORK
run() { n=$1; shift; s=$(date +%s); timeout 600 python3 -B "$@" > logs/$n.txt 2>&1; c=$?; echo "$n exit $c, $(($(date +%s)-s)) s: $(grep -v '^$' logs/$n.txt | tail -1 | cut -c1-230)"; }
export -f run; L=$BOTH/on_linux.py
jobs() {
 for t in a1_order a1_form a1_log a1_kinds runtime_finds e3_offer e3_shared a1_analysis a1_rules a1_jumps a1_case a1_compared a4_compared profile_names; do echo "$t $L $D/$t.py $LOOM_WORK/$t"; done
 for k in 1 2 3; do echo "e3_stops-$k $L $D/e3_stops.py $LOOM_WORK/e3_stops-$k --part $k/3"; done
 for t in frozen examples kept random random-e4 trees texts; do echo "plan_runs-$t $D/plan_runs.py $t"; done
 for t in call_shapes arm_shapes export_shapes rule_shapes choice_shapes form_values stream_compare_test test_a1_import test_a1_recording a2_record; do echo "$t $D/$t.py"; done
 for t in p2_gate p2_receive p2_receive_e3 p2_verify p2_runs p2_e4; do [ -f $T/compiler/m2/integration/${t}_test.py ] && echo "$t $T/compiler/m2/integration/${t}_test.py"; done
 echo "resolution_capture $T/compiler/m2/machine/resolution_capture_test.py"; echo "compare_controls $T/compiler/m2/compare_controls.py"
}
if [ $# -gt 0 ]; then jobs | grep -E "^($(IFS='|'; echo "$*")) "; else jobs; fi | xargs -P 3 -L 1 bash -c 'run "$@"' _
