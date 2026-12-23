Run from isolated card scratch, with all bound source hashes staged by parent and independent checker authored from E3 only. Commands use standard Python, no native build.
1. sha256sum delivery/FREEZE.md delivery/checker.py delivery/trial.py (see committed-in-scratch digest ledger CHECKER-FREEZE.sha256, no repository write by this agent).
2. flock -w 300 ../loom-workshop-r5/build.lock bash -c 'ulimit -v 4194304; timeout 180 python -B delivery/trial.py . delivery' > delivery/TRIAL.log 2> delivery/TRIAL.err
3. sha256sum delivery/control.py > delivery/CONTROL-FREEZE.sha256
4. flock -w 300 ../loom-workshop-r5/build.lock bash -c 'ulimit -v 4194304; timeout 30 python -B delivery/control.py . delivery' > delivery/CONTROL.log 2> delivery/CONTROL.err
5. Separate memory comparison (MEMORY-FREEZE.sha256): flock -w 300 ../loom-workshop-r5/build.lock bash -c 'ulimit -v 4194304; timeout 90 python -B delivery/memory.py . panel' > delivery/MEMORY.jsonl 2> delivery/MEMORY.err
Each main tool check serial, 4 GiB virtual cap. A supplementary small diagnosis of the two start512 refused records printed the event/structure sequence via the previous model; no scored result changed. Raw source input paths relative to card; no credentials, user-PC reads, repository writes or network required by checker author.
Step 5 waited for the lock, then was cancelled by this card's author after about 120 seconds with no run started; exit 130. Do not count it. Independent post-run input rehash verified all 206 staged file lengths and SHA-256 values, in addition to the pre-use parent's hash validation.
