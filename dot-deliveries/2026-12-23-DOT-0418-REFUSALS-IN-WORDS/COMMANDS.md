Rehash every staged file with exact INPUT_BINDINGS.json. Stage only bound a1_emit, a2_subject, a2_export, arms, call_twins, calls, choices, shared, resolution_capture Python files; new copy applies PREPARE-DIAGNOSTICS.patch, old untouched.
(ulimit -v 1048576; timeout 120 python -B panel.py BOUND_0402_DIRECTORY OLD_STAGE) > old.jsonl
Same invocation with NEW_STAGE > new.jsonl. R0 patch independently retained; no platform bypass.
(ulimit -v 1048576; timeout 120 python -B compare.py BOUND_0402_DIRECTORY old.jsonl new.jsonl) > compare.log
(ulimit -v 1048576; timeout 120 python -B reasons.py BOUND_0402_DIRECTORY old.jsonl new.jsonl) > reasons.log
(ulimit -v 1048576; timeout 30 python -B source-check.py OLD_STAGE/a1_emit.py NEW_STAGE/a1_emit.py)
archive.py reads output logs from run folder, verifies compressed chunks round-trip; archives are plain base64 UTF8.
