#!/bin/bash
set -e
for ((i=0;i<2289;i+=80)); do
  last=$((i+80)); ((last>2289)) && last=2289
  flock -w 500 ../loom-workshop-r5/build.lock bash -c "ulimit -v 4194304; timeout 90 python -B -u delivery/run.py ref $i $last"
done
