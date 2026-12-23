#!/bin/bash
# All evaluator runs of this review, one at a time. usage: run_all.sh EVALUATOR START_FOLDER > run_all.log
E=$1; D=$2; H=$(dirname "$0"); ulimit -v 4000000
r(){ python3 -I "$H/run_records.py" "$E" "$D/start-$1.json" "${@:2}"; }
while read n w c; do
  for o in ordinary linked-exact; do r $n $w $c observer=$o; done
  r $n $((w-1)) $c; r $n $w $((c-1))
done <<'T'
1 1681 163
2 16482 1394
3 124540 9686
4 759904 56011
T
r 1 - -; r 1 100000 -; r 1 - 100000
r 2 16482 1394 plant=dropjump
r 1 100000 10000 input=0
r 1 100000 10000 'input=["tuple",[]]'
r 1 100000 10000 'input=["case","option",2,0,"empty"]'
r 5 4296625 304611
r 5 4296625 304611 observer=linked-exact
r 6 23212037 1594927 seconds=1500
