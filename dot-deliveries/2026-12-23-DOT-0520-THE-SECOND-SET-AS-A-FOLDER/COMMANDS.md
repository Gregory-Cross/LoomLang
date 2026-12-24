# Exact replay commands (from scratch parent; Linux by Dot)
Inputs: card's staged GitHub full pins, checked by SHA-256 including expanded bound output manifests. `python -B q0520/work/input-verify.py` independently checks these, 18 clean source copies and fault replacement. Workshop script from bound 0302, read before running, builds using OCaml 4.14.1 and Linux compatibility module, 1 GiB virtual limit, shared flock; initial clean build attempt failed with missing staged paths, resumed successful clean and F6 builds in separate empty folders. The executable identities are recorded in BUILD-IDENTITIES.txt. Source mutation only one exact literal replacement in program.ml per F6-PLANT.json. No production compiler or installation claim.

```sh
# from scratch parent
W=q0520/inputs/dot-deliveries/2026-12-22-DOT-0302-A-WORKSHOP-ON-YOUR-MACHINE/evaluator
timeout 300 bash "$W/build.sh" q0520/prepared loom-workshop-r5/prefix q0520/build-clean-replay loom-workshop-r5/build.lock
timeout 300 bash "$W/build.sh" q0520/fault-prepared loom-workshop-r5/prefix q0520/build-f6-replay loom-workshop-r5/build.lock
python -B q0520/work/full-sweep.py  # resume by name/observer, each case via portable CLI, individual flock, 4 GiB
python -B q0520/work/prepare-threshold.py   # regenerate frozen candidate documents, no evaluator
python -B q0520/work/threshold-run.py   # each arm 30s, 4 GiB, 16MiB line cap, stream only
(cd q0520/delivery/contrib/second-set && python -B test_runner.py)
python -B q0520/work/pack-patch.py
```

The supplied scripts in the delivery root are copies of `work/` scripts: place them in q0520/work/ as above for replay. Do not overwrite the delivered freeze/results files on an evidence replay; copy to a fresh work folder. Portable invocation and controls appear in the folder README. Reader fault-wrapper.sh is independent and not evaluator internals. Use an external memory limit and shared lock for test_runner.py and direct runner invocations. Linux execution only; Windows paths/quotes/binary line-end controls simulated via portable subprocess test, not Windows actual.
