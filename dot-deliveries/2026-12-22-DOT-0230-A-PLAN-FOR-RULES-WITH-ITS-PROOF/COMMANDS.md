# Replay
From this delivery directory in a fresh, Python 3 standard-library-only scratch environment:
```
sha256sum -c BEFORE-SUPPLEMENT.sha256
sha256sum -c BEFORE-RUN-TAIL-CORRECTED.sha256
python -B compare.py > RUN.replay.log
python -B supplement.py > SUPPLEMENT.replay.log
```
Original runs were serialized against the shared check lock and used a 1 GiB virtual-memory limit. For historical freezes, compare the archived FREEZE and panel/comparator texts named by their respective pre-run hash manifests (promote the archived files only inside a fresh copy). Initial log traceback path was made relative for delivery, retaining its exception. COUNTS.json and SUPPLEMENT-COUNTS.json are deterministic normalized model streams; elapsed time in logs is observational and need not match. Replay only the new desk models, never import or execute the pinned repository source. No native compiler or image was used. INPUT_BINDINGS file paths and SHA-256 values name public source bytes at each entry's commit.
