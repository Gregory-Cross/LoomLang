#!/bin/bash
# Exact frozen retries of lock-missed unlaunched cases; keep initial status.
flock -w 90 loom-workshop-r5/build.lock bash -c 'ulimit -v 4194304; timeout 120 python -B q0578/delivery/fresh_meet.py q0578 700 750' >q0578/meeting-700-retry.jsonl 2>q0578/meeting-700-retry.err
echo "meeting 700 retry $?" >>q0578/retry.status
flock -w 90 loom-workshop-r5/build.lock bash -c 'ulimit -v 4194304; timeout 60 python -B q0578/delivery/faults.py q0578 prior 18' >q0578/fault-prior-retry.jsonl 2>q0578/fault-prior-retry.err
echo "prior 18 retry $?" >>q0578/retry.status
