# steps.sh K: quick tests on the commit of step 7+K alone
S=$1; k=$2; T=$S/st$k; export LOOM_TREE=$T LOOM_EVALUATOR=$S/ev-$([ $k = 1 ] && echo old || echo new)/evaluator LOOM_WORK=$S/w$k; mkdir -p $LOOM_WORK/objects $LOOM_WORK/images; D=$T/compiler/m2/development; C=$S/in/cloud-deliveries/2026-12-23-review-of-compiled-seven/checks
r(){ n=$1; shift; timeout 110 python3 -B "$@" > $S/log/s$k-$n 2>&1; echo "step $((k+7)) $n exit $? $(grep -v '^$' $S/log/s$k-$n | tail -1 | cut -c1-130)"; }
r stream $D/stream_compare_test.py & r choice $D/choice_shapes.py & r trees $D/plan_runs.py trees & r kept $D/plan_runs.py kept & r names $C/on_linux.py $D/profile_names.py $LOOM_WORK/n & wait
for t in p2_e4 p2_gate p2_receive p2_receive_e3 p2_runs p2_verify; do r $t $T/compiler/m2/integration/${t}_test.py; done
r compared $C/on_linux.py $D/a4_compared.py $LOOM_WORK/c & r ends $C/on_linux.py $D/a4_ends.py $LOOM_WORK/e & wait; r set $C/on_linux.py $D/a4_set.py $LOOM_WORK/s
r desc $D/a4_descriptor.py
r whole $T/compiler/m2/editions/E4/tests/run.py --cmd "$LOOM_EVALUATOR {key} {observer} program-stdin {bytes}" --set large
