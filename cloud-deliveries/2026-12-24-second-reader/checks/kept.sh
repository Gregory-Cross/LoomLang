# kept.sh TREE OUT JOBS "TEST args"... : kept tests that build images, unchanged, through the Linux stand-in on_linux2.py
S=${S:?a work folder with linux/, ev/ and the trees}
T=$1; O=$2; J=$3; shift 3; mkdir -p $O; export S T O LOOM_TREE=$T LOOM_EVALUATOR=$S/ev/evaluator PYTHONDONTWRITEBYTECODE=1
one(){ set -- $1; n=$(echo "$*" | tr ' /' '__'); export LOOM_WORK=$O/w-$n; mkdir -p $LOOM_WORK; a=$(date +%s); t=$1; shift; rm -rf $O/$n; timeout 560 python3 -B $S/linux/on_linux2.py $T/compiler/m2/development/$t.py $O/$n "$@" > $O/$n.txt 2>&1; echo "$n exit $? $(( $(date +%s)-a ))s $(tail -1 $O/$n.txt | cut -c1-300)" >> $O/ALL.txt; rm -rf $LOOM_WORK $O/$n; }
export -f one; printf '%s\n' "$@" | xargs -d '\n' -P $J -I{} bash -c 'one "{}"'
