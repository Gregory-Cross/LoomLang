# Replay
SOURCE bindings are public paths in INPUT_BINDINGS.json. Coordinator stages each public blob at its pinned commit. Hash bytes directly and compare every entry before interpretation; nested OUTPUT_BINDINGS.json files additionally validate all listed payload bytes. Copies integer_base.py and fraction_base.py are original 0310 packet integer_base.py and library.py. No other source files.
From R1 delivery directory, with locally rebuilt exact public workshop evaluator EXE and common lock LOCK:

    sha256sum -c MODEL-FREEZE.sha256
    flock LOCK bash -c 'ulimit -v 1048576; python -B panel.py'
    sha256sum -c NATIVE-FREEZE.sha256
    python -B emit_start.py motzkin-multiple > /tmp/motzkin-start.json
    python -B native.py EXE LOCK
    flock LOCK bash -c 'ulimit -v 1048576; python -B summarize.py'

Run in disposable copy; native runner skips completed records when resuming. Fresh run remove only old output logs/ledgers from copy, keep frozen program/inputs. native.py uses fcntl flock per batch and resource limits (1GiB AS, 128MiB+1 output cap) in children. Invocation EXE DOT0313/KEY ordinary program-stdin BYTE_COUNT or linked-exact, raw complete JSON including LF on stdin. Model frozen before native. For R0 copy unchanged parent integer_base.py, fraction_base.py, panel.py, native.py, emit_start.py into scratch copy of r0/; use its own library.py, PROGRAM.json, predictions and freeze. Same commands. All R0 rows pre-entry diagnostics; no emitted canonical bytes. No repository checkout edits.
