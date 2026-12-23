# Replay commands
Run in delivery with Python3, with public staged inputs adjacent in ../inputs. Each check one at a time. Commands below use bash address-space cap (KiB); native.py additionally locks the shared build slot and caps each child as documented. The old evaluator and lock locations are sibling scratch workshop locations of the public build; recreate from 0302 source before replay, verify binary/source hashes. No private paths required.

    (ulimit -v 1048576; python -B prepare-programs.py)
    (ulimit -v 1048576; python -B roundtrip.py)
    (ulimit -v 1048576; python -B controls.py)
    (ulimit -v 1048576; python -B native.py)

For individual transport (output files in a fresh caller-owned directory):

    python -B notation.py encode nested programs/P1.start.json /tmp/p1.nested
    python -B notation.py decode nested /tmp/p1.nested /tmp/p1.program.json
    python -B notation.py encode compact /tmp/p1.program.json /tmp/p1.compact
    python -B notation.py decode compact /tmp/p1.compact /tmp/p1.back.json
    cmp /tmp/p1.program.json /tmp/p1.back.json

Native child argv exactly: evaluator N0379/<scenario> ordinary program-stdin <canonical-byte-count>; canonical start sent to stdin. All subprocess statuses and capture hashes preserved. Replay source-lock check: for each exact source entry in bound workshop evaluator/DEPENDENCIES.json, under reference/ocaml/src or run.py, use git show <card-base>:<path> read-only, compare byte count and SHA-256. No checkout or repository write needed.
