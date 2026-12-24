#!/bin/bash
for w in prior meeting; do
 if [ "$w" = prior ]; then n=19; else n=9; fi
 for i in $(seq 0 "$n"); do
 flock -w 90 loom-workshop-r5/build.lock bash -c 'ulimit -v 4194304; timeout 60 python -B q0578/delivery/faults.py q0578 "$@"' _ "$w" "$i" >>q0578/fault-$w.jsonl 2>>q0578/fault-$w.err
 echo "$w $i $?" >>q0578/fault.status
 done
done
