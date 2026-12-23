#!/bin/bash
# Inputs outside the domain: 0, empty tuple, tuple of two, case, 65. usage: run_inputs.sh EVALUATOR START_FOLDER
H=$(dirname "$0"); ulimit -v 4000000
for i in '"n0"' '"empty"' '"none"' '["tuple",["n1","n2"]]' 65; do python3 -I "$H/run_records.py" "$1" "$2/start-1.json" 200000 20000 input="$i"; done
