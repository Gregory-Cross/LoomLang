Run from scratch parent, Linux only. No Git writes. 
python -B q0527/delivery/verify-sources.py
timeout 900 python -B q0527/delivery/generate-oracles.py
python -B q0527/delivery/check-archive-independent.py
(cd q0527 && bash delivery/test-standin.sh)
timeout 120 python -B q0527/delivery/test-faults-final.py
All actual reference and comparator child executions use shared lock and 4GiB external cap. Rule-directed stdout cap/time in script. Exact source-staged prior executable reused after verification; no build. The initial frozen run used stored final LF then corrected script to strip it. Direct representative reference descriptor command: under lock and ulimit -v 4194304, python -B run.py --documents <bound second-set documents> --description reference.json --case get-33-16 -- <verified prior evaluator>. No raw event data written.
