# Acquisition, freeze, bounded checks (author)
Root obtained listed blobs at the exact public pin with a separate bare depth-one public GitHub fetch, verified FETCH_HEAD and each listed git blob against its SHA-256 on both machines (Acer read-only, no local files written). Helper used only staged q0217/inputs and q0217/public-inputs.json. INPUT_BINDINGS.json contains the public identifiers and actual digests. No unlisted source accessed or project code executed.

The actual commands used by parent for acquisition, equivalent from the separate card scratch, were:
```sh
git init --bare -q source.git
GIT_CONFIG_GLOBAL=/dev/null GIT_CONFIG_SYSTEM=/dev/null GIT_TERMINAL_PROMPT=0 git --git-dir=source.git -c credential.helper= -c core.hooksPath=/dev/null fetch --depth=1 --no-tags https://github.com/Gregory-Cross/LoomLang.git 1ed640407fbb42eec97961bb06c82008104670e8
git --git-dir=source.git rev-parse FETCH_HEAD
# Per listed blob: git --git-dir=source.git cat-file blob <pin>:<path>, hash exact bytes, compare, save staged input.
```

Helper read with nl/sed/grep only; Python SHA-256 pass across 17 listed files. FREEZE.md written and hashed before creating/running independent model; FREEZE.time and exact digest present. Initial code frozen by sha256sum before run. Initial source and result retained when the generator scope was corrected (see REPORT §6).
```sh
cd q0217/delivery
sha256sum FREEZE.md >FREEZE.sha256
sha256sum model.py >MODEL-FREEZE.sha256
flock /workspace/scratch/c972a23ff0da/queue-check.lock bash -c 'ulimit -v 1048576; python -B --version >&2; python -B model.py' >RESULTS.json 2>MODEL.log
# Original kept as model-initial.py, RESULTS-initial.json, MODEL-initial.log.
# After generator scope correction:
sha256sum model.py >MODEL-CORRECTED.sha256
flock /workspace/scratch/c972a23ff0da/queue-check.lock bash -c 'ulimit -v 1048576; python -B --version >&2; python -B model.py' >RESULTS.json 2>MODEL.log
```
Python 3.12.16; finite command, serial, 1GiB virtual memory limit. Each run finished, exit 0, no model cap reached. 10,000 short sequences, at most 20 formation attempts each, 2x3 ordinary natural panel, one 1,000 compound panel, four actual call membership panels. Large quadratic baseline analytic only; native compiler, real reader, full emitted record, storage or physical timing NOT RUN. Clock timestamps in START.txt/END.txt, FREEZE.time and model freeze stamps. Model elapsed is a Python-only wall-time observation, not compiler timing.

No installation, no native builds, no repository edits, Git publication by root only. Independent reviewer remains separate.
