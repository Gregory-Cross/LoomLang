#!/bin/bash
set -e
for rg in '0 20' '2000 2016' '20 2000' '2016 2289'; do
  read -r lo hi <<< "$rg"
  for ((i=lo;i<hi;i+=4)); do
    last=$((i+4)); ((last>hi)) && last=$hi
    flock -w 500 ../loom-workshop-r5/build.lock bash -c "ulimit -v 4194304; timeout 60 python -B -u delivery/run.py native $i $last"
  done
done
