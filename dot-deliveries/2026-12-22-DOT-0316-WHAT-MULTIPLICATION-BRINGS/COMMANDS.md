# Commands
All 313 source hashes and each nested manifest verified before use; see INPUT-CHECK-LOG and INPUT_BINDINGS. Full peer e4.mjs read before running (imports node:fs and node:readline only, no network, command line reads stdin/writes stdout/stderr).
Model: disposable card tree contains input blobs staged at pinned public commit paths and delivery files. In delivery:
    sha256sum -c MODEL-FREEZE.sha256
    LOOM_LOCK=COMMON_LOCK bash -c 'ulimit -v 1048576; python -B study.py'
The model script serializes its bounded checks under shared flock. Initial scheduling wait interrupted before results; model re-freeze before first row. Memoization is logical exact recurrence, not native execution. No real optimizer/solver. Curves are finite fixed grids, not all-size search.
Replay one predicted start:
    python -B emit_start.py KIND KEY ARM > /tmp/start.json
Exact complete docs included for each family; emitted bytes independently checked against predicted hash. Dense envelope uses explicit lossless recipe when large; no opaque filtering.
Native prepare and compare:
    flock COMMON_LOCK bash -c 'ulimit -v 1048576; python -B native.py --prepare'
    sha256sum -c NATIVE-FREEZE.sha256
    python -B native.py --peer PEER_E4_MJS --old VERIFIED_LINUX_EXECUTABLE --lock COMMON_LOCK
Peer SHA pinned; actual Node 24.24.0, flags --jitless --max-old-space-size=128, hard 1GiB AS and 128MiB+1 stream file cap, timeout 40s. Coordinator tested plain Node failed CodeRange startup under same 1GiB AS, jitless succeeded without weakening limit. Old reference same executable SHA as workshop, exact counted UTF-8 input. If old executable unavailable record NOT RUN, not pass. Native runner serializes each child, resumes keyed ledger. Captures streamed, byte counts and digests retained, actual paid and cumulative pairs, event counts, result and error recorded; raw full streams not retained. No full new wire claim.

Continuation (run only after original frozen model and native plan):
    sha256sum -c CONTINUATION-FREEZE.sha256
    LOOM_LOCK=COMMON_LOCK bash -c 'ulimit -v 1048576; python -B continuation.py'
Same E4 peer, documented --serve framing, exactly one outstanding request, fixed 360s active cap, 128MiB frame cap, 40s timeout, 1GiB AS, fixed 128MiB old-space. Prior native plan E4 keys skipped, not replayed. A fatal frame is nonpass; process restarted for next distinct key. NOT RUN when event/input or active boundary reached. 
Dense bracket local refinement:
    sha256sum -c SYSTEM-REFINEMENT-FREEZE.sha256
    LOOM_LOCK=COMMON_LOCK bash -c 'ulimit -v 1048576; python -B refine.py'
Priority pass only after continuation FINISHED, exact original unlaunched budget keys of curves/gcd, not panel, no retry:
    sha256sum -c PRIORITY-FREEZE.sha256
    sha256sum -c PRIORITY-INPUTS.sha256
    LOOM_LOCK=COMMON_LOCK bash -c 'ulimit -v 1048576; python -B priority.py'
    python -B final_counts.py
All ledgers preserved. Logs distinguish budget not launched, event frontier, actual heap abort, actual peer exception code 9 and ordinary successful returns.
