# Execution and replay

No installed project program, prior author code, compiler or evaluator was
executed. The input acquisition was a read-only bare extraction of the
sealed public files by the coordinating Dot; no branch or working-tree
mutation on Acer. It is reproducible by these commands (equivalent
commands, not a shell transcript):

    git init --bare -q source.git
    GIT_CONFIG_GLOBAL=/dev/null GIT_CONFIG_SYSTEM=/dev/null GIT_TERMINAL_PROMPT=0 git --git-dir=source.git -c credential.helper= -c core.hooksPath=/dev/null fetch --no-tags --depth=1 https://github.com/Gregory-Cross/LoomLang.git 1ed640407fbb42eec97961bb06c82008104670e8
    git --git-dir=source.git rev-parse FETCH_HEAD
    GIT_CONFIG_GLOBAL=/dev/null GIT_CONFIG_SYSTEM=/dev/null GIT_TERMINAL_PROMPT=0 git --git-dir=source.git -c credential.helper= -c core.hooksPath=/dev/null fetch --no-tags --depth=1 https://github.com/Gregory-Cross/LoomLang.git 8e5e881fdf7f7456d0b32d7c6c3db67124ef81bb
    git --git-dir=source.git rev-parse FETCH_HEAD

For each path and per-file commit in the input bindings, read the blob by
`git --git-dir=source.git cat-file blob <commit>:<path>`, write that blob
into scratch `inputs/<path>`, verify the SHA-256 against the binding,
and fail on any discrepancy. The acquisition log records both pinned
fetches.

Actual presence check: `command -v lean` gave no path. No Lean command,
installation or toolchain download followed. `python --version`,
`git --version` and `date -u +%FT%TZ` supplied TOOLCHAIN.log.

For the new author-created paper ledgers only (from delivery directory,
with the sibling inputs and public-inputs.json in place):

    flock ../../queue-check.lock bash -c 'ulimit -v 1048576; python -B desk_records.py' > DESK.log
    flock ../../queue-check.lock bash -c 'ulimit -v 1048576; python -B check_draft.py' > DRAFT-CHECK.log

The lock serializes these runs and the virtual-memory cap is 1 GiB.
Neither script executes the Lean source or earlier project programs.
desk_records.py constructs the ten independent hand-predicted schedules;
check_draft.py verifies input hashes, embedded JSON and textual counts.
No claim of compiled Lean proof checking follows from these controls.
