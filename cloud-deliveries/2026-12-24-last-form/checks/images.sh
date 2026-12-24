#!/bin/bash
# t.sh TREE LOGDIR TEST... : each kept test with images, through the stand-ins, two at a time
S=/tmp/claude-0/-home-user-LoomLang/2bb785c5-dab9-5a09-b573-1032e8ad5fd1/scratchpad
export S LOOM_TREE=$1 L=$2; shift 2; mkdir -p $L
export LOOM_EVALUATOR=$S/${EV:-ev}/evaluator PYTHONUTF8=1
one(){ export LOOM_WORK=$(mktemp -d $S/work/XXXX); s=$(date +%s); python3 -B $S/cloud-deliveries/2026-12-24-edition-four-final/set/linux/on_linux2.py $LOOM_TREE/compiler/m2/development/$1.py $LOOM_WORK/out > $L/$1.txt 2>&1; c=$?; echo "$1 exit $c $(( $(date +%s)-s ))s $(tail -1 $L/$1.txt | cut -c1-330)" | tee -a $L/ALL; rm -rf $LOOM_WORK; }
export -f one; printf '%s\n' "$@" | xargs -P ${P:-2} -I{} bash -c 'one {}'
