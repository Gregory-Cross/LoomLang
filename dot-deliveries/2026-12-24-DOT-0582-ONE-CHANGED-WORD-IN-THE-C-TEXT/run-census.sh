#!/bin/bash
for n in 3-A 3-C 3-D 3-E 4-A 4-B 4-C 4-D 4-E; do
 flock -w 90 loom-workshop-r5/build.lock bash -c 'ulimit -v 4194304; timeout 180 python -B q0582/delivery/census.py q0582 "$1"' _ "$n" >"q0582/census-$n.json" 2>"q0582/census-$n.err"
 echo "$n $?" >>q0582/census.status
done
