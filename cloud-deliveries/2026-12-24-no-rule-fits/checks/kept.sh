# kept.sh TREE OUT JOBS TEST... : kept tests that build images, unchanged, through the Linux stand-in on_linux2.py
T=$1; O=$2; J=$3; shift 3; mkdir -p $O; export LOOM_TREE=$T LOOM_EVALUATOR=${LOOM_EVALUATOR:-$S/ev/evaluator} PYTHONDONTWRITEBYTECODE=1
one(){ export LOOM_WORK=$O/w-$1; mkdir -p $LOOM_WORK; a=$(date +%s); rm -rf $O/$1; timeout 1500 python3 -B $S/me/linux/on_linux2.py $T/compiler/m2/development/$1.py $O/$1 > $O/$1.txt 2>&1; echo "$1 exit $? $(( $(date +%s)-a ))s $(tail -1 $O/$1.txt | cut -c1-400)" >> $O/ALL.txt; rm -rf $LOOM_WORK $O/$1/build* ; }
export -f one; export O T S; printf '%s\n' "$@" | xargs -P $J -I{} bash -c 'one {}'
