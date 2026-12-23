#!/bin/bash
# steps.sh K : the tests that belong to step K, on the commit of step K alone
W=/tmp/claude-0/-home-user-LoomLang/66b0f133-09d8-5a37-8fd6-0cd8a62f5b54/scratchpad; k=$1; T=$W/s$k
export LOOM_TREE=$T LOOM_EVALUATOR=$W/ev/new/evaluator LOOM_WORK=$W/w/s$k; mkdir -p $LOOM_WORK/objects $LOOM_WORK/images; M=$T/compiler/m2; D=$M/development
r(){ n=$1; shift; s=$SECONDS; timeout 600 python3 -B "$@" > $W/log/s$k-$n 2>&1; echo "step $k $n exit $? $((SECONDS-s))s: $(grep -v '^$' $W/log/s$k-$n | tail -1 | cut -c1-150)"; }
for t in stream_compare_test choice_shapes call_shapes rule_shapes arm_shapes; do r $t $D/$t.py; done; r plan-trees $D/plan_runs.py trees; r plan-kept $D/plan_runs.py kept
for t in $M/integration/p2_*_test.py; do r $(basename $t .py) $t; done
for t in a4_compared a4_ends a4_set profile_names a1_deep a1_frames; do [ -f $D/$t.py ] && r $t $W/tools/checks/on_linux.py $D/$t.py $LOOM_WORK/$t; done
