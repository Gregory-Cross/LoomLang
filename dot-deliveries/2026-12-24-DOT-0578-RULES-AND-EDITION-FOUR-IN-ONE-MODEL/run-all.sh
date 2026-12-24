#!/bin/bash
set -u
q=$1; l=loom-workshop-r5/build.lock
for tag in stored shelf; do
 flock -w 90 "$l" bash -c 'ulimit -v 4194304; timeout 120 python -B "$1/delivery/full.py" "$1" "$2"' _ "$q" "$tag" >"$q/$tag.jsonl" 2>"$q/$tag.err"
 echo "$tag $?" >>"$q/run.status"
done
for i in $(seq 0 50 950); do
 j=$((i+50))
 flock -w 90 "$l" bash -c 'ulimit -v 4194304; timeout 120 python -B "$1/delivery/full.py" "$1" fresh "$2" "$3"' _ "$q" "$i" "$j" >"$q/fresh-$i.jsonl" 2>"$q/fresh-$i.err"
 echo "fresh $i $?" >>"$q/run.status"
 flock -w 90 "$l" bash -c 'ulimit -v 4194304; timeout 120 python -B "$1/delivery/fresh_meet.py" "$1" "$2" "$3"' _ "$q" "$i" "$j" >"$q/meeting-$i.jsonl" 2>"$q/meeting-$i.err"
 echo "meeting $i $?" >>"$q/run.status"
done
