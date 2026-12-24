#!/bin/bash
# kept.sh TREE LOGS TEST... : kept tests that build images, unchanged, through the stand-ins of edition-four-final. S: scratch folder, with ev/evaluator
export LOOM_TREE=$S/$1 L=$S/$2; shift 2; mkdir -p $L; export LOOM_EVALUATOR=$S/ev/evaluator PYTHONUTF8=1
one(){ export LOOM_WORK=$(mktemp -d $S/work/XXXX); s=$(date +%s); python3 -B $S/stand/cloud-deliveries/2026-12-24-edition-four-final/set/linux/on_linux2.py $LOOM_TREE/compiler/m2/development/$1.py $LOOM_WORK/out > $L/$1.txt 2>&1; c=$?; echo "$1 exit $c $(( $(date +%s)-s ))s $(tail -1 $L/$1.txt | cut -c1-330)" | tee -a $L/ALL; rm -rf $LOOM_WORK; }
export -f one; printf '%s\n' "$@" | xargs -P 4 -I{} bash -c 'one {}'
