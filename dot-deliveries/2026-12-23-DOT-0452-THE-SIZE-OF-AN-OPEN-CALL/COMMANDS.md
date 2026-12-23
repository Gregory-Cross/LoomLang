From card scratch q0452 (staged sealed inputs/public-inputs.json):
```
sha256sum -c delivery/RULE-FREEZE.sha256
sha256sum -c delivery/PANEL-FREEZE.sha256
flock -w 100 ../loom-workshop-r5/build.lock bash -c 'ulimit -v 4194304; timeout 180 python -B -u delivery/panel.py' > delivery/RESULTS.jsonl 2>delivery/RESULTS.log
```
The exact code imports only the hash-bound 0344 model from its named delivery. No build, network or installed code was run. The generator regenerates input objects from deterministic seed; each result includes SHA-256 of its compact sorted JSON document. Invalid general E3 inputs are outside model.
