# kept.sh TREE OUT TEST... : kept tests that build images, on Linux through the stand-in of the delivery (set/linux)
T=$1; O=$2; shift 2; mkdir -p $O; export LOOM_TREE=$T LOOM_EVALUATOR=$S/ev-fin/evaluator PYTHONDONTWRITEBYTECODE=1
one(){ export LOOM_WORK=$O/w-$1; mkdir -p $LOOM_WORK; a=$(date +%s); timeout 900 python3 -B $S/me/linux/on_linux2.py $T/compiler/m2/development/$1.py $O/$1 > $O/$1.txt 2>&1; echo "$1 exit $? $(( $(date +%s)-a ))s $(tail -1 $O/$1.txt | cut -c1-260)" >> $O/ALL.txt; rm -rf $LOOM_WORK; }
export -f one; export O T S; printf '%s\n' "$@" | xargs -P 2 -I{} bash -c 'one {}'
