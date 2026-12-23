#!/bin/bash
# steps.sh TREE WORK: the quick tests of comparer, gate and compiler after each step alone, on the commits of TREE
T=$1; W=$2; mkdir -p $W
one(){ k=$1; T=$2; W=$3; c=$(git -C $T rev-list --reverse 1c991f7bdef09df5be6f1f88a443ec2d409f3684..HEAD | sed -n ${k}p); git clone -q $T $W/s$k; git -C $W/s$k checkout -q $c; M=$W/s$k/compiler/m2; D=$M/development; export LOOM_TREE=$W/s$k LOOM_WORK=$W/w$k; mkdir -p $LOOM_WORK
 r(){ n=$1; shift; timeout 100 python3 -B "$@" > $W/log-$k-$n 2>&1; echo "step $k $n exit $?: $(grep -v '^$' $W/log-$k-$n | tail -1 | cut -c1-110)"; }
 for t in stream_compare_test choice_shapes call_shapes rule_shapes arm_shapes; do r $t $D/$t.py; done; r plan_runs-trees $D/plan_runs.py trees; r plan_runs-kept $D/plan_runs.py kept
 for t in $M/integration/p2_*_test.py; do r $(basename $t .py) $t; done
 for t in a4_compared a4_ends profile_names; do [ -f $D/$t.py ] && [ $k -gt 1 ] && r $t $BOTH/on_linux.py $D/$t.py $LOOM_WORK/$t; done; }
export -f one; for k in 1 2 3 4 5; do echo $k; done | xargs -P 4 -I{} bash -c "one {} $T $W"
