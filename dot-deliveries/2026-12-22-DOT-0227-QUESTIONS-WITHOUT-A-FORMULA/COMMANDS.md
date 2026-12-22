# Reproduction (cloud scratch, no native or project code)

```sh
# Verify the two pre-run document freezes, from scratch root:
sha256sum -c q0227/delivery/FREEZE.sha256
sha256sum -c q0227/delivery/SELECTION.sha256
# Serial lock with 1GiB virtual memory cap, Python -B.
flock /workspace/scratch/c972a23ff0da/queue-check.lock bash -c 'ulimit -v 1048576; { time python -B q0227/delivery/census.py q0227/delivery/TABLES.json > q0227/delivery/CENSUS.log; } 2> q0227/delivery/RESOURCE.log'
```

The first attempt used `/usr/bin/time -v` but that executable was absent (INITIAL_COMMAND.log). No census ran in that attempt. The portable shell timing command above replaces it without changing any model, candidates, or limits.

Separately frozen follow-up (fill n=4 P gap and check paper arithmetic; no native E3):
```sh
sha256sum -c q0227/delivery/FOLLOWUP-FREEZE.sha256
flock /workspace/scratch/c972a23ff0da/queue-check.lock bash -c 'ulimit -v 1048576; python -B q0227/delivery/small_controls.py > q0227/delivery/FOLLOWUP.json'
```
