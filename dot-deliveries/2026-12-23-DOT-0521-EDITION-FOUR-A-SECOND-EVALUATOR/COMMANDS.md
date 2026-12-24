All paths relative to q0521 scratch. Input paths immutable. Stage from public-inputs.json SHA records, copying only compiler/, docs/, reference/ and .gitattributes. git apply --check then git apply nine patches in numeric order; patch 9 was split into --exclude=.gitattributes and --include=.gitattributes after the independently bound dotfile was copied. No Git commit/write to remote.

Run initial and revised with the delivered model copies (or original work copies):
    ulimit -v 4194304
    timeout 600s python -B delivery/compare521.py archive --cmd 'node delivery/model-initial/blind.mjs {file} {observer}' --out archive-initial-private.jsonl
    timeout 600s python -B delivery/compare521.py archive --cmd 'node delivery/model-revised/blind.mjs {file} {observer}' --out archive-revised-private.jsonl
Original initial harness used bytes.splitlines, accidentally split CR whitespace case; final script uses LF only. Initial observations 0..531 both observers before harness abort; corrected final 40 used --from-index 532; concatenate results. No model change. All stored and actual bytes compared in RAM. Delivery script sanitize.py strips per-run departure fields; retained private scratch.

Actual build:
    bash delivery/BUILD-COMMAND.sh
    sha256sum build-ref/evaluator
    (cd build-ref; sha256sum *.ml *.mli)
The compatibility module and staged source lock checks are inside bound linux-quickstart.py. One heavy acquisition held per build and released on exit.

Frozen fresh corpus: python -B delivery/generate.py ; sha256sum delivery/generate.py.
Batch controls:
    timeout 180s python -B delivery/fresh-batch.py --model delivery/model-revised/blind.mjs --ref ./build-ref/evaluator --out batch-controls-private.jsonl --controls --limit 64
Fresh:
    timeout 900s python -B delivery/fresh-batch.py --model delivery/model-revised/blind.mjs --ref ./build-ref/evaluator --out fresh-private.jsonl --limit 10000
    python -B delivery/pack-fresh.py fresh-private.jsonl delivery
Every start selects one observer deterministically; 10,000 total purchases. Batch and fresh scripts use flock per observation, one pair at a time and 4 GiB address-space cap including model; reference actual child capped separately. Explicit timeout. No stderr/record bodies published.
