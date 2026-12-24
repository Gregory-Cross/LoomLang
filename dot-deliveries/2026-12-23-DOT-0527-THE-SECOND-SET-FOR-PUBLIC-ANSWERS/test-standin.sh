#!/bin/bash
set -e
p=delivery/contrib/second-set-public
docs=$(echo inputs/dot-deliveries/*0520*/contrib/second-set/documents)
ulimit -v 4194304
flock ../loom-workshop-r5/build.lock timeout 150 python -B "$p/run.py" --documents "$docs" --timeout 5 -- python -B "$p/standin.py"
