# Commands
From card scratch directory, SHA256-bind all 199 paths and compare manifest. Source files staged by coordinator at pinned commits, not downloaded from unpinned working copy.
From delivery: sha256sum DEFINITION.md FREEZE.md > DEFINITION-FREEZE.sha256; sha256sum trial.py > TRIAL-FREEZE.sha256
From workspace root: (flock -w 180 9 || exit 99; ulimit -v 4194304; cd q0425/delivery; /usr/bin/time -v timeout 180s python -B trial.py > TRIAL.log 2>&1) 9>loom-workshop-r5/build.lock
Python standard library only; one serial process, no compiler build. Full stream hashed without storing.
Python 3.12.16
First launch exit 127 (/usr/bin/time not installed); LAUNCH-R0.log retained. Retried identical frozen code using timeout directly; Python resource.getrusage records peak RSS: (flock -w 180 9 || exit 99; ulimit -v 4194304; cd q0425/delivery; timeout 180s python -B trial.py > TRIAL.log 2>&1) 9>loom-workshop-r5/build.lock
R1 regression: freeze DEFINITION-R0.md DEFINITION.md R1-CONTROLS.py (R1-FREEZE.sha256); (flock -w 60 9 || exit 99; ulimit -v 4194304; cd q0425/delivery; timeout 30s python -B R1-CONTROLS.py > R1-CONTROLS.log 2>&1) 9>loom-workshop-r5/build.lock
