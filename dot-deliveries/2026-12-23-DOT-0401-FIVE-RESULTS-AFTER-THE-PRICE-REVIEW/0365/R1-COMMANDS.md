Public inputs staged from exact named commits; 45 original 0365/peer
files and two additional bound E3/workshop metadata rehashed. Read
REVIEW before patch, applied all 4 paths to new scratch copies; prior-text
and peer-postimage preserve before and exact peer-patched text. Additional
edits explain source standing, strengthen caveats and report new checks.
Sequential under ulimit -v 1048576, from this corrected folder:
    timeout 12 python -B r1-bind-source.py >R1-BINARY-BINDINGS.json
    timeout 60 python -B r1-recount.py >R1-RECOUNT.json
    timeout 60 python -B r1-small-mul.py model >R1-model.log
    sha256sum R1-SMALL-MUL-PLAN.jsonl >R1-SMALL-MUL-PLAN.sha256
    timeout 300 python -B r1-small-mul.py native >R1-native.log
    timeout 60 python -B r1-trusted-mul.py model >R1-trusted-model.log
    sha256sum R1-TRUSTED-PLAN.jsonl >R1-TRUSTED-PLAN.sha256
    timeout 300 python -B r1-trusted-mul.py native >R1-trusted-native.log
Each actual reference child same exact old evaluator, shared build.lock,
1GiB, 8MB output, 12s subprocess cap. All campaign exits 0. No cap hit.
Native actual compressed output chunks deterministic gzip mtime0 + base64;
capture metadata binds raw/gzip SHA and byte size; decode sorted listed
parts only. Trusted-native subfolder created separately to reuse runner
without overwriting guarded captures/plan. No outside source/peer tool
execution except own generated test graph. No native compiler run.

Size-limited publication packaging, after runs: losslessly archive original
frozen R1-SMALL-MUL-PLAN.jsonl as R1-SMALL-MUL-PLAN-ARCHIVE.json and
listed deterministic gzip/base64 chunks. Raw byte count and SHA-256
remain identical, and reconstructed bytes compared exact before removing
the redundant >120k publication file. Verify the archive standalone:
    python -B restore-mul-plan.py
To replay, copy the delivery to scratch (without altering original),
then reconstruct exact original filename:
    python -B restore-mul-plan.py R1-SMALL-MUL-PLAN.jsonl
    sha256sum -c R1-SMALL-MUL-PLAN.sha256
Original frozen code and input digest are unchanged. Only representation
of the retained large plan is different; no rerun/expected changes.
