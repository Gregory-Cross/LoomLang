# Commands and evidence origin (SOURCE)

Root verified all 12 named public input hashes on the read-only owner PC from pinned Git blob streams, with no native builds or writes, before technical work. Root separately acquired only the named public repository blobs in cloud scratch by a bare fetch of the exact pinned commit `1ed640407fbb42eec97961bb06c82008104670e8`; FETCH_HEAD was verified, blobs extracted at that pin, SHA-256 rechecked. This helper independently rehashed the 12 staged public bytes before reading. The public manifest contains no private routing materials.

Tools: Git 2.56.1, Python 3.12.16, standard library only. The actual source acquisition route (root):
```sh
git init --bare -q source.git
GIT_CONFIG_GLOBAL=/dev/null GIT_CONFIG_SYSTEM=/dev/null GIT_TERMINAL_PROMPT=0 git --git-dir=source.git -c credential.helper= -c core.hooksPath=/dev/null fetch --depth=1 --no-tags https://github.com/Gregory-Cross/LoomLang.git 1ed640407fbb42eec97961bb06c82008104670e8
git --git-dir=source.git rev-parse FETCH_HEAD
# git cat-file blob <pin>:<listed-path>; hashlib.sha256(bytes); compare; extract only listed files.
```
No checkout/execute of external source. Subsequent read-only inputs were browsed with nl/sed/grep over the allowed copies. Start and freeze timestamps recorded with `date -u +%FT%TZ`. Candidate table was fixed and sealed before ranking; ranking before any checks.
```sh
sha256sum q0218/delivery/FREEZE.md > q0218/delivery/FREEZE.sha256
sha256sum q0218/delivery/CANDIDATES.tsv > q0218/delivery/CANDIDATES.sha256
sha256sum q0218/delivery/RANKING.tsv > q0218/delivery/RANKING.sha256
flock /workspace/scratch/c972a23ff0da/queue-check.lock bash -c 'ulimit -v 1048576; python -B --version; python -B q0218/delivery/check.py' | tee q0218/delivery/CHECK.log
flock /workspace/scratch/c972a23ff0da/queue-check.lock bash -c 'ulimit -v 1048576; python -B --version; python -B q0218/delivery/check.py' > q0218/delivery/CHECK-replay.log
cmp q0218/delivery/CHECK.log q0218/delivery/CHECK-replay.log
sha256sum -c q0218/delivery/FREEZE.sha256 q0218/delivery/CANDIDATES.sha256 q0218/delivery/RANKING.sha256
```
Replay exit0, byte-for-byte identical log. One finite check at a time under the common scratch lock and 1,048,576 KiB virtual-memory limit (1 GiB). Caps: parent map n=4..7 roots fixed, word n=1..12, point-subset q in {3,5}. Counts: 8,474 parent maps, 8,190 words, 116 nonzero period cells, 53,214 point subsets, 336 pair keys; separate fixed paper 16+16+729 visits. No cap reached. No timings claimed, no actual compiler, checker binary, repository executable, solver, literature search or native test; not-run status remains. The numeric work envelopes in REPORT are abstract arithmetic estimates, and simple multiplication of their factors was independently checked with a bounded arithmetic command (Python integer operations).

INPUT_BINDINGS lists only the 12 public input artifacts. OUTPUT_BINDINGS last, after final report and handoff. No unlisted file was opened or used for technical reasoning.
