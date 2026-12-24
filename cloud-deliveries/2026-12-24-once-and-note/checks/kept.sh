# kept.sh TREE TEST... : each kept test with images, unchanged, through the stand-ins of edition-four-final
export LOOM_TREE=$S/$1 L=$S/logs/$1; shift; mkdir -p $L; export LOOM_EVALUATOR=$S/ev/evaluator PYTHONUTF8=1
one(){ export LOOM_WORK=$(mktemp -d $S/work/XXXX); s=$(date +%s); python3 -B $S/in/cloud-deliveries/2026-12-24-edition-four-final/set/linux/on_linux2.py $LOOM_TREE/compiler/m2/development/$1.py $LOOM_WORK/out > $L/$1.txt 2>&1; c=$?; echo "$1 exit $c $(( $(date +%s)-s ))s $(tail -1 $L/$1.txt | cut -c1-260)" | tee -a $L/ALL; }
export -f one; printf '%s\n' "$@" | xargs -P ${P:-3} -I{} bash -c 'one {}'
