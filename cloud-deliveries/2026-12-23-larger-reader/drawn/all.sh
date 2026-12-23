#!/bin/bash
# all.sh STARTS N OUTDIR [run.py options]: N slices, two at a time
f=$1; n=$2; o=$3; shift 3; mkdir -p $o
seq 0 $((n-1)) | xargs -P 2 -I{} sh -c "timeout 250 python3 run.py $f --slice {}/$n $* > $o/{}.json || echo slice {} failed"
python3 show.py $o/*.json
