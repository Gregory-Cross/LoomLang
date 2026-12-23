# Commands
From a fresh scratch copy of the packet, with separately staged pinned inputs in ../inputs:
- python -B check.py > RUN.log 2>&1
- python -B audit.py > AUDIT.log 2>&1
- python -B estimate.py > ESTIMATE.log 2>&1

All actual checks ran serially under flock on the shared lock and bash ulimit -v 1048576 (1 GiB virtual memory), one check at a time. No cap hit. Python 3.12.16. Public Git blobs were acquired by exact commit:path and SHA-256 rechecked using hashlib. No other repository program or installed compiler was run. The scratch lock's private absolute path is intentionally not part of the portable commands. First draft source had a missing closing parenthesis in certify, found before model run and repaired, no experiments or predictions changed. The two extra refusal controls are supplemental.
